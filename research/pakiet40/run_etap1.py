"""Etap 1 pakietu 40 (reguły v2): backtest 11 strategii D1 + porównanie DCA BTC. Wynik: research/pakiet40/reports/.

Uruchomienie (główne .venv): .venv\\Scripts\\python.exe -X utf8 research\\pakiet40\\run_etap1.py
"""
from __future__ import annotations

import json
import statistics
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import backtest_d1 as bt  # noqa: E402
import strategie_etap1 as st  # noqa: E402

REPORTS = Path(__file__).resolve().parent / "reports"
CAPITAL = 2500.0
PRIOR_TRIALS = 60
V1_TRIALS = 12  # wycofana wersja 1 (commit 0f86861): jej wyniki zostały obejrzane


def combine(runs: list[bt.Run]) -> tuple[list[str], list[float], float]:
    """Rękawy po równo, codziennie (każdy rękaw ma swój kalendarz; brak świecy = 0 tego dnia)."""
    dates = sorted({d for r in runs for d in r.dates})
    maps = [dict(zip(r.dates, r.returns)) for r in runs]
    expo = [dict(zip(r.dates, r.exposure)) for r in runs]
    n = len(runs)
    rets = [sum(m.get(d, 0.0) for m in maps) / n for d in dates]
    avg_expo = sum(sum(e.get(d, 0.0) for e in expo) / n for d in dates) / max(len(dates), 1)
    return dates, rets, avg_expo


def build(nr, how, params, cache):
    name, symbols, fn, kind, _ = st.STRATEGIES[nr]
    markets = [cache[s] for s in symbols]
    if kind == st.MULTI:
        ms = bt.align(markets)
        return [(ms, fn(ms, how=how, **params))]
    return [([m], [fn(m, how=how, **params)]) for m in markets]


def run_sleeves(sleeves, scenario="base", delay=False):
    runs = [bt.simulate(ms, [bt.delayed(x) for x in w] if delay else w, scenario) for ms, w in sleeves]
    return combine(runs) + (runs,)


def hold_sleeves(nr, cache):
    name, symbols, fn, kind, _ = st.STRATEGIES[nr]
    markets = [cache[s] for s in symbols]
    if kind == st.MULTI:
        ms = bt.align(markets)
        return [(ms, [bt.schedule([1.0 / len(ms)] * len(ms[0].c), "close") for _ in ms])]
    return [([m], [bt.schedule([1.0] * len(m.c), "close")]) for m in markets]


def _from(m, start):
    k = next((i for i, d in enumerate(m.dates) if d >= start), len(m.dates))
    return bt.Bars(m.name, m.dates[k:], m.o[k:], m.h[k:], m.l[k:], m.c[k:], m.costs, m.commission, m.min_lot_value)


def hold_periods(nr, cache):
    """Kup i trzymaj z wejściem na początku każdego okresu (bez długu na finansowanie z wcześniejszych lat)."""
    symbols = st.STRATEGIES[nr][1]
    out = {}
    for p, a, b in bt.PERIODS + (("całość", "0000", "9999"),):
        d, r, _, _ = run_sleeves(hold_sleeves(nr, {s: _from(cache[s], a) for s in symbols}))
        out[p] = bt.stats(d, r, a, b)
    return out


def periods(dates, rets):
    return {p: bt.stats(dates, rets, a, b) for p, a, b in bt.PERIODS} | {"całość": bt.stats(dates, rets)}


