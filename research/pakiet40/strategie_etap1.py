"""Strategie etapu 1 pakietu 40 (reguły: REGULY_ETAP1.md, wersja 2). Każda funkcja zwraca wagi (noc, sesja).

Sygnał liczony z danych do zamknięcia t; `how` mówi, kiedy wykonać: "open" = otwarcie t+1 (bazowo),
"close" = zamknięcie t (tylko informacyjnie, optymistycznie). Parametry główne są domyślne; sąsiedzi ±20%
są w NEIGHBOURS.
"""
from __future__ import annotations

import math
from datetime import date

import backtest_d1 as bt


def _ok(*values):
    return not any(isinstance(v, float) and math.isnan(v) for v in values)


# ---------- jednorynkowe ----------

def rsi2_connors(m, how="open", rsi_max=10, trend=200, exit_sma=5):
    return bt.schedule(rsi2_signal(m.c, rsi_max, trend, exit_sma), how)


def rsi2_signal(closes, rsi_max=10, trend=200, exit_sma=5):
    """Pozycja po zamknięciu t (1 albo 0), liczona z zamknięć do t włącznie. Używa jej też paper."""
    s_t, s_x, r = bt.sma(closes, trend), bt.sma(closes, exit_sma), bt.rsi(closes, 2)
    sig, pos = [0.0] * len(closes), 0.0
    for t in range(len(closes)):
        if _ok(s_t[t], s_x[t], r[t]):
            if pos == 0 and closes[t] > s_t[t] and r[t] < rsi_max:
                pos = 1.0
            elif pos and closes[t] > s_x[t]:
                pos = 0.0
        sig[t] = pos
    return sig


def ibs_band(m, how="open", mult=2.5, ibs_max=0.3):
    rng = bt.sma([h - l for h, l in zip(m.h, m.l)], 25)
    sig, pos = [0.0] * len(m.c), 0.0
    for t in range(len(m.c)):
        if t >= 10 and _ok(rng[t]):
            band = max(m.h[t - 9:t + 1]) - mult * rng[t]
            ibs = (m.c[t] - m.l[t]) / (m.h[t] - m.l[t]) if m.h[t] > m.l[t] else 0.5
            if pos == 0 and m.c[t] < band and ibs < ibs_max:
                pos = 1.0
            elif pos and m.c[t] > m.h[t - 1]:
                pos = 0.0
        sig[t] = pos
    return bt.schedule(sig, how)


def sma_timing(m, how="open", n=200):
    s = bt.sma(m.c, n)
    return bt.schedule([1.0 if _ok(s[t]) and m.c[t] > s[t] else 0.0 for t in range(len(m.c))], how)


def bollinger_sma200(m, how="open", period=20, width=2.0):
    mid, sd, s200 = bt.sma(m.c, period), bt.rolling_std(m.c, period), bt.sma(m.c, 200)
    sig, pos = [0.0] * len(m.c), 0.0
    for t in range(len(m.c)):
        if _ok(mid[t], sd[t], s200[t]):
            if pos == 0 and m.c[t] < mid[t] - width * sd[t] and m.c[t] > s200[t]:
                pos = 1.0
            elif pos and m.c[t] > mid[t]:
                pos = 0.0
        sig[t] = pos
    return bt.schedule(sig, how)


def _busdays_left_in_month(d: date) -> int:
    """Sesje (pon–pt) po dniu d do końca miesiąca; z kalendarza, nie z danych (bez zaglądania w przyszłość)."""
    left, x = 0, d
    while True:
        x = date.fromordinal(x.toordinal() + 1)
        if x.month != d.month:
            return left
        left += x.weekday() < 5


def turn_of_month(m, how="open", before_end=4, after_start=3):
    sig, seen, month = [0.0] * len(m.c), 0, None
    for t, ds in enumerate(m.dates):
        d = date.fromisoformat(ds)
        if d.month != month:
            month, seen = d.month, 0
        seen += 1
        # pozycja po zamknięciu t: od before_end-tej sesji przed końcem do after_start-tej sesji nowego miesiąca
        sig[t] = 1.0 if _busdays_left_in_month(d) <= before_end - 1 or seen <= after_start - 1 else 0.0
    return bt.schedule(sig, how)


def golden_cross(m, how="open", fast=50, slow=200):
    a, b = bt.sma(m.c, fast), bt.sma(m.c, slow)
    return bt.schedule([1.0 if _ok(a[t], b[t]) and a[t] > b[t] else 0.0 for t in range(len(m.c))], how)


def ema_cross(m, how="open", fast=9, slow=21, both_sides=None):
    both = (m.name == "EURUSD+") if both_sides is None else both_sides
    a, b = bt.ema(m.c, fast), bt.ema(m.c, slow)
    sig = [(1.0 if a[t] > b[t] else (-1.0 if both else 0.0)) if t >= slow else 0.0 for t in range(len(m.c))]
    return bt.schedule(sig, how)


def supertrend_dema(m, how="open", atr_n=10, mult=3.0):
    up = bt.supertrend_up(m.h, m.l, m.c, atr_n, mult)
    e1 = bt.ema(m.c, 200)
    e2 = bt.ema(e1, 200)
    dema = [2 * x - y for x, y in zip(e1, e2)]
    return bt.schedule([1.0 if t >= 400 and up[t] and m.c[t] > dema[t] else 0.0 for t in range(len(m.c))], how)


# ---------- wielorynkowe (wspólny kalendarz) ----------

