"""Backtest D1 pakietu 40 strategii (etap 1) — widok modelu, koszty jak w serii 2. Tylko obliczenia.

Reguły: research/pakiet40/REGULY_ETAP1.md (zapisane przed liczeniem). Brak połączenia z brokerem i zleceń.

Model rachunku (wagi jako ułamek kapitału, bez lota, bez dźwigni):
- dzień t ma dwa odcinki: noc (zamknięcie t-1 → otwarcie t) i sesję (otwarcie t → zamknięcie t);
- strategia daje dla każdego dnia wagi `on[t]` (noc przed t) i `day[t]` (sesja t), liczone wyłącznie
  z danych do zamknięcia t-1 (albo do otwarcia t, gdy wykonanie jest na otwarciu);
- koszt zmiany wagi: |Δw| × (stawka strony z run_seria2.side_rate + prowizja jako część wartości);
- finansowanie pozycji trzymanej przez noc: |w| × run_seria2.financing_rate × dni kalendarzowe / 365.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "research" / "daily-trend" / "scripts"))

import run_seria2 as s2  # noqa: E402

DATA = ROOT / "research" / "daily-data" / "data" / "uniwersum_seria2_2026-11-20"
LOT_COMMISSION_SIDE = 3.0  # USD za stronę od pełnego lota: Forex i metale (tabela brokera)
LOT_COMMISSION_PATHS = ("Forex", "Gold", "Silver")
OOS_START = "2025-01-01"
PERIODS = (("2009–2018", "0000", "2018-12-31"), ("2019–2024", "2019-01-01", "2024-12-31"),
           ("od 2025", OOS_START, "9999"))


# ---------- dane ----------

@dataclass
class Bars:
    name: str
    dates: list[str]
    o: list[float]
    h: list[float]
    l: list[float]
    c: list[float]
    costs: s2.Costs
    commission: float = 0.0       # prowizja jako część wartości transakcji (od ostatniej ceny)
    min_lot_value: float = 0.0    # wartość najmniejszego lota przy ostatniej cenie (USD)


def load(symbol: str, folder: Path = DATA, spreads: dict | None = None) -> Bars:
    market = s2.market_from_files(folder, symbol, spread=(spreads or {}).get(symbol))
    meta = json.loads((folder / f"{symbol}_D1.meta.json").read_text(encoding="utf-8"))
    with (folder / f"{symbol}_D1.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    o, h, l, c = ([float(r[k]) for r in rows] for k in ("open", "high", "low", "close"))
    contract, last = float(meta["trade_contract_size"]), c[-1]
    commission = (LOT_COMMISSION_SIDE / (contract * last)
                  if str(meta.get("path", "")).startswith(LOT_COMMISSION_PATHS) else 0.0)
    return Bars(symbol, [r["date"] for r in rows], o, h, l, c, market.costs, commission,
                float(meta["volume_min"]) * contract * last)


def data_hashes(symbols, folder: Path = DATA) -> dict[str, str]:
    return {s: hashlib.sha256((folder / f"{s}_D1.csv").read_bytes()).hexdigest() for s in symbols}


def align(markets: list[Bars]) -> list[Bars]:
    """Wspólny kalendarz (część wspólna dat) dla strategii na kilku rynkach."""
    common = sorted(set.intersection(*(set(m.dates) for m in markets)))
    out = []
    for m in markets:
        idx = {d: i for i, d in enumerate(m.dates)}
        pick = [idx[d] for d in common]
        out.append(Bars(m.name, common, [m.o[i] for i in pick], [m.h[i] for i in pick], [m.l[i] for i in pick],
                        [m.c[i] for i in pick], m.costs, m.commission, m.min_lot_value))
    return out


# ---------- wskaźniki (wartość w t liczona z danych do t włącznie) ----------

def sma(x, n):
    out, run = [math.nan] * len(x), 0.0
    for i, v in enumerate(x):
        run += v
        if i >= n:
            run -= x[i - n]
        if i >= n - 1:
            out[i] = run / n
    return out


def ema(x, n):
    out, k, prev = [math.nan] * len(x), 2 / (n + 1), None
    for i, v in enumerate(x):
        if math.isnan(v):
            continue
        prev = v if prev is None else prev + k * (v - prev)
        out[i] = prev
    return out


def rolling_std(x, n):
    out = [math.nan] * len(x)
    for i in range(n - 1, len(x)):
        out[i] = statistics.pstdev(x[i - n + 1:i + 1])
    return out


def rsi(c, n):
    out, gain, loss = [math.nan] * len(c), None, None
    for i in range(1, len(c)):
        ch = c[i] - c[i - 1]
        g, ls = max(ch, 0.0), max(-ch, 0.0)
        if i <= n:
            gain = (gain or 0.0) + g / n
            loss = (loss or 0.0) + ls / n
            if i < n:
                continue
        else:
            gain = (gain * (n - 1) + g) / n
            loss = (loss * (n - 1) + ls) / n
        out[i] = 100.0 if loss == 0 else 100 - 100 / (1 + gain / loss)
    return out


def atr(h, l, c, n):
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(c))]
    out, prev = [math.nan] * len(c), None
    for i, v in enumerate(tr):
        if i < n - 1:
            continue
        prev = sum(tr[:n]) / n if prev is None else (prev * (n - 1) + v) / n
        out[i] = prev
    return out


def supertrend_up(h, l, c, n=10, mult=3.0):
    """True, gdy Supertrend jest wzrostowy na zamknięciu t."""
    a = atr(h, l, c, n)
    up, dn, trend = [math.nan] * len(c), [math.nan] * len(c), [False] * len(c)
    for i in range(len(c)):
        if math.isnan(a[i]):
            continue
        mid = (h[i] + l[i]) / 2
        bu, bd = mid - mult * a[i], mid + mult * a[i]
        if i > 0 and not math.isnan(up[i - 1]):
            bu = max(bu, up[i - 1]) if c[i - 1] > up[i - 1] else bu
            bd = min(bd, dn[i - 1]) if c[i - 1] < dn[i - 1] else bd
            prev = trend[i - 1]
            trend[i] = c[i] > dn[i - 1] if not prev else c[i] >= up[i - 1]
        else:
            trend[i] = c[i] > mid
        up[i], dn[i] = bu, bd
    return trend


def vol(c, n=60):
    r = [math.nan] + [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    out = [math.nan] * len(c)
    for i in range(n, len(c)):
        out[i] = statistics.pstdev(r[i - n + 1:i + 1])
    return out


# ---------- od decyzji do wag na odcinkach ----------

def schedule(signal: list[float], how: str) -> tuple[list[float], list[float]]:
    """signal[t] = waga zdecydowana na zamknięciu t. Zwraca (noc[t], sesja[t])."""
    n = len(signal)
    on, day = [0.0] * n, [0.0] * n
    for t in range(1, n):
        if how == "close":            # wykonanie na zamknięciu t-1: trzymamy przez noc i sesję t
            on[t] = day[t] = signal[t - 1]
        elif how == "open":           # wykonanie na otwarciu t: noc z poprzednią pozycją
            on[t] = signal[t - 2] if t >= 2 else 0.0
            day[t] = signal[t - 1]
        elif how == "overnight":      # od zamknięcia t-1 do otwarcia t
            on[t] = signal[t - 1]
        else:
            raise ValueError(how)
    return on, day


def delayed(weights: tuple[list[float], list[float]]) -> tuple[list[float], list[float]]:
    on, day = weights
    return [0.0] + on[:-1], [0.0] + day[:-1]


# ---------- symulacja ----------

@dataclass
class Run:
    dates: list[str]
    returns: list[float]                       # dzienny wynik netto
    exposure: list[float]
    costs: dict = field(default_factory=lambda: {"spread_prowizja": 0.0, "finansowanie": 0.0})
    changes: int = 0


def simulate(markets: list[Bars], weights: list[tuple[list[float], list[float]]], scenario: str = "base") -> Run:
    """Rachunek modelu na wspólnym kalendarzu markets[0].dates."""
    dates = markets[0].dates
    n = len(dates)
    run = Run(dates, [0.0] * n, [0.0] * n)
    prev_day = [0.0] * len(markets)
    for t in range(1, n):
        days = (date.fromisoformat(dates[t]) - date.fromisoformat(dates[t - 1])).days
        g_on = g_day = cost = fin = expo = 0.0
        for k, m in enumerate(markets):
            on, day = weights[k][0][t], weights[k][1][t]
            rate = s2.side_rate(m.costs, scenario) + m.commission * (s2.STRESS_COMMISSION if scenario == "stress" else 1)
            turn = abs(on - prev_day[k]) + abs(day - on)
            if turn > 1e-12:
                run.changes += 1
            cost += turn * rate
            if on:
                fin += abs(on) * s2.financing_rate(m.costs, scenario, 1 if on > 0 else -1) * days / 365
            g_on += on * (m.o[t] / m.c[t - 1] - 1)
            g_day += day * (m.c[t] / m.o[t] - 1)
            expo += abs(day)
            prev_day[k] = day
        run.returns[t] = (1 + g_on) * (1 + g_day) - 1 - cost - fin
        run.exposure[t] = expo
        run.costs["spread_prowizja"] += cost
        run.costs["finansowanie"] += fin
    return run


# ---------- miary ----------

def stats(dates, returns, start="0000", end="9999") -> dict | None:
    pick = [(d, r) for d, r in zip(dates, returns) if start <= d <= end]
    if len(pick) < 60:
        return None
    equity, peak, dd, quarters = 1.0, 1.0, 0.0, {}
    for d, r in pick:
        equity *= 1 + r
        peak = max(peak, equity)
        dd = max(dd, 1 - equity / peak)
        q = f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"
        quarters[q] = quarters.get(q, 1.0) * (1 + r)
    years = max((date.fromisoformat(pick[-1][0]) - date.fromisoformat(pick[0][0])).days / 365.25, 1e-9)
    per_year = len(pick) / years
    rs = [r for _, r in pick]
    sd = statistics.pstdev(rs)
    return {"start": pick[0][0], "end": pick[-1][0], "total": equity - 1, "cagr": equity ** (1 / years) - 1,
            "sharpe": statistics.fmean(rs) / sd * math.sqrt(per_year) if sd > 0 else 0.0, "max_dd": dd,
            "pos_quarters": sum(v > 1 for v in quarters.values()) / len(quarters), "quarters": len(quarters)}


def verdict(base: dict | None, stress: dict | None, bench: dict | None) -> tuple[str, list[str]]:
    """Kryteria 1–5 protokołu v1 na okresie od 2025 (kryterium 6 nie dotyczy: brak strojenia)."""
    if not base or not stress or not bench:
        return "BRAK DANYCH", []
    calmar = lambda s: s["cagr"] / s["max_dd"] if s["max_dd"] > 0 else math.inf  # noqa: E731
    checks = [("koszt stresowy > 0", stress["total"] > 0), ("Sharpe ≥ 0,7", base["sharpe"] >= 0.7),
              ("zysk/obsunięcie > kup i trzymaj", calmar(base) > calmar(bench)), ("obsunięcie ≤ 25%", base["max_dd"] <= 0.25),
              ("≥ 60% dodatnich kwartałów", base["pos_quarters"] >= 0.6)]
    return ("PASS" if all(ok for _, ok in checks) else "FAIL"), [name for name, ok in checks if not ok]