def evaluate(nr, cache):
    name, symbols, fn, kind, neighbours = st.STRATEGIES[nr]
    main = build(nr, "open", {}, cache)
    out = {"nr": nr, "name": name, "markets": symbols, "kind": kind}
    series = {}
    for label, scenario, delay in (("bazowy", "base", False), ("stresowy", "stress", False),
                                   ("opoznienie_t2", "base", True)):
        dates, rets, expo, runs = run_sleeves(main, scenario, delay)
        series[label] = (dates, rets)
        out[label] = {"periods": periods(dates, rets), "exposure": expo, "changes": sum(r.changes for r in runs),
                      "costs": {k: sum(r.costs[k] for r in runs) / len(runs) for k in runs[0].costs}}
    if nr in st.CLOSE_INFO:
        d, r, _, _ = run_sleeves(build(nr, "close", {}, cache))
        out["zamkniecie_informacyjnie"] = {"periods": periods(d, r)}
    out["kup_i_trzymaj"] = {"periods": hold_periods(nr, cache)}
    out["sasiedzi"] = []
    for params in neighbours:
        d, r, _, _ = run_sleeves(build(nr, "open", params, cache))
        out["sasiedzi"].append({"params": params, "od 2025": bt.stats(d, r, bt.OOS_START)})
    oos = bt.OOS_START
    out["verdict"], out["failed"] = bt.verdict(bt.stats(*series["bazowy"], oos), bt.stats(*series["stresowy"], oos),
                                               out["kup_i_trzymaj"]["periods"]["od 2025"],
                                               [n["od 2025"] for n in out["sasiedzi"]])
    out["_oos_returns"] = [r for d, r in zip(*series["bazowy"]) if d >= oos]
    share = 1 / len(main)
    budget = {}
    for ms, w in main:
        for m, (on, day) in zip(ms, w):
            peak = max(max(map(abs, on)), max(map(abs, day)))
            budget[m.name] = max(budget.get(m.name, 0.0), CAPITAL * share * peak)
    out["wykonalnosc_2500"] = {m.name: {"najmniejszy_lot_usd": round(m.min_lot_value, 2),
                                        "budzet_usd": round(budget.get(m.name, 0.0), 2)}
                               for m in (cache[s] for s in symbols)}
    return out


def add_dsr(results):
    def daily_sr(rs):
        sd = statistics.pstdev(rs)
        return statistics.fmean(rs) / sd if sd > 0 else 0.0
    trial = [daily_sr(r["_oos_returns"]) for r in results]
    n = PRIOR_TRIALS + len(results)
    for r in results:
        r["dsr"] = bt.deflated_sharpe(r["_oos_returns"], trial, n)
        r["dsr_trials"] = n
        # wrażliwość: 60 wcześniejszych + 12 z wycofanej wersji 1 + 11 z wersji 2
        r["dsr_83"] = bt.deflated_sharpe(r["_oos_returns"], trial, PRIOR_TRIALS + V1_TRIALS + len(results))
        del r["_oos_returns"]


def dca_btc(btc: bt.Bars, weekly=100.0) -> dict:
    units, invested, last_week = 0.0, 0.0, None
    for d, c in zip(btc.dates, btc.c):
        wk = date.fromisoformat(d).isocalendar()[:2]
        if wk != last_week:
            units += weekly * (1 - 0.0005) / c
            invested += weekly
            last_week = wk
    lump = invested * (1 - 0.0005) / btc.c[0]
    pk, mdd = 0.0, 0.0
    for c in btc.c:
        pk = max(pk, lump * c)
        mdd = max(mdd, 1 - lump * c / pk)
    return {"start": btc.dates[0], "end": btc.dates[-1], "wplacone": invested, "dca_wartosc": units * btc.c[-1],
            "jednorazowo_wartosc": lump * btc.c[-1], "jednorazowo_max_obsuniecie": mdd}


def fmt(s):
    if not s:
        return "—"
    return f"{s['total'] * 100:+.1f}% / {s['cagr'] * 100:+.1f}% / {s['sharpe']:.2f} / {s['max_dd'] * 100:.1f}%"


def few_neighbours(results) -> list[str]:
    """Uwagi do raportu: mniej niż 8 sąsiadów (protokół v1 mówi o 8) i PASS, którego nie da się złożyć w lotach."""
    out = []
    short = [f"nr {r['nr']} ({len(r['sasiedzi'])})" for r in results if len(r["sasiedzi"]) < 8]
    if short:
        out.append("- Protokół v1 mówi o 8 sąsiadach. Strategie z jednym parametrem mają ich mniej: " + ", ".join(short)
                   + ". Sprawdzenie odporności (kryterium 6) jest dla nich słabsze.")
    for r in results:
        if r["verdict"] == "PASS" and not feasible(r):
            o, s = r["bazowy"]["periods"]["od 2025"], r["stresowy"]["periods"]["od 2025"]
            out.append(f"- Nr {r['nr']}: PASS tylko w widoku modelu. Sharpe {o['sharpe']:.2f} przy progu 0,70, "
                       f"w stresie {s['sharpe']:.2f}. Przy 2 500 USD nie da się go złożyć w lotach, więc nie idzie na papier.")
    return out


