"""Dzienny przebieg paper serii 2 na atrapie uruchamiania procesów (bez terminala i bez danych)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("paper_seria2_dzienny", ROOT / "scripts" / "paper_seria2_dzienny.py")
daily = importlib.util.module_from_spec(spec)
sys.modules["paper_seria2_dzienny"] = daily
spec.loader.exec_module(daily)


class FakeRunner:
    def __init__(self, codes):
        self.codes, self.calls = list(codes), []

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        code = self.codes.pop(0)
        if isinstance(code, BaseException):
            raise code
        return NS(returncode=code, stdout=f"wyjście kroku {len(self.calls)}\nostatnia linia", stderr="")


class DailyRun(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.lock = self.dir / "DZIENNY_TRWA.lock"

    def go(self, runner, state=None) -> int:
        return daily.run(runner, self.dir / "logs", self.lock, rsi2_state=state or self.dir / "brak-stanu.json")

    def log_text(self) -> str:
        return "\n".join(p.read_text(encoding="utf-8") for p in (self.dir / "logs").glob("*.log"))

    def test_both_steps_in_order_with_terminal_and_flags(self) -> None:
        runner = FakeRunner([0, 0])
        self.assertEqual(0, self.go(runner))
        (read, read_kw), (paper, _) = runner.calls
        self.assertTrue(any(a.endswith("collect_d1_universe.py") for a in read))
        self.assertIn("--algo-trading-dozwolone", read)
        self.assertEqual(daily.BASKET, read[read.index("--symbole") + 1])
        self.assertTrue(read[read.index("--wyjscie") + 1].endswith("paper_seria2"))
        self.assertEqual(r"E:\MT5-DEMO\Vantage\terminal64.exe", read_kw["env"]["MT5_TERMINAL"])
        self.assertTrue(any(a.endswith("paper_seria2.py") for a in paper))
        self.assertEqual("0.20", paper[paper.index("--prog-hamulca") + 1])
        self.assertNotIn("--start", paper)
        text = self.log_text()
        for line in ("START", "krok odczyt D1: kod 0", "krok paper: kod 0", "KONIEC: wszystkie kroki", "ostatnia linia"):
            self.assertIn(line, text)
        self.assertFalse(self.lock.exists())

    def test_read_failure_skips_paper(self) -> None:
        for code in (2, 4, 1):
            with self.subTest(code=code):
                runner = FakeRunner([code])
                self.assertEqual(code, self.go(runner))
                self.assertEqual(1, len(runner.calls))
                self.assertIn(f"krok odczyt D1: kod {code}", self.log_text())
                self.assertIn("kolejne kroki pominięte", self.log_text())
                self.assertFalse(self.lock.exists())

    def test_timeout_and_missing_python_are_logged(self) -> None:
        runner = FakeRunner([subprocess.TimeoutExpired("x", 1)])
        self.assertEqual(124, self.go(runner))
        runner = FakeRunner([OSError("brak pliku")])
        self.assertEqual(127, self.go(runner))
        self.assertIn("przekroczony limit", self.log_text())
        self.assertIn("nie udało się uruchomić", self.log_text())

    def test_second_instance_is_refused_and_foreign_lock_kept(self) -> None:
        self.assertTrue(daily.acquire(self.lock))
        runner = FakeRunner([0, 0])
        self.assertEqual(5, self.go(runner))
        self.assertEqual([], runner.calls)
        self.assertTrue(self.lock.exists())
        self.assertIn("ODMOWA: trwa inny przebieg", self.log_text())

    def rsi2_state(self, threshold=0.15) -> Path:
        path = self.dir / "state.json"
        path.write_text('{"brake_threshold": ' + ("null" if threshold is None else repr(threshold)) + "}", encoding="utf-8")
        return path

    def test_rsi2_group_runs_only_after_paper_was_started(self) -> None:
        self.assertEqual([], daily.rsi2_steps(self.dir / "brak.json"))
        self.assertEqual([], daily.rsi2_steps(self.rsi2_state(None)))
        runner = FakeRunner([0, 0, 0, 0])
        self.assertEqual(0, self.go(runner, self.rsi2_state()))
        read, paper = runner.calls[2][0], runner.calls[3][0]
        self.assertEqual("SP500.r", read[read.index("--symbole") + 1])
        self.assertTrue(read[read.index("--wyjscie") + 1].endswith("paper_pakiet40"))
        self.assertEqual(r"E:\MT5-DEMO\Vantage\terminal64.exe", runner.calls[2][1]["env"]["MT5_TERMINAL"])
        self.assertTrue(any(a.endswith("paper_pakiet40.py") for a in paper))
        self.assertEqual("0.15", paper[paper.index("--prog-hamulca") + 1])
        self.assertNotIn("--start", paper)
        self.assertIn("KONIEC: wszystkie kroki", self.log_text())

    def test_groups_are_independent(self) -> None:
        runner = FakeRunner([2, 0, 0])            # seria 2 pada na odczycie, RSI(2) i tak idzie
        self.assertEqual(2, self.go(runner, self.rsi2_state()))
        self.assertEqual(3, len(runner.calls))
        runner = FakeRunner([0, 0, 4])            # RSI(2) pada na odczycie, jego paper pominięty
        self.assertEqual(4, self.go(runner, self.rsi2_state()))
        self.assertEqual(3, len(runner.calls))
        self.assertIn("krok odczyt D1 RSI(2): kod 4", self.log_text())

    def test_wrapper_never_starts_terminal_or_orders(self) -> None:
        source = (ROOT / "scripts" / "paper_seria2_dzienny.py").read_text(encoding="utf-8").split('"""', 2)[2]  # bez opisu
        for forbidden in ("MetaTrader5", "order_send", "symbol_select", "terminal64.exe\"", "Start-Process"):
            self.assertNotIn(forbidden, source.replace(r'TERMINAL = r"E:\MT5-DEMO\Vantage\terminal64.exe"', ""))
