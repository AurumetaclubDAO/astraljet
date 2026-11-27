"""Strategie etapu 1 pakietu 40 (reguły: REGULY_ETAP1.md). Każda funkcja: rynki -> lista „rękawów”.

Rękaw = (rynki na wspólnym kalendarzu, wagi (noc, sesja) dla każdego rynku). Strategia z kilkoma rękawami
dzieli kapitał po równo (dzienny rebalans rękawów). Wszystko liczone z danych do zamknięcia t
(sygnał) i przesuwane przez `schedule`, więc pozycja w dniu t nie zna przyszłości.
"""
from __future__ import annotations

import math
from datetime import date

import backtest_d1 as bt

nan = math.nan


def _ok(*values):
    return not any(isinstance(v, float) and math.isnan(v) for v in values)


# ---------- jednorynkowe ----------

def rsi2_connors(m):
    s2, s5, r = bt.sma(m.c, 200), bt.sma(m.c, 5), bt.rsi(m.c, 2)
    sig, pos = [0.0] * len(m.c), 0.0
    for t in range(len(m.c)):
        if _ok(s2[t], s5[t], r[t]):
            if pos == 0 and m.c[t] > s2[t] and r[t] < 10:
                pos = 1.0
            elif pos and m.c[t] > s5[t]:
                pos = 0.0
        sig[t] = pos
    return bt.schedule(sig, "close")


def ibs_band(m):
    rng = bt.sma([h - l for h, l in zip(m.h, m.l)], 25)
    sig, pos = [0.0] * len(m.c), 0.0
    for t in range(len(m.c)):
        if t >= 10 and _ok(rng[t]):
            band = max(m.h[t - 9:t + 1]) - 2.5 * rng[t]
            ibs = (m.c[t] - m.l[t]) / (m.h[t] - m.l[t]) if m.h[t] > m.l[t] else 0.5
            if pos == 0 and m.c[t] < band and ibs < 0.3:
                pos = 1.0
            elif pos and m.c[t] > m.h[t - 1]:
                pos = 0.0
        sig[t] = pos
    return bt.schedule(sig, "close")


def overnight(m):
    return bt.schedule([1.0] * len(m.c), "overnight")


def sma200_timing(m, n=200):
    s = bt.sma(m.c, n)
    return bt.schedule([1.0 if _ok(s[t]) and m.c[t] > s[t] else 0.0 for t in range(len(m.c))], "open")


def bollinger_sma200(m):
    mid, sd, s200 = bt.sma(m.c, 20), bt.rolling_std(m.c, 20), bt.sma(m.c, 200)
    sig, pos = [0.0] * len(m.c), 0.0
    for t in range(len(m.c)):
        if _ok(mid[t], sd[t], s200[t]):
            if pos == 0 and m.c[t] < mid[t] - 2 * sd[t] and m.c[t] > s200[t]:
                pos = 1.0
            elif pos and m.c[t] > mid[t]:
                pos = 0.0
        sig[t] = pos
    return bt.schedule(sig, "close")


def _busdays_left_in_month(d: date) -> int:
    """Sesje (pon–pt) po dniu d do końca miesiąca; z kalendarza, nie z danych (bez zaglądania w przyszłość)."""
    left, x = 0, d
    while True:
        x = date.fromordinal(x.toordinal() + 1)
        if x.month != d.month:
            return left
        left += x.weekday() < 5


def turn_of_month(m):
    sig, seen_in_month, month = [0.0] * len(m.c), 0, None
    for t, ds in enumerate(m.dates):
        d = date.fromisoformat(ds)
        if d.month != month:
            month, seen_in_month = d.month, 0
        seen_in_month += 1
        left = _busdays_left_in_month(d)
        # długa od zamknięcia 4. sesji przed końcem (zostały 3 sesje) do zamknięcia 3. sesji nowego miesiąca
        sig[t] = 1.0 if left <= 3 or seen_in_month <= 2 else 0.0
    return bt.schedule(sig, "close")


def golden_cross(m):
    a, b = bt.sma(m.c, 50), bt.sma(m.c, 200)
    return bt.schedule([1.0 if _ok(a[t], b[t]) and a[t] > b[t] else 0.0 for t in range(len(m.c))], "open")


def ema_cross(m, both_sides=False):
    a, b = bt.ema(m.c, 9), bt.ema(m.c, 21)
    out = []
    for t in range(len(m.c)):
        out.append(1.0 if a[t] > b[t] else (-1.0 if both_sides else 0.0))
    out[:21] = [0.0] * min(21, len(out))
    return bt.schedule(out, "open")


def supertrend_dema(m):
    up = bt.supertrend_up(m.h, m.l, m.c, 10, 3.0)
    e1 = bt.ema(m.c, 200)
    e2 = bt.ema(e1, 200)
    dema = [2 * x - y for x, y in zip(e1, e2)]
    sig = [1.0 if t >= 400 and up[t] and m.c[t] > dema[t] else 0.0 for t in range(len(m.c))]
    return bt.schedule(sig, "open")


