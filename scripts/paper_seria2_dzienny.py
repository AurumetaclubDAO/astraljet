# -*- coding: utf-8 -*-
"""Dzienny przebieg paper serii 2: odczyt D1 koszyka, potem krok paper. Bez udziału AI.

Uruchamia go zadanie Harmonogramu Windows AstraJet-Paper-Seria2 (pon–pt 23:45, decyzja Karola z 21.11.2026:
„Zadanie w Harmonogramie”). Kroki:
  1. collect_d1_universe.py --symbole <koszyk> --wyjscie research/daily-data/data/paper_seria2
     --algo-trading-dozwolone (MT5_TERMINAL = terminal danych; tylko odczyt danych rynkowych, zgoda Karola
     „możesz korzystać z live do analizy” i „Tak, mogą czytać”), w research/scalp-smc/.venv;
  2. tylko gdy krok 1 zwrócił 0: paper_seria2.py --prog-hamulca 0.20 --dane <ten sam katalog>, w .venv.
Terminala nigdy nie uruchamia (krok 1 odmawia, gdy proces nie działa). Żadnych zleceń, żadnego symbol_select.
Jedna instancja naraz (plik blokady tworzony atomowo). Dziennik: .runtime/paper-seria2/logs/<dzień>.log.

Druga, niezależna grupa kroków: paper RSI(2) na SP500.r (pakiet 40, nr 2; decyzja Karola z 27.11.2026
„Najpierw papier”, reguły research/pakiet40/PAPIER_RSI2.md). Działa dopiero, gdy paper został wystartowany ręcznie
(istnieje jego plik stanu z progiem hamulca); próg jest brany z tego pliku. Błąd jednej grupy nie blokuje drugiej.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".runtime" / "paper-seria2"
LOG_DIR = OUT / "logs"
LOCK = OUT / "DZIENNY_TRWA.lock"
DATA = ROOT / "research" / "daily-data" / "data" / "paper_seria2"
TERMINAL = r"E:\MT5-DEMO\Vantage\terminal64.exe"
BASKET = "IWM,XLF,XLK,EFA,EEM,FXI,GDX,USO,DBC,BNO,ETHUSD"
THRESHOLD = "0.20"  # próg hamulca: decyzja Karola z 21.11.2026 (zapisany też w stanie paper)
STEP_TIMEOUT_S = 12 * 60
MT5_PYTHON = ROOT / "research" / "scalp-smc" / ".venv" / "Scripts" / "python.exe"
MAIN_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def steps() -> list[tuple[str, list[str], dict]]:
    # -I pomija zmienne PYTHON*, więc kodowanie wyjścia ustawia jawnie -X utf8 (czytelny dziennik).
    read = [str(MT5_PYTHON), "-I", "-X", "utf8", "-B",
            str(ROOT / "research" / "daily-data" / "scripts" / "collect_d1_universe.py"),
            "--symbole", BASKET, "--wyjscie", str(DATA), "--algo-trading-dozwolone"]
    paper = [str(MAIN_PYTHON), "-X", "utf8", "-B", str(ROOT / "scripts" / "paper_seria2.py"), "--prog-hamulca", THRESHOLD,
             "--dane", str(DATA)]
    return [("odczyt D1", read, {"MT5_TERMINAL": TERMINAL}), ("paper", paper, {})]


RSI2_STATE = ROOT / ".runtime" / "paper-pakiet40" / "paper-pakiet40-rsi2" / "state.json"
RSI2_DATA = ROOT / "research" / "daily-data" / "data" / "paper_pakiet40"
RSI2_SYMBOL = "SP500.r"


def rsi2_steps(state_path: Path = RSI2_STATE) -> list[tuple[str, list[str], dict]]:
    """Kroki paper RSI(2) albo pusta lista, gdy paper nie wystartował (brak stanu albo progu hamulca)."""
    try:
        threshold = json.loads(state_path.read_text(encoding="utf-8")).get("brake_threshold")
    except (OSError, ValueError):
        return []
    if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
        return []
    read = [str(MT5_PYTHON), "-I", "-X", "utf8", "-B",
            str(ROOT / "research" / "daily-data" / "scripts" / "collect_d1_universe.py"),
            "--symbole", RSI2_SYMBOL, "--wyjscie", str(RSI2_DATA), "--algo-trading-dozwolone"]
    paper = [str(MAIN_PYTHON), "-X", "utf8", "-B", str(ROOT / "scripts" / "paper_pakiet40.py"),
             "--prog-hamulca", repr(float(threshold)), "--dane", str(RSI2_DATA)]
    return [("odczyt D1 RSI(2)", read, {"MT5_TERMINAL": TERMINAL}), ("paper RSI(2)", paper, {})]


class Log:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, text: str) -> None:
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}\n")


def tail(text: str, lines: int = 15) -> str:
    return "\n".join("    " + line for line in text.strip().splitlines()[-lines:])


def acquire(lock: Path) -> bool:
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    try:
        os.write(fd, f"pid {os.getpid()}, start {datetime.now():%Y-%m-%d %H:%M:%S}\n".encode("ascii"))
    finally:
        os.close(fd)
    return True


def run_group(group: list[tuple[str, list[str], dict]], runner, log: Log) -> int:
    """Kroki jednej grupy po kolei; pierwszy błąd kończy grupę. Zwraca kod pierwszego błędu albo 0."""
    for name, command, extra_env in group:
        env = {**os.environ, **extra_env, "PYTHONIOENCODING": "utf-8"}
        log.write(f"krok {name}: start")
        try:
            done = runner(command, cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=STEP_TIMEOUT_S,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            code, output = done.returncode, (done.stdout or "") + (done.stderr or "")
        except subprocess.TimeoutExpired:
            code, output = 124, f"przekroczony limit {STEP_TIMEOUT_S} s"
        except OSError as exc:
            code, output = 127, f"nie udało się uruchomić: {exc}"
        log.write(f"krok {name}: kod {code}\n{tail(output)}")
        if code != 0:
            log.write(f"KONIEC z błędem w kroku {name}; kolejne kroki pominięte.")
            return code
    return 0


def run(runner=subprocess.run, log_dir: Path = LOG_DIR, lock: Path = LOCK, rsi2_state: Path = RSI2_STATE) -> int:
    log = Log(log_dir / f"{datetime.now():%Y-%m-%d}.log")
    if not acquire(lock):
        log.write(f"ODMOWA: trwa inny przebieg ({lock.name}); jeśli żaden nie działa, plik usuwa ręcznie Karol.")
        return 5
    try:
        log.write("START przebiegu dziennego paper serii 2")
        code = run_group(steps(), runner, log)
        extra = rsi2_steps(rsi2_state)
        if extra:
            log.write("START paper RSI(2) (pakiet 40, nr 2)")
            extra_code = run_group(extra, runner, log)  # niezależnie od wyniku serii 2
            code = code or extra_code
        if code == 0:
            log.write("KONIEC: wszystkie kroki zakończone kodem 0")
        return code
    except Exception as exc:  # noqa: BLE001 - dziennik musi dostać powód
        log.write(f"KONIEC: wyjątek {type(exc).__name__}: {exc}")
        return 1
    finally:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    sys.exit(run())
