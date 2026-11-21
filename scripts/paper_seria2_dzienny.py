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
"""
from __future__ import annotations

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


def run(runner=subprocess.run, log_dir: Path = LOG_DIR, lock: Path = LOCK) -> int:
    log = Log(log_dir / f"{datetime.now():%Y-%m-%d}.log")
    if not acquire(lock):
        log.write(f"ODMOWA: trwa inny przebieg ({lock.name}); jeśli żaden nie działa, plik usuwa ręcznie Karol.")
        return 5
    code = 0
    try:
        log.write("START przebiegu dziennego paper serii 2")
        for name, command, extra_env in steps():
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
        log.write("KONIEC: oba kroki zakończone kodem 0")
        return 0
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