def risk_parity(ms, how="open", window=60):
    vols = [bt.vol(m.c, window) for m in ms]
    n = len(ms[0].c)
    sigs, current = [[0.0] * n for _ in ms], [0.0] * len(ms)
    for t in range(n):
        month_end = t + 1 < n and ms[0].dates[t + 1][:7] != ms[0].dates[t][:7]
        if month_end and all(_ok(v[t]) and v[t] > 0 for v in vols):
            inv = [1 / v[t] for v in vols]
            current = [x / sum(inv) for x in inv]
        for k in range(len(ms)):
            sigs[k][t] = current[k]
    return [bt.schedule(s, how) for s in sigs]


def pairs_zscore(ms, how="open", window=60, entry=2.0, exit_=0.5):
    x, y = (list(map(math.log, m.c)) for m in ms)  # x = XAU, y = XAG
    T, n = len(x), window
    wx, wy, state = [0.0] * T, [0.0] * T, 0
    for t in range(T):
        if t >= n:
            xs, ys = x[t - n + 1:t + 1], y[t - n + 1:t + 1]
            mx, my = sum(xs) / n, sum(ys) / n
            vx = sum((a - mx) ** 2 for a in xs)
            beta = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / vx if vx > 0 else 0.0
            spread = [b - beta * a for a, b in zip(xs, ys)]
            mean = sum(spread) / n
            sd = math.sqrt(sum((s - mean) ** 2 for s in spread) / n)
            z = (spread[-1] - mean) / sd if sd > 0 else 0.0
            if state == 0 and z > entry:
                state = -1     # srebro drogie: krótkie srebro, długie złoto
            elif state == 0 and z < -entry:
                state = 1
            elif state and abs(z) < exit_:
                state = 0
        wy[t], wx[t] = 0.5 * state, -0.5 * state
    return [bt.schedule(wx, how), bt.schedule(wy, how)]


def turtle(ms, how="open", entry=20, exit_=10):
    """Wielkość 1/zmienność (z 60 dni) ustalana przy wejściu i stała do wyjścia; suma |wag| ≤ 1."""
    vols = [bt.vol(m.c, 60) for m in ms]
    n = len(ms[0].c)
    sigs = [[0.0] * n for _ in ms]
    state, size = [0] * len(ms), [0.0] * len(ms)
    for t in range(n):
        ready = all(_ok(v[t]) and v[t] > 0 for v in vols)
        inv = [1 / v[t] for v in vols] if ready else None
        for k, m in enumerate(ms):
            if t >= entry and ready:
                hi, lo = max(m.h[t - entry:t]), min(m.l[t - entry:t])
                hx, lx = max(m.h[t - exit_:t]), min(m.l[t - exit_:t])
                if state[k] == 0 and (m.c[t] > hi or m.c[t] < lo):
                    state[k] = 1 if m.c[t] > hi else -1
                    size[k] = inv[k] / sum(inv)
                elif (state[k] == 1 and m.c[t] < lx) or (state[k] == -1 and m.c[t] > hx):
                    state[k], size[k] = 0, 0.0
            sigs[k][t] = state[k] * size[k]
    return [bt.schedule(s, how) for s in sigs]


# ---------- spis ----------

def grid(**axes):
    """Siatka parametrów bez punktu głównego (pierwsza wartość osi to wartość główna)."""
    keys = list(axes)
    combos = [{}]
    for key in keys:
        combos = [dict(c, **{key: v}) for c in combos for v in axes[key]]
    main = {k: axes[k][0] for k in keys}
    return [c for c in combos if c != main]


SINGLE, MULTI = "single", "multi"
# nr: (nazwa, rynki, funkcja, rodzaj, sąsiedzi)
STRATEGIES = {
    2: ("RSI(2) Connorsa", ["SP500.r"], rsi2_connors, SINGLE, grid(rsi_max=[10, 8, 12], trend=[200, 160, 240])),
    8: ("IBS + dolne pasmo", ["SP500.r"], ibs_band, SINGLE, grid(mult=[2.5, 2.0, 3.0], ibs_max=[0.3, 0.24, 0.36])),
    15: ("Timing SMA200", ["SP500.r"], sma_timing, SINGLE, grid(n=[200, 160, 240])),
    17: ("Bollinger + SMA200", ["SP500.r"], bollinger_sma200, SINGLE, grid(period=[20, 16, 24], width=[2.0, 1.6, 2.4])),
    21: ("Przełom miesiąca", ["SP500.r"], turn_of_month, SINGLE, grid(before_end=[4, 3, 5], after_start=[3, 2, 4])),
    24: ("Risk parity bez obligacji", ["SP500.r", "XAUUSD+", "USOUSD", "EURUSD+"], risk_parity, MULTI,
         grid(window=[60, 48, 72])),
    31: ("Golden cross 50/200", ["SP500.r", "BTCUSD"], golden_cross, SINGLE, grid(fast=[50, 40, 60], slow=[200, 160, 240])),
    32: ("Pary XAU/XAG (z-score)", ["XAUUSD+", "XAGUSD"], pairs_zscore, MULTI, grid(window=[60, 48, 72], entry=[2.0, 1.6, 2.4])),
    35: ("Przecięcie EMA 9/21", ["SP500.r", "BTCUSD", "EURUSD+"], ema_cross, SINGLE, grid(fast=[9, 7, 11], slow=[21, 17, 25])),
    36: ("Supertrend + DEMA200", ["SP500.r", "BTCUSD"], supertrend_dema, SINGLE, grid(atr_n=[10, 8, 12], mult=[3.0, 2.4, 3.6])),
    38: ("Turtle / Donchian 20/10", ["SP500.r", "XAUUSD+", "XAGUSD", "USOUSD", "EURUSD+", "GBPUSD+", "AUDUSD+", "BTCUSD"],
         turtle, MULTI, grid(entry=[20, 16, 24], exit_=[10, 8, 12])),
}
CLOSE_INFO = {2, 8, 17, 21}  # strategie, które w źródłach wchodzą na zamknięciu: pokazujemy to informacyjnie