# ---------- wielorynkowe (wspólny kalendarz) ----------

def risk_parity(ms):
    vols = [bt.vol(m.c, 60) for m in ms]
    n = len(ms[0].c)
    sigs = [[0.0] * n for _ in ms]
    current = [0.0] * len(ms)
    for t in range(n):
        month_end = t + 1 < n and ms[0].dates[t + 1][:7] != ms[0].dates[t][:7]
        if month_end and all(_ok(v[t]) and v[t] > 0 for v in vols):
            inv = [1 / v[t] for v in vols]
            current = [x / sum(inv) for x in inv]
        for k in range(len(ms)):
            sigs[k][t] = current[k]
    return [bt.schedule(s, "open") for s in sigs]


def pairs_zscore(ms, n=60, entry=2.0, exit_=0.5):
    x, y = (list(map(math.log, m.c)) for m in ms)  # x = XAU, y = XAG
    T = len(x)
    wx, wy, state = [0.0] * T, [0.0] * T, 0
    for t in range(T):
        if t >= n:
            xs, ys = x[t - n + 1:t + 1], y[t - n + 1:t + 1]
            mx, my = sum(xs) / n, sum(ys) / n
            vx = sum((a - mx) ** 2 for a in xs)
            beta = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / vx if vx > 0 else 0.0
            spread = [b - beta * a for a, b in zip(xs, ys)]
            mean, sd = sum(spread) / n, math.sqrt(sum((s - sum(spread) / n) ** 2 for s in spread) / n)
            z = (spread[-1] - mean) / sd if sd > 0 else 0.0
            if state == 0 and z > entry:
                state = -1     # srebro drogie: krótkie srebro, długie złoto
            elif state == 0 and z < -entry:
                state = 1
            elif state and abs(z) < exit_:
                state = 0
        wy[t], wx[t] = 0.5 * state, -0.5 * state
    return [bt.schedule(wx, "open"), bt.schedule(wy, "open")]


def turtle(ms, entry=20, exit_=10):
    vols = [bt.vol(m.c, 60) for m in ms]
    n = len(ms[0].c)
    states = [[0.0] * n for _ in ms]
    for k, m in enumerate(ms):
        st = 0
        for t in range(n):
            if t >= entry:
                hi, lo = max(m.h[t - entry:t]), min(m.l[t - entry:t])
                hx, lx = max(m.h[t - exit_:t]), min(m.l[t - exit_:t])
                if st == 0 and m.c[t] > hi:
                    st = 1
                elif st == 0 and m.c[t] < lo:
                    st = -1
                elif st == 1 and m.c[t] < lx:
                    st = 0
                elif st == -1 and m.c[t] > hx:
                    st = 0
            states[k][t] = st
    sigs = [[0.0] * n for _ in ms]
    for t in range(n):
        if all(not math.isnan(v[t]) and v[t] > 0 for v in vols):
            inv = [1 / v[t] for v in vols]
            for k in range(len(ms)):
                sigs[k][t] = states[k][t] * inv[k] / sum(inv)
    return [bt.schedule(s, "open") for s in sigs]


# ---------- spis strategii ----------

SINGLE = "single"
STRATEGIES = [
    # (nr, nazwa, rynki, funkcja, rodzaj: single = rękaw na rynek po równo; multi = jeden rękaw na wspólnym kalendarzu)
    (2, "RSI(2) Connorsa", ["SP500.r"], rsi2_connors, SINGLE),
    (8, "IBS + dolne pasmo", ["SP500.r"], ibs_band, SINGLE),
    (14, "Overnight drift", ["SP500.r"], overnight, SINGLE),
    (15, "Timing SMA200", ["SP500.r"], sma200_timing, SINGLE),
    (17, "Bollinger + SMA200", ["SP500.r"], bollinger_sma200, SINGLE),
    (21, "Przełom miesiąca", ["SP500.r"], turn_of_month, SINGLE),
    (24, "Risk parity (bez obligacji)", ["SP500.r", "XAUUSD+", "USOUSD", "EURUSD+"], risk_parity, "multi"),
    (31, "Golden cross 50/200", ["SP500.r", "BTCUSD"], golden_cross, SINGLE),
    (32, "Pary XAU/XAG (z-score)", ["XAUUSD+", "XAGUSD"], pairs_zscore, "multi"),
    (35, "Przecięcie EMA 9/21", ["SP500.r", "BTCUSD", "EURUSD+"], None, SINGLE),
    (36, "Supertrend + DEMA200", ["SP500.r", "BTCUSD"], supertrend_dema, SINGLE),
    (38, "Turtle / Donchian 20/10", ["SP500.r", "XAUUSD+", "XAGUSD", "USOUSD", "EURUSD+", "GBPUSD+", "AUDUSD+",
                                     "BTCUSD"], turtle, "multi"),
]


def sleeve_weights(nr, fn, market):
    if nr == 35:
        return ema_cross(market, both_sides=market.name == "EURUSD+")
    return fn(market)
