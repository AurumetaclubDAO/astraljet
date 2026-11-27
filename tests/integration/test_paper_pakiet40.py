"""Paper RSI(2) (pakiet 40, nr 2) na danych sztucznych: zgodność z modelem, lot, przebiegi dzienne, hamulec."""
from __future__ import annotations

import importlib.util
import random
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from astraljet.domain.errors import ValidationError
from astraljet.infrastructure.database import Database
from astraljet.workspace.instruments import InstrumentSpec

ROOT = Path(__file__).resolve().parents[2]
spec_ = importlib.util.spec_from_file_location("paper_pakiet40", ROOT / "scripts" / "paper_pakiet40.py")
paper = importlib.util.module_from_spec(spec_)
sys.modules["paper_pakiet40"] = paper
spec_.loader.exec_module(paper)
bt, s2 = paper.bt, paper.s2

COSTS = s2.Costs(spread=0.0002, fin_long=0.06)
SPEC = InstrumentSpec(symbol="SP500.r", digits=2, contract_size=Decimal("1"), profit_currency="USD",
                      volume_min=Decimal("0.01"), volume_max=Decimal("1000000"), volume_step=Decimal("0.01"))
NO_BRAKE = 0.99
LAST = "9999-12-31"


def weekdays(n, start=date(2019, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def synthetic(n=900, seed=7, drift=0.0006):
    rnd = random.Random(seed)
    o, h, l, c, price = [], [], [], [], 3000.0
    for _ in range(n):
        op = price * (1 + rnd.gauss(0, 0.003))
        cl = op * (1 + rnd.gauss(drift, 0.011))
        o.append(op)
        c.append(cl)
        h.append(max(op, cl) * 1.002)
        l.append(min(op, cl) * 0.998)
        price = cl
    return bt.Bars("SP500.r", weekdays(n), o, h, l, c, COSTS)


def cut(bars, k):
    return bt.Bars(bars.name, bars.dates[:k], bars.o[:k], bars.h[:k], bars.l[:k], bars.c[:k], bars.costs)


class Case(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.now = lambda: datetime.now(timezone.utc)
        self.rules = self.dir / "PAPIER_RSI2.md"
        self.rules.write_text("Status: PRZYJĘTE (test)\n", encoding="utf-8")

    def gate(self, tag="g"):
        db = Database.from_state_dir(self.dir / f"state-{tag}")
        db.initialize()
        return paper.PaperGate(db, self.now)

    def step(self, bars, today=LAST, start=None, capital=2500.0, threshold=0.2, decision="Karol, test"):
        return paper.run(threshold=threshold, start=start, today=today, threshold_decision=decision,
                         out_dir=self.dir / "out", rules=self.rules, capital=capital, bars=bars, spec=SPEC,
                         now_fn=self.now)


class SameAsModel(Case):
    def test_paper_at_large_capital_equals_research_model(self) -> None:
        bars = synthetic()
        start = bars.dates[300]
        state = paper.PaperState.new(1e7, start)
        paper.advance(state, bars, SPEC, self.gate(), NO_BRAKE, LAST)
        model = paper.model_rows(bars, start, state.last_day)
        self.assertEqual([d for d, _ in model], [d for d, _ in state.rows])
        for (day, e_paper), (_, e_model) in zip(state.rows, model):
            self.assertAlmostEqual(e_paper / 1e7, e_model, delta=1e-4, msg=day)
        self.assertGreater(len(state.trades), 6)
        self.assertEqual([], state.refusals)

    def test_orders_execute_at_next_open_after_signal(self) -> None:
        bars = synthetic()
        state = paper.PaperState.new(2500.0, bars.dates[300])
        paper.advance(state, bars, SPEC, self.gate(), NO_BRAKE, LAST)
        signal_days = [d["day"] for d in state.decisions if d["kind"] in ("wejście", "wyjście")]
        trade_days = [t["day"] for t in state.trades]
        for decided, traded in zip(signal_days, trade_days):
            self.assertEqual(bars.dates[bars.dates.index(decided) + 1], traded)
            self.assertEqual(bars.o[bars.dates.index(traded)], next(t["price"] for t in state.trades
                                                                     if t["day"] == traded))

    def test_lots_at_2500_are_whole_steps_within_equity(self) -> None:
        bars = synthetic()
        state = paper.PaperState.new(2500.0, bars.dates[300])
        paper.advance(state, bars, SPEC, self.gate(), NO_BRAKE, LAST)
        for t in state.trades:
            self.assertAlmostEqual(round(t["volume_after"] / 0.01), t["volume_after"] / 0.01, places=6)
            self.assertLessEqual(t["volume_after"] * t["price"], 2500.0 * 1.5)
        self.assertTrue(all(e > 0 for _, e in state.rows))


class DailyRuns(Case):
    def test_day_by_day_equals_one_pass_and_rerun_is_idempotent(self) -> None:
        bars = synthetic()
        start = bars.dates[300]
        one = paper.PaperState.new(2500.0, start)
        paper.advance(one, bars, SPEC, self.gate("one"), NO_BRAKE, bars.dates[700])
        for k in range(301, 701, 37):
            out = self.step(cut(bars, k + 1), today=bars.dates[k], start=start)
        out = self.step(cut(bars, 701), today=bars.dates[700], start=start)
        again = self.step(cut(bars, 701), today=bars.dates[700], start=start)
        state = again["state"]
        self.assertEqual(one.rows, state.rows)
        self.assertEqual(len(one.trades), len(state.trades))
        self.assertEqual(out["state"].trades, state.trades)
        self.assertFalse(any("ROZBIEŻNOŚĆ" in r["reason"] or "różni się" in r["reason"] for r in state.refusals))

    def test_monthly_report_shows_paper_to_model_ratio(self) -> None:
        bars = synthetic()
        out = self.step(cut(bars, 701), today=bars.dates[700], start=bars.dates[300])
        rows = out["comparison"]
        self.assertTrue(all(set(r) >= {"month", "paper", "model", "diff_pp", "ratio"} for r in rows))
        with_ratio = [r for r in rows if r["ratio"] is not None]
        self.assertTrue(with_ratio)
        for r in with_ratio:
            self.assertAlmostEqual(r["ratio"], r["paper"] / r["model"])
        self.assertTrue(all(r["ratio"] is None for r in rows if abs(r["model"] or 0.0) < 0.001))
        text = (self.dir / "out" / "RAPORT_PAPER_RSI2.md").read_text(encoding="utf-8")
        self.assertIn("| Miesiąc | Paper | Model | Różnica [pp] | Paper/model |", text)

    def test_current_server_day_is_not_booked(self) -> None:
        bars = synthetic()
        out = self.step(bars, today=bars.dates[500], start=bars.dates[300])
        self.assertEqual(bars.dates[499], out["state"].last_day)

    def test_refusals_without_rules_start_or_decision_and_on_stale_data(self) -> None:
        bars = synthetic()
        self.rules.write_text("Status: PROJEKT\n", encoding="utf-8")
        with self.assertRaises(ValidationError):
            self.step(bars, start=bars.dates[300])
        self.rules.write_text("Status: PRZYJĘTE\n", encoding="utf-8")
        with self.assertRaises(ValidationError):
            self.step(bars)
        with self.assertRaises(ValidationError):
            self.step(bars, start=bars.dates[300], decision=None)
        late = (date.fromisoformat(bars.dates[-1]) + timedelta(days=10)).isoformat()
        out = self.step(bars, today=late, start=bars.dates[300])
        self.assertTrue(out["stale"])
        self.assertIsNone(out["state"].last_day)

    def test_threshold_change_needs_decision(self) -> None:
        bars = synthetic()
        self.step(cut(bars, 400), today=bars.dates[399], start=bars.dates[300])
        with self.assertRaises(ValidationError):
            self.step(cut(bars, 450), today=bars.dates[449], threshold=0.3, decision=None)

    def test_real_rules_file_blocks_until_accepted(self) -> None:
        text = paper.RULES.read_text(encoding="utf-8")
        self.assertEqual("Status: PROJEKT" in text, paper.acceptance_block(text) is not None)


class Brake(Case):
    def test_brake_closes_position_and_ignores_signal(self) -> None:
        bars = synthetic(drift=-0.0004, seed=3)
        state = paper.PaperState.new(2500.0, bars.dates[250])
        paper.advance(state, bars, SPEC, self.gate(), 0.01, LAST)
        self.assertTrue(state.brake_state["tripped"])
        tripped = state.brake_state["tripped_at"]
        after = [t for t in state.trades if t["day"] > tripped]
        self.assertTrue(all(t["volume_after"] == 0 for t in after))
        self.assertEqual(0.0, state.volume)


if __name__ == "__main__":
    unittest.main()
