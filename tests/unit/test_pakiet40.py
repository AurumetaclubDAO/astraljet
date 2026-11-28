"""Pakiet 40, etap 1 (reguły v2): backtest D1 — rachunek, zgodność z run_seria2, brak zaglądania w przyszłość."""
from __future__ import annotations

import random
import sys
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research" / "pakiet40"))

import backtest_d1 as bt  # noqa: E402
import strategie_etap1 as st  # noqa: E402
from astraljet.workspace.instruments import InstrumentSpec  # noqa: E402

s2 = bt.s2
ZERO = s2.Costs()


def weekdays(n, start=date(2015, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def bars(name="X", n=700, seed=1, costs=ZERO, drift=0.0003):
    rnd = random.Random(seed)
    o, h, l, c, price = [], [], [], [], 100.0
    for _ in range(n):
        op = price * (1 + rnd.gauss(0, 0.004))
        cl = op * (1 + rnd.gauss(drift, 0.01))
        o.append(op)
        c.append(cl)
        h.append(max(op, cl) * (1 + abs(rnd.gauss(0, 0.003))))
        l.append(min(op, cl) * (1 - abs(rnd.gauss(0, 0.003))))
        price = cl
    return bt.Bars(name, weekdays(n), o, h, l, c, costs)


def cut(m, k):
    return bt.Bars(m.name, m.dates[:k], m.o[:k], m.h[:k], m.l[:k], m.c[:k], m.costs, m.commission, m.min_lot_value)


class NoLookahead(unittest.TestCase):
    def test_every_strategy_and_neighbour_ignores_future_bars(self):
        for nr, (name, symbols, fn, kind, neighbours) in st.STRATEGIES.items():
            for params in [{}] + neighbours[:2]:
                for how in ("open", "close"):
                    with self.subTest(strategy=name, params=params, how=how):
                        ms = [bars(s, seed=i + 3) for i, s in enumerate(symbols)]
                        for k in (450, 640):
                            if kind == st.MULTI:
                                pairs = list(zip(fn(bt.align(ms), how=how, **params),
                                                 fn(bt.align([cut(m, k) for m in ms]), how=how, **params)))
                            else:
                                pairs = [(fn(m, how=how, **params), fn(cut(m, k), how=how, **params)) for m in ms]
                            for (on_f, day_f), (on_p, day_p) in pairs:
                                self.assertEqual(on_f[:k], on_p)
                                self.assertEqual(day_f[:k], day_p)

    def test_open_execution_trades_the_day_after_the_signal(self):
        sig = [0.0, 1.0, 1.0, 0.0, 0.0]
        on, day = bt.schedule(sig, "open")
        self.assertEqual(day, [0.0, 0.0, 1.0, 1.0, 0.0])   # sygnał z zamknięcia 1 -> sesja 2
        self.assertEqual(on, [0.0, 0.0, 0.0, 1.0, 1.0])
        self.assertEqual(bt.delayed((on, day))[1], [0.0, 0.0, 0.0, 1.0, 1.0])  # opóźnienie: sesja t+2


class Accounting(unittest.TestCase):
    def test_buy_and_hold_equals_price_change_minus_one_entry(self):
        m = bars(n=300)
        run = bt.simulate([m], [bt.schedule([1.0] * 300, "close")])
        side = s2.side_rate(ZERO, "base")
        equity = 1.0
        for r in run.returns:
            equity *= 1 + r
        self.assertAlmostEqual(equity, m.c[-1] / m.c[0] - side, places=9)  # koszt z gotówki
        self.assertEqual(1, run.changes)

    def test_weights_drift_between_decisions_without_free_rebalancing(self):
        a, b = bars("A", n=60, seed=1, drift=0.01), bars("B", n=60, seed=2, drift=-0.01)
        w = [bt.schedule([0.5] * 60, "close"), bt.schedule([0.5] * 60, "close")]
        run = bt.simulate([a, b], w)
        self.assertEqual(2, run.changes)  # tylko wejście, potem pozycje dryfują
        equity = 1.0
        for r in run.returns:
            equity *= 1 + r
        side = s2.side_rate(ZERO, "base")
        expected = 0.5 * a.c[-1] / a.c[0] + 0.5 * b.c[-1] / b.c[0] - side  # dwie połówki, koszt z gotówki
        self.assertAlmostEqual(equity, expected, places=9)

    def test_costs_on_decision_changes_and_financing_on_close_value(self):
        costs = s2.Costs(spread=0.001, fin_long=0.0365)
        m = bars(n=10, costs=costs)
        flat = bt.Bars(m.name, m.dates, [100.0] * 10, [100.0] * 10, [100.0] * 10, [100.0] * 10, costs)
        run = bt.simulate([flat], [bt.schedule([0, 1, 1, 1, 0, 0, 0, 0, 0, 0], "close")])
        side = s2.side_rate(costs, "base")
        self.assertAlmostEqual(run.costs["spread_prowizja"], side + side * (1 - side) * 0.999, places=4)
        self.assertEqual(2, run.changes)
        self.assertGreater(run.costs["finansowanie"], 0)

    def test_verdict_needs_six_of_six_and_dsr_sane(self):
        dates = [(date(2025, 1, 1) + timedelta(days=i)).isoformat() for i in range(400)]
        good = bt.stats(dates, [0.002 if i % 2 else 0.0 for i in range(400)])
        bad = bt.stats(dates, [-0.002 if i % 2 else 0.0 for i in range(400)])
        self.assertEqual("PASS", bt.verdict(good, good, bad, [good, good])[0])
        verdict, failed = bt.verdict(good, good, bad, [good, bad])
        self.assertEqual(("FAIL", ["sąsiedzi dodatni"]), (verdict, failed))
        self.assertEqual("BRAK DANYCH", bt.verdict(good, good, bad, [])[0])
        rnd = random.Random(5)
        noise = [rnd.gauss(0, 0.01) for _ in range(500)]
        dsr = bt.deflated_sharpe(noise, [0.01, -0.02, 0.03, 0.0], 71)
        self.assertLess(dsr, 0.95)  # szum przy 71 próbach nie przechodzi


class SameAsRunSeria2(unittest.TestCase):
    """Pozycja długa BENCH (wagi 1/zmienność, decyzja miesięczna, wykonanie na otwarciu) w obu silnikach."""

    def test_bench_equity_and_costs_match_simulate_account_at_large_capital(self):
        n, names = 900, ["M1", "M2", "M3", "M4", "M5", "M6"]
        costs = s2.Costs(spread=0.0004, fin_long=0.05, fin_short=0.03)
        mine = [bars(x, n=n, seed=10 + i, costs=costs) for i, x in enumerate(names)]
        spec = lambda x: InstrumentSpec(symbol=x, digits=2, contract_size=Decimal("1"), profit_currency="USD",  # noqa: E731
                                        volume_min=Decimal("0.01"), volume_max=Decimal("1000000000"),
                                        volume_step=Decimal("0.01"))
        markets = {m.name: s2.Market(m.name, m.dates, m.o, m.c, spec(m.name), costs) for m in mine}
        ref = s2.simulate_account(markets, hypothesis="BENCH", capital=1e7, gross=1.0)
        # te same decyzje w silniku pakietu 40
        sig = {x: [0.0] * n for x in names}
        current = {x: 0.0 for x in names}
        for t in range(n):
            if t + 1 < n and mine[0].dates[t + 1][:7] != mine[0].dates[t][:7]:
                hist = {m.name: m.c[t + 1 - s2.continuous_bars(m.dates, t):t + 1] for m in mine
                        if s2.continuous_bars(m.dates, t) >= s2.MIN_HISTORY}
                if len(hist) >= s2.MIN_MARKETS:
                    current = s2.decide_targets(hist, hypothesis="BENCH", gross=1.0, lookback=252, vol_window=60)
            for x in names:
                sig[x][t] = current.get(x, 0.0)
        run = bt.simulate(mine, [bt.schedule(sig[x], "open") for x in names])
        equity = 1.0
        for t, (day, ref_equity) in enumerate(ref.rows):
            equity *= 1 + run.returns[t]
            self.assertEqual(day, mine[0].dates[t])
            self.assertAlmostEqual(equity, ref_equity / 1e7, delta=2e-6, msg=day)
        self.assertAlmostEqual(run.costs["spread_prowizja"] * 1e7, ref.costs["spread"], delta=ref.costs["spread"] * 1e-3)
        self.assertAlmostEqual(run.costs["finansowanie"] * 1e7, ref.costs["financing"], delta=ref.costs["financing"] * 1e-3)


@unittest.skipUnless(bt.DATA.exists(), "brak zamrożonej kopii danych (poza Git)")
class SameAsRunSeria2OnFiles(unittest.TestCase):
    """To samo na prawdziwych plikach: 6 rynków w USD na wspólnym kalendarzu; różnica tylko z zaokrąglenia do lota."""

    def test_bench_on_real_files(self):
        names = ["EURUSD+", "GBPUSD+", "AUDUSD+", "XAUUSD+", "XAGUSD", "SP500.r"]
        loaded = bt.align([bt.load(x) for x in names])
        for m in loaded:
            m.commission = 0.0  # run_seria2 nie liczy prowizji od lota
        markets = {}
        for m in loaded:
            src = s2.market_from_files(bt.DATA, m.name)
            markets[m.name] = s2.Market(m.name, m.dates, m.o, m.c, src.spec, m.costs)
        ref = s2.simulate_account(markets, hypothesis="BENCH", capital=1e7, gross=1.0)
        n = len(loaded[0].dates)
        sig, current = {x: [0.0] * n for x in names}, {}
        for t in range(n):
            if t + 1 < n and loaded[0].dates[t + 1][:7] != loaded[0].dates[t][:7]:
                hist = {m.name: m.c[t + 1 - s2.continuous_bars(m.dates, t):t + 1] for m in loaded
                        if s2.continuous_bars(m.dates, t) >= s2.MIN_HISTORY}
                if len(hist) >= s2.MIN_MARKETS:
                    current = s2.decide_targets(hist, hypothesis="BENCH", gross=1.0, lookback=252, vol_window=60)
            for x in names:
                sig[x][t] = current.get(x, 0.0)
        run = bt.simulate(loaded, [bt.schedule(sig[x], "open") for x in names])
        equity = 1.0
        for t, (_, ref_equity) in enumerate(ref.rows):
            equity *= 1 + run.returns[t]
        self.assertAlmostEqual(equity, ref.rows[-1][1] / 1e7, delta=2e-3 * equity)
        self.assertAlmostEqual(run.costs["finansowanie"] * 1e7, ref.costs["financing"], delta=ref.costs["financing"] * 0.01)


class Indicators(unittest.TestCase):
    def test_sma_ema_rsi_basics(self):
        self.assertEqual(bt.sma([1.0, 2.0, 3.0, 4.0, 5.0], 2)[1:], [1.5, 2.5, 3.5, 4.5])
        self.assertAlmostEqual(bt.ema([2.0] * 30, 9)[-1], 2.0)
        self.assertEqual(bt.rsi([1.0, 2.0, 3.0, 4.0], 2)[-1], 100.0)

    def test_turn_of_month_uses_calendar_not_data(self):
        self.assertEqual(st._busdays_left_in_month(date(2026, 11, 26)), 2)
        self.assertEqual(st._busdays_left_in_month(date(2026, 11, 30)), 0)

    def test_neighbour_grids_exclude_main_point(self):
        self.assertEqual(8, len(st.STRATEGIES[2][4]))
        self.assertEqual(2, len(st.STRATEGIES[15][4]))
        self.assertNotIn({"rsi_max": 10, "trend": 200}, st.STRATEGIES[2][4])


if __name__ == "__main__":
    unittest.main()
