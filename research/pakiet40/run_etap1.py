"""Etap 1 pakietu 40: backtest 12 strategii D1 + porównanie DCA BTC. Wynik: research/pakiet40/reports/.

Uruchomienie (główne .venv): .venv\\Scripts\\python.exe research\\pakiet40\\run_etap1.py
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import backtest_d1 as bt  # noqa: E402
import strategie_etap1 as st  # noqa: E402

REPORTS = Path(__file__).resolve().parent / "reports"
CAPITAL = 2500.0


def combine(runs: list[bt.Run]) -> tuple[list[str], list[float], float]:
    dates = sorted({d for r in runs for d in r.dates})
    maps = [dict(zip(r.dates, r.returns)) for r in runs]
    expo = [dict(zip(r.dates, r.exposure)) for r in runs]
    n = len(runs)
    rets = [sum(m.get(d, 0.0) for m in maps) / n for d in dates]
    avg_expo = sum(sum(e.get(d, 0.0) for e in expo) / n for d in dates) / max(len(dates), 1)
    return dates, rets, avg_expo


def sleeves(nr, fn, kind, markets):
    """Lista (rynki, wagi) i ten sam kształt dla kup i trzymaj."""
    if kind == "multi":
        ms = bt.align(markets)
        w = fn(ms)
        hold = [bt.schedule([1.0 / len(ms)] * len(ms[0].c), "close") for _ in ms]
        return [(ms, w)], [(ms, hold)]
    out, hold = [], []
    for m in markets:
        out.append(([m], [st.sleeve_weights(nr, fn, m)]))
        hold.append(([m], [bt.schedule([1.0] * len(m.c), "close")]))
    return out, hold


def evaluate(nr, name, symbols, fn, kind, cache):
    markets = [cache[s] for s in symbols]
    strat, hold = sleeves(nr, fn, kind, markets)
    result = {"nr": nr, "name": name, "markets": symbols, "kind": kind}
    series = {}
    for label, scenario, delay in (("bazowy", "base", False), ("stresowy", "stress", False),
                                   ("bazowy_opoznienie", "base", True)):
        runs = [bt.simulate(ms, [bt.delayed(x) for x in w] if delay else w, scenario) for ms, w in strat]
        dates, rets, expo = combine(runs)
        series[label] = (dates, rets)
        result[label] = {"periods": {p: bt.stats(dates, rets, a, b) for p, a, b in bt.PERIODS},
                         "all": bt.stats(dates, rets), "exposure": expo,
                         "changes": sum(r.changes for r in runs),
                         "costs": {k: sum(r.costs[k] for r in runs) / len(runs) for k in runs[0].costs}}
    hruns = [bt.simulate(ms, w, "base") for ms, w in hold]
    hd, hr, _ = combine(hruns)
    result["kup_i_trzymaj"] = {"periods": {p: bt.stats(hd, hr, a, b) for p, a, b in bt.PERIODS}, "all": bt.stats(hd, hr)}
    oos = bt.OOS_START
    result["verdict"], result["failed"] = bt.verdict(bt.stats(*series["bazowy"], oos), bt.stats(*series["stresowy"], oos),
                                                     bt.stats(hd, hr, oos))
    # Budżet rynku przy 2 500 USD: największa waga, jaką strategia mu nadaje (z udziałem rękawu).
    share = 1 / len(strat)
    budget = {}
    for ms, w in strat:
        for m, (on, day) in zip(ms, w):
            peak = max(max(map(abs, on)), max(map(abs, day)))
            budget[m.name] = max(budget.get(m.name, 0.0), CAPITAL * share * peak)
    result["wykonalnosc_2500"] = {m.name: {"najmniejszy_lot_usd": round(m.min_lot_value, 2),
                                           "budzet_usd": round(budget.get(m.name, 0.0), 2)} for m in markets}
    return result


def dca_btc(btc: bt.Bars, weekly=100.0) -> dict:
    dates, closes = btc.dates, btc.c
    units, invested, values, peak, dd = 0.0, 0.0, [], 0.0, 0.0
    last_week = None
    for d, c in zip(dates, closes):
        wk = date.fromisoformat(d).isocalendar()[:2]
        if wk != last_week:
            units += weekly * (1 - 0.0005) / c
            invested += weekly
            last_week = wk
        v = units * c
        peak = max(peak, v - invested)
        values.append(v)
    lump_units = invested * (1 - 0.0005) / closes[0]
    value_dca, value_lump = units * closes[-1], lump_units * closes[-1]
    eq_lump = [lump_units * c for c in closes]
    pk, mdd = 0.0, 0.0
    for v in eq_lump:
        pk = max(pk, v)
        mdd = max(mdd, 1 - v / pk)
    return {"start": dates[0], "end": dates[-1], "wplacone": invested, "dca_wartosc": value_dca,
            "jednorazowo_wartosc": value_lump, "jednorazowo_max_obsuniecie": mdd}


def fmt(s):
    if not s:
        return "— | — | — | —"
    return f"{s['total'] * 100:+.1f}% | {s['cagr'] * 100:+.1f}% | {s['sharpe']:.2f} | {s['max_dd'] * 100:.1f}%"


def report(results, dca, hashes) -> str:
    L = ["# Pakiet 40 strategii — etap 1: backtest D1", "",
         f"- Obliczono: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, `research/pakiet40/run_etap1.py`. Reguły: `REGULY_ETAP1.md` (zapisane przed liczeniem).",
         "- Status: obliczenie modelu offline, nie rekord RUN ani zgoda na handel. Widok modelu (wagi ciągłe, bez lota, bez dźwigni).",
         "- Koszty: spread, prowizja od lota (Forex i metale), finansowanie przez noc; scenariusz bazowy, stresowy i bazowy z opóźnieniem o świecę.",
         "- Werdykt: kryteria 1–5 protokołu v1 na okresie od 01.01.2025 (oglądanym wielokrotnie). To 12 kolejnych prób; "
         "pojedynczy PASS może być przypadkiem i dopuszcza najwyżej do papieru.",
         "- Dane: kopia `uniwersum_seria2_2026-11-20`, sumy SHA-256 w `wynik_etap1.json`.", "",
         "## Wyniki (koszt bazowy)", "",
         "Kolumny okresów: zwrot łączny | roczny | Sharpe | największe obsunięcie.", "",
         "| Nr | Strategia | Rynki | Werdykt (od 2025) | Całość | 2009–2018 | 2019–2024 | od 2025 | Kup i trzymaj od 2025 | Stres od 2025 | Opóźnienie od 2025 | Śr. ekspozycja |",
         "|---:|---|---|---|---|---|---|---|---|---|---|---:|"]
    for r in results:
        b = r["bazowy"]
        L.append(f"| {r['nr']} | {r['name']} | {', '.join(r['markets'])} | {r['verdict']}"
                 + (f" ({'; '.join(r['failed'])})" if r["failed"] else "") + " | "
                 + " | ".join(fmt(x) for x in (b["all"], b["periods"]["2009–2018"], b["periods"]["2019–2024"],
                                                b["periods"]["od 2025"], r["kup_i_trzymaj"]["periods"]["od 2025"],
                                                r["stresowy"]["periods"]["od 2025"], r["bazowy_opoznienie"]["periods"]["od 2025"]))
                 + f" | {b['exposure'] * 100:.0f}% |")
    L += ["", "## Wykonalność przy 2 500 USD (najmniejszy lot przy ostatniej cenie)", "",
          "| Nr | Rynek | Najmniejszy lot [USD] | Budżet rękawu [USD] | Wykonalne |", "|---:|---|---:|---:|---|"]
    for r in results:
        for name, v in r["wykonalnosc_2500"].items():
            L.append(f"| {r['nr']} | {name} | {v['najmniejszy_lot_usd']:.0f} | {v['budzet_usd']:.0f} | "
                     f"{'tak' if v['najmniejszy_lot_usd'] <= v['budzet_usd'] else 'NIE'} |")
    L += ["", "## 7. DCA BTC vs jednorazowo (bez werdyktu)", "",
          f"- Okres {dca['start']} – {dca['end']}, 100 USD co tydzień: wpłacono {dca['wplacone']:.0f} USD.",
          f"- DCA: wartość końcowa {dca['dca_wartosc']:.0f} USD. Ta sama kwota jednorazowo na początku: {dca['jednorazowo_wartosc']:.0f} USD "
          f"(największe obsunięcie po drodze {dca['jednorazowo_max_obsuniecie'] * 100:.0f}%).",
          "- To porównanie sposobu wejścia, nie strategia z przewagą; zależy głównie od tego, kiedy zaczynamy.",
          "", "## Czego ten wynik nie mówi", "",
          "- Od 2025 to niecałe dwa lata i 7–8 kwartałów; okres był oglądany przy wcześniejszych hipotezach.",
          "- SP500.r zastępuje SPY/QQQ; wyniki na ETF-ach (prowizja 6 USD za transakcję) byłyby gorsze dla strategii z częstym handlem.",
          "- Risk parity bez obligacji nie jest „All Weather” z tabeli.",
          "- Strategie intraday i wymagające danych spoza MT5 są w etapach 2 i 3."]
    return "\n".join(L) + "\n"


def main() -> int:
    spreads = bt.s2.load_spreads(bt.s2.SPREAD_REPORT)
    symbols = sorted({s for _, _, ms, _, _ in st.STRATEGIES for s in ms})
    cache = {s: bt.load(s, spreads=spreads) for s in symbols}
    results = [evaluate(nr, name, ms, fn, kind, cache) for nr, name, ms, fn, kind in st.STRATEGIES]
    dca = dca_btc(cache["BTCUSD"])
    hashes = bt.data_hashes(symbols)
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "wynik_etap1.json").write_text(json.dumps({"generated_at": datetime.now(timezone.utc).isoformat(),
                                                         "status": "OFFLINE_UNQUALIFIED: obliczenie modelu, nie rekord RUN",
                                                         "data_sha256": hashes, "results": results, "dca_btc": dca},
                                                        ensure_ascii=False, indent=1), encoding="utf-8")
    (REPORTS / "WYNIK_ETAP1.md").write_text(report(results, dca, hashes), encoding="utf-8")
    for r in results:
        print(r["nr"], r["name"], r["verdict"], r["failed"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