def feasible(r) -> bool:
    return all(0 < v["najmniejszy_lot_usd"] <= v["budzet_usd"] for v in r["wykonalnosc_2500"].values())


def verdict_text(r) -> str:
    if r["verdict"] != "PASS":
        return r["verdict"]
    return "PASS w widoku modelu" + ("" if feasible(r) else ", niewykonalny przy 2 500 USD")


def report(results, dca) -> str:
    L = ["# Pakiet 40 strategii — etap 1: backtest D1 (reguły v2)", "",
         f"- Obliczono: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, `research/pakiet40/run_etap1.py`. "
         "Reguły: `REGULY_ETAP1.md` w wersji 2, zapisane i wypchnięte przed tym liczeniem.",
         "- Wynik wersji 1 (26.11) jest wycofany: liczył wykonanie na zamknięciu dnia sygnału, czyli zaglądał w przyszłość.",
         "- Status: obliczenie modelu offline, nie rekord RUN ani zgoda na handel. Widok modelu: wagi bez lota, bez dźwigni; "
         "między decyzjami pozycja trzyma stałą liczbę jednostek (jak `run_seria2`).",
         "- Wykonanie bazowe: otwarcie t+1; opóźnienie: otwarcie t+2; zamknięcie t tylko informacyjnie.",
         f"- Werdykt: protokół v1, 6 z 6 na okresie od 01.01.2025 (oglądanym wielokrotnie). 11 prób; DSR przy {PRIOR_TRIALS + len(results)} próbach "
         f"oraz, jako wrażliwość, przy {PRIOR_TRIALS + V1_TRIALS + len(results)} (z 12 próbami wycofanej wersji 1).",
         "", "## Wyniki", "", "W komórce: zwrot łączny / roczny / Sharpe / największe obsunięcie (koszt bazowy, otwarcie t+1, "
         "o ile nie zaznaczono inaczej). Okres zaczyna się od pierwszej świecy ciągłych danych rynku.", "",
         "| Nr | Strategia | Werdykt | DSR (N=71 / N=83) | Całość | 2009–2018 | 2019–2024 | od 2025 | Kup i trzymaj od 2025 | Stres od 2025 | Opóźnienie t+2 od 2025 | Śr. ekspozycja |",
         "|---:|---|---|---:|---|---|---|---|---|---|---|---:|"]
    for r in results:
        b = r["bazowy"]["periods"]
        dsr_txt = "—" if r["dsr"] is None else f"{r['dsr']:.2f} / {r['dsr_83']:.2f}"
        L.append(f"| {r['nr']} | {r['name']} | {verdict_text(r)}" + (f" ({'; '.join(r['failed'])})" if r["failed"] else "")
                 + f" | {dsr_txt} | "
                 + " | ".join(fmt(x) for x in (b["całość"], b["2009–2018"], b["2019–2024"], b["od 2025"],
                                                r["kup_i_trzymaj"]["periods"]["od 2025"],
                                                r["stresowy"]["periods"]["od 2025"], r["opoznienie_t2"]["periods"]["od 2025"]))
                 + f" | {r['bazowy']['exposure'] * 100:.0f}% |")
    L += ["", "## Wykonanie na zamknięciu dnia sygnału (tylko informacyjnie, optymistycznie)", "",
          "| Nr | Strategia | Całość | od 2025 |", "|---:|---|---|---|"]
    for r in results:
        if "zamkniecie_informacyjnie" in r:
            p = r["zamkniecie_informacyjnie"]["periods"]
            L.append(f"| {r['nr']} | {r['name']} | {fmt(p['całość'])} | {fmt(p['od 2025'])} |")
    L += ["", "## Sąsiedzi ±20% (kryterium 6, zwrot od 2025, koszt bazowy)", ""]
    for r in results:
        vals = ", ".join(f"{'/'.join(f'{k}={v}' for k, v in n['params'].items())}: "
                         f"{'—' if not n['od 2025'] else format(n['od 2025']['total'] * 100, '+.1f') + '%'}" for n in r["sasiedzi"])
        L.append(f"- {r['nr']} {r['name']}: {vals}")
    L += ["", "## Wykonalność przy 2 500 USD (najmniejszy lot przy ostatniej cenie)", "",
          "| Nr | Rynek | Najmniejszy lot [USD] | Największy budżet rynku [USD] | Wykonalne |", "|---:|---|---:|---:|---|"]
    for r in results:
        for name, v in r["wykonalnosc_2500"].items():
            L.append(f"| {r['nr']} | {name} | {v['najmniejszy_lot_usd']:.0f} | {v['budzet_usd']:.0f} | "
                     f"{'tak' if 0 < v['najmniejszy_lot_usd'] <= v['budzet_usd'] else 'NIE'} |")
    L += ["", "## 7. DCA BTC vs jednorazowo (bez werdyktu, poza rejestrem)", "",
          f"- Okres {dca['start']} – {dca['end']}, 100 USD co tydzień: wpłacono {dca['wplacone']:.0f} USD; "
          f"DCA {dca['dca_wartosc']:.0f} USD, jednorazowo {dca['jednorazowo_wartosc']:.0f} USD "
          f"(największe obsunięcie po drodze {dca['jednorazowo_max_obsuniecie'] * 100:.0f}%).",
          "", "## Czego ten wynik nie mówi", "",
          "- Od 2025 to niecałe dwa lata; okres był oglądany przy wcześniejszych hipotezach.",
          "- Świece D1 są w czasie serwera brokera: IBS (nr 8) i przełom miesiąca (nr 21) to przybliżenie wersji ze źródła.",
          "- SP500.r zastępuje SPY/QQQ; nr 14 (overnight drift) jest w etapie 2.",
          "- Dane: każdy rynek liczony od ostatniej przerwy w świecach dłuższej niż 10 dni (jak `run_seria2`). "
          "SP500.r ma lukę 30.04.2011–15.03.2018, więc SP500.r, XAUUSD+, XAGUSD i USOUSD zaczynają się w 03.2018, "
          "BTCUSD w 05.2017, Forex w 11.2007. Kolumna 2009–2018 dla tych rynków to w praktyce tylko 2018. "
          "Poprawkę dodano po pierwszym przeliczeniu wersji 2, gdy luka dawała ujemny kapitał w scenariuszu stresowym; "
          "werdykty i DSR (liczone od 2025) się nie zmieniły.",
          "- Finansowanie liczone z dzisiejszych swapów dla całej historii, także dla lat niskich stóp. Płacone jest z gotówki, "
          "więc przy długim trzymaniu bez nowej decyzji waga pozycji rośnie ponad 1 (jak na rachunku CFD).",
          "- „Kup i trzymaj” wchodzi na początku każdego okresu osobno. W pierwszym przeliczeniu wersji 2 wchodził w 2018 "
          "i do 2025 miał już wagę około 1,6 od zapłaconego finansowania, co zawyżało jego obsunięcie i ułatwiało kryterium 3 "
          "(zysk do obsunięcia lepszy niż kup i trzymaj).",
          *few_neighbours(results),
          "- DSR: rozrzut Sharpe'a liczony z 11 prób tego etapu (Sharpe'ów dziennych z wcześniejszych 60 prób nie mamy w jednym zbiorze)."]
    return "\n".join(L) + "\n"


def main() -> int:
    spreads = bt.s2.load_spreads(bt.s2.SPREAD_REPORT)
    symbols = sorted({s for v in st.STRATEGIES.values() for s in v[1]} | {"BTCUSD"})
    cache = {s: bt.load(s, spreads=spreads) for s in symbols}
    results = [evaluate(nr, cache) for nr in st.STRATEGIES]
    add_dsr(results)
    dca = dca_btc(cache["BTCUSD"])
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "wynik_etap1.json").write_text(json.dumps(
        {"generated_at": datetime.now(timezone.utc).isoformat(), "rules": "REGULY_ETAP1.md v2",
         "status": "OFFLINE_UNQUALIFIED: obliczenie modelu, nie rekord RUN", "data_sha256": bt.data_hashes(symbols),
         "results": results, "dca_btc": dca}, ensure_ascii=False, indent=1), encoding="utf-8")
    (REPORTS / "WYNIK_ETAP1.md").write_text(report(results, dca), encoding="utf-8")
    for r in results:
        print(r["nr"], r["name"], r["verdict"], r["failed"], None if r["dsr"] is None else round(r["dsr"], 3))
    return 0


if __name__ == "__main__":
    sys.exit(main())
