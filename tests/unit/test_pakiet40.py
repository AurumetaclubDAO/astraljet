"""Pakiet 40, etap 1: backtest D1 na danych sztucznych — rachunek, koszty i brak zaglądania w przyszłość."""
from __future__ import annotations

import random
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research" / "pakiet40"))

import backtest_d1 as bt  # noqa: E402
import strategie_etap1 as st  # noqa: E402

ZERO = bt.s2.Costs()


def bars(name="X", n=700, seed=1, weekdays_only=True, costs=ZERO, start=date(2015, 1, 1)):
    rnd = random.Random(seed)
    dates, d = [], start
    while len(dates) < n:
        if not weekdays_only or d.weekday() < 5:
            dates.append(d.isoformat())
        d += timedelta(days=1)
    o, h, l, c, price = [], [], [], [], 100.0
    for _ in range(n):
        op = price * (1 + rnd.gauss(0, 0.004))
        cl = op * (1 + rnd.gauss(0.0003, 0.01))
        o.append(op)
        c.append(cl)
        h.append(max(op, cl) * (1 + abs(rnd.gauss(0, 0.003))))
        l.append(min(op, cl) * (1 - abs(rnd.gauss(0, 0.003))))
        price = cl
    return bt.Bars(name, dates, o, h, l, c, costs)


def cut(m, k):
    return bt.Bars(m.name, m.dates[:k], m.o[:k], m.h[:k], m.l[:k], m.c[:k], m.costs, m.commission, m.min_lot_value)


class NoLookahead(unittest.TestCase):
    def test_every_strategy_ignores_future_bars(self):
        for nr, name, symbols, fn, kind in st.STRATEGIES:
            with self.subTest(strategy=name):
                ms = [bars(s, seed=i + 3) for i, s in enumerate(symbols)]
                for k in (450, 520, 640):
                    if kind == "multi":
                        full = fn(bt.align(ms))
                        part = fn(bt.align([cut(m, k) for m in ms]))
                        pairs = list(zip(full, part))
                    else:
                        pairs = [(st.sleeve_weights(nr, fn, m), st.sleeve_weights(nr, fn, cut(m, k))) for m in ms]
                    for (on_f, day_f), (on_p, day_p) in pairs:
                        self.assertEqual(on_f[:k], on_p, f"noc, k={k}")
                        self.assertEqual(day_f[:k], day_p, f"sesja, k={k}")

    def test_some_strategies_actually_trade(self):
        m = bars(seed=7, n=900)
        traded = [name for nr, name, symbols, fn, kind in st.STRATEGIES if kind != "multi"
                  and any(st.sleeve_weights(nr, fn, m)[1])]
        self.assertGreaterEqual(len(traded), 6, traded)


class Accounting(unittest.TestCase):
    def test_buy_and_hold_without_costs_equals_price_change(self):
        m = bars(n=300)
        run = bt.simulate([m], [bt.schedule([1.0] * 300, "close")])
        side = bt.s2.side_rate(ZERO, "base")  # minimalny koszt strony: 1 pb, raz przy wejściu
        equity = 1.0
        for t, r in enumerate(run.returns):
            equity *= 1 + r + (side if t == 1 else 0.0)
        self.assertAlmostEqual(equity, m.c[-1] / m.c[0], places=9)
        self.assertAlmostEqual(run.costs["spread_prowizja"], side, places=12)

    def test_overnight_only_earns_close_to_open(self):
        m = bars(n=50)
        run = bt.simulate([m], [bt.schedule([1.0] * 50, "overnight")])
        side = bt.s2.side_rate(ZERO, "base")
        for t in range(2, 50):  # wejście na zamknięciu i wyjście na otwarciu: dwie strony dziennie
            self.assertAlmostEqual(run.returns[t], m.o[t] / m.c[t - 1] - 1 - 2 * side, places=12)

    def test_costs_charged_on_changes_and_financing_per_calendar_day(self):
        costs = bt.s2.Costs(spread=0.001, fin_long=0.0365)
        m = bars(n=10, costs=costs)
        flat = bt.Bars(m.name, m.dates, [100.0] * 10, [100.0] * 10, [100.0] * 10, [100.0] * 10, costs)
        sig = [0, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        run = bt.simulate([flat], [bt.schedule([float(x) for x in sig], "close")])
        side = bt.s2.side_rate(costs, "base")
        self.assertAlmostEqual(run.costs["spread_prowizja"], 2 * side, places=12)
        nights = sum((date.fromisoformat(m.dates[t]) - date.fromisoformat(m.dates[t - 1])).days for t in (2, 3, 4))
        self.assertAlmostEqual(run.costs["finansowanie"], 0.0365 * nights / 365, places=12)
        self.assertEqual(2, run.changes)

    def test_delay_shifts_by_one_bar(self):
        on, day = bt.schedule([0, 1, 1, 0, 0], "open")
        d_on, d_day = bt.delayed((on, day))
        self.assertEqual(d_day[1:], day[:-1])

    def test_stats_and_verdict(self):
        dates = [(date(2025, 1, 1) + timedelta(days=i)).isoformat() for i in range(400)]
        good = bt.stats(dates, [0.002 if i % 2 else 0.0 for i in range(400)])
        self.assertGreater(good["sharpe"], 0)
        self.assertEqual(0.0, good["max_dd"])
        bad = bt.stats(dates, [-0.002 if i % 2 else 0.0 for i in range(400)])
        verdict, failed = bt.verdict(bad, bad, good)
        self.assertEqual("FAIL", verdict)
        self.assertIn("koszt stresowy > 0", failed)
        self.assertEqual("BRAK DANYCH", bt.verdict(None, bad, good)[0])


class Indicators(unittest.TestCase):
    def test_sma_ema_rsi_basics(self):
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertEqual(bt.sma(x, 2)[1:], [1.5, 2.5, 3.5, 4.5])
        self.assertAlmostEqual(bt.ema([2.0] * 30, 9)[-1], 2.0)
        self.assertEqual(bt.rsi([1.0, 2.0, 3.0, 4.0], 2)[-1], 100.0)

    def test_turn_of_month_uses_calendar_not_data(self):
        self.assertEqual(st._busdays_left_in_month(date(2026, 11, 26)), 2)  # pt 27, pn 30
        self.assertEqual(st._busdays_left_in_month(date(2026, 11, 30)), 0)


if __name__ == "__main__":
    unittest.main()
