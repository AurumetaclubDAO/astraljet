# -*- coding: utf-8 -*-
"""Paper RSI(2) Connorsa na SP500.r (pakiet 40, nr 2). Reguły: research/pakiet40/PAPIER_RSI2.md.

Decyzja Karola z 27.11.2026: „Najpierw papier”. Paper sprawdza drogę (dane, sygnał, wielkość pozycji, bramka,
księga, hamulec, zgodność z modelem). Nic nie idzie do brokera; o DEMO decyduje Karol osobno.

Ten sam sygnał co w badaniu (strategie_etap1.rsi2_signal), te same dane (backtest_d1.load: ostatni ciągły
odcinek) i koszty (run_seria2). Sygnał z zamknięcia dnia t, zlecenie na otwarciu następnej świecy po cenie z pliku.
Dzień jest księgowany dopiero po zakończeniu (data świecy < bieżący dzień serwera).

Pierwsze uruchomienie (po akceptacji reguł):
    .venv\\Scripts\\python.exe scripts\\paper_pakiet40.py --prog-hamulca <próg> --prog-decyzja "Karol, <data>" --start RRRR-MM-DD
Kolejne dni robi wrapper scripts/paper_seria2_dzienny.py. Stan i raport poza Git: .runtime/paper-pakiet40/
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "research" / "daily-trend" / "scripts"))
sys.path.insert(0, str(ROOT / "research" / "pakiet40"))

import backtest_d1 as bt  # noqa: E402
import run_seria2 as s2  # noqa: E402
import strategie_etap1 as st  # noqa: E402
from astraljet.application.mandates import MandateRequest, create_mandate  # noqa: E402
from astraljet.domain.enums import (  # noqa: E402
    ExecutionEnvironment, ExecutionResultState, RiskDecisionStatus, TechnicalStatus,
)
from astraljet.domain.errors import DomainBlockedError, ValidationError  # noqa: E402
from astraljet.domain.records import RiskDecisionRecord  # noqa: E402
from astraljet.executor.guard import ExecutorGuard  # noqa: E402
from astraljet.executor.paper import PaperExecutor  # noqa: E402
from astraljet.executor.ports import FrozenContext, OrderIntent  # noqa: E402
from astraljet.infrastructure.database import Database  # noqa: E402
from astraljet.lab import drawdown_brake as brake  # noqa: E402
from astraljet.lab.data_freshness import check_freshness  # noqa: E402
from astraljet.lab.position_sizing import SizingLimits, size_positions  # noqa: E402

RULES = ROOT / "research" / "pakiet40" / "PAPIER_RSI2.md"
DATA_DIR = ROOT / "research" / "daily-data" / "data" / "paper_pakiet40"
OUT_DIR = ROOT / ".runtime" / "paper-pakiet40"
ENVIRONMENT = "paper-pakiet40-rsi2"
SYMBOL = "SP500.r"
CAPITAL = 2500.0
FRESHNESS_DAYS = 4
SERVER_OFFSET_H = 2  # dzień serwera MT5 (zimą UTC+2); --dzien nadpisuje
LIMITS = SizingLimits(max_gross=Decimal("1"), max_per_market=Decimal("1"))
LABEL = ("PASS w badaniu przy DSR 0,32 (bez istotności); paper sprawdza drogę, nic nie idzie do brokera, "
         "o DEMO decyduje Karol")


# ---------- stan ----------

@dataclass
class PaperState:
    start: str
    capital0: float
    cash: float
    volume: float = 0.0                  # loty
    target: float = 0.0                  # ostatnia waga z sygnału (po hamulcu)
    pending: float | None = None         # waga do wykonania na otwarciu następnej świecy
    last_day: str | None = None
    rows: list[list] = field(default_factory=list)          # [dzień, kapitał na zamknięciu]
    costs: dict[str, float] = field(default_factory=lambda: {"spread": 0.0, "commission": 0.0, "financing": 0.0})
    trades: list[dict] = field(default_factory=list)
    refusals: list[dict] = field(default_factory=list)
    decisions: list[dict] = field(default_factory=list)
    brake_state: dict = field(default_factory=dict)
    brake_threshold: float | None = None
    brake_decision: str | None = None

    @classmethod
    def new(cls, capital: float, start: str) -> "PaperState":
        return cls(start=start, capital0=capital, cash=capital, brake_state=_brake_dump(brake.start(capital)))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.__dict__, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)

    @classmethod
    def load(cls, path: Path) -> "PaperState":
        return cls(**json.loads(path.read_text(encoding="utf-8")))


def _brake_dump(state: brake.BrakeState) -> dict:
    return {"peak": str(state.peak), "tripped": state.tripped, "tripped_at": state.tripped_at,
            "tripped_equity": None if state.tripped_equity is None else str(state.tripped_equity),
            "released_by": state.released_by, "released_at": state.released_at}


def _brake_load(data: dict) -> brake.BrakeState:
    return brake.BrakeState(peak=Decimal(data["peak"]), tripped=data["tripped"], tripped_at=data["tripped_at"],
                            tripped_equity=None if data["tripped_equity"] is None else Decimal(data["tripped_equity"]),
                            released_by=data["released_by"], released_at=data["released_at"])


# ---------- wykonawca PAPER ----------

def _iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cents_up(value: float) -> str:
    return str(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_CEILING))


class PaperGate:
    """PaperExecutor + mandat odnawiany przy każdym wykonaniu (limit = 100% bieżącego kapitału, bez krótkiej)."""

    def __init__(self, database: Database, now_fn) -> None:
        self.now_fn = now_fn
        self.guard = ExecutorGuard(database)
        self.executor = PaperExecutor(database, self.guard)
        self.lease = self.guard.acquire_lease(ENVIRONMENT, "paper-pakiet40", ttl_seconds=3600, now=now_fn())

    def context(self, equity: float, price: float, held_value: float = 0.0) -> FrozenContext:
        """Limit = bieżący kapitał; nie mniej niż wartość trzymanej pozycji, żeby zamknięcie zawsze przeszło
        (koszt i finansowanie schodzą z gotówki, więc pozycja bywa warta odrobinę więcej niż kapitał)."""
        now = self.now_fn()
        cap = _cents_up(max(equity, held_value))
        limits = {"max_notional": cap, "max_position_quantity": "1000000000000", "max_gross_exposure": cap}
        start, end = now - timedelta(minutes=1), now + timedelta(hours=1)
        risk = RiskDecisionRecord(
            record_id="RISK_DECISION-PAPER-P40-2", version=1, owner="Karol", created_at=_iso(now),
            technical_status=TechnicalStatus.COMPLETED, content_hash="0" * 64, limitations=(LABEL,),
            review_id="REVIEW-PAKIET40-ETAP1", scope="paper pakiet 40, nr 2 RSI(2)", valid_from=_iso(start),
            valid_until=_iso(end), limits=limits, decision=RiskDecisionStatus.ALLOWED,
            rationale="Decyzja Karola z 27.11.2026: „Najpierw papier” (PAPIER_RSI2.md).",
            permitted_next_step="tylko PAPER_CONTINUOUS", blockers=())
        mandate = create_mandate(risk_decision=risk, owner="Karol", request=MandateRequest(
            authorized_by="Karol", strategy_id="STRAT-P40-2-RSI2", strategy_version=1, code_hash="0" * 64,
            environment=ExecutionEnvironment.PAPER_CONTINUOUS, environment_id=ENVIRONMENT, account_id=None,
            instruments=(SYMBOL,), limits=limits, starts_at=_iso(start), expires_at=_iso(end),
            stop_conditions=("hamulec obsunięcia", "nieświeże dane", "kill switch"), max_data_age_seconds=3600))
        mandate = replace(mandate, limits={**mandate.limits, "allow_short": False})
        return FrozenContext(mandate=mandate, risk_decision=risk, strategy_id=mandate.strategy_id,
                             strategy_version=1, code_hash=mandate.code_hash, environment=mandate.environment,
                             environment_id=ENVIRONMENT, worker_id="paper-pakiet40", lease_id=self.lease.lease_id,
                             data_observed_at=_iso(now), marks={SYMBOL: Decimal(str(price))})

    def submit(self, ctx: FrozenContext, day: str, units: Decimal, price: float) -> tuple[bool, str]:
        intent_id = f"{ENVIRONMENT}:{day}:{SYMBOL}"
        intent = OrderIntent(intent_id=intent_id, instrument=SYMBOL, side="buy" if units > 0 else "sell",
                             quantity=abs(units), reference_price=Decimal(repr(price)), signal_id=f"SIGNAL-{intent_id}")
        try:
            receipt = self.executor.submit_intent(ctx, intent, idempotency_key=f"paper:{intent_id}", now=self.now_fn())
        except DomainBlockedError as exc:
            return False, exc.blocker
        if receipt.state is ExecutionResultState.ACCEPTED:
            return True, "accepted"
        if receipt.state is ExecutionResultState.DUPLICATE and receipt.previous_state is ExecutionResultState.ACCEPTED:
            return True, "duplicate (wykonane wcześniej)"
        return False, receipt.state.value

    def units(self) -> float:
        return float(self.executor.positions(ENVIRONMENT).quantities.get(SYMBOL, "0"))


# ---------- krok dnia ----------

def process_day(state: PaperState, bars: bt.Bars, spec, k: int, signal: list[float], gate: PaperGate | None,
                threshold: float) -> None:
    day, contract, costs = bars.dates[k], float(spec.contract_size), bars.costs
    if state.pending is not None:
        price = bars.o[k]
        equity = state.cash + state.volume * contract * price
        sized = size_positions({SYMBOL: state.pending}, capital=equity, prices={SYMBOL: price},
                               specs={SYMBOL: spec}, limits=LIMITS)[SYMBOL]
        new_volume = float(sized.volume)
        if sized.skipped and state.pending:
            state.refusals.append({"day": day, "reason": f"wielkość pozycji: {sized.reasons[-1]}"})
        change = new_volume - state.volume
        if abs(change) > 1e-12:
            ok = True
            if gate is not None:
                units = (Decimal(repr(new_volume)) - Decimal(repr(state.volume))) * Decimal(str(spec.contract_size))
                held_value = abs(state.volume) * contract * price
                ok, outcome = gate.submit(gate.context(equity, price, held_value), day, units, price)
                if not ok:
                    state.refusals.append({"day": day, "reason": f"bramka: {outcome}"})
            if ok:
                unit = contract * price
                spread_cost = abs(change) * unit * s2.side_rate(costs, "base")
                commission = costs.commission_side
                state.cash -= change * unit + spread_cost + commission
                state.volume = new_volume
                state.costs["spread"] += spread_cost
                state.costs["commission"] += commission
                state.trades.append({"day": day, "change": change, "volume_after": new_volume, "price": price,
                                     "spread_cost": spread_cost, "commission": commission})
        state.pending = None
    close = bars.c[k]
    if state.rows:
        held_days = (date.fromisoformat(day) - date.fromisoformat(state.rows[-1][0])).days
        if state.volume:
            financing = (abs(state.volume) * contract * close * s2.financing_rate(costs, "base", 1)
                         * held_days / 365)
            state.cash -= financing
            state.costs["financing"] += financing
    equity = state.cash + state.volume * contract * close
    state.rows.append([day, equity])
    state.last_day = day

    b = _brake_load(state.brake_state)
    was = b.tripped
    b = brake.observe(b, max(equity, 0.0), threshold=threshold, when=day)
    state.brake_state = _brake_dump(b)
    if b.tripped and not was:
        state.decisions.append({"day": day, "kind": "hamulec", "equity": equity})
    target = 0.0 if b.tripped else float(signal[k])
    if target != state.target:
        state.pending = target
        state.decisions.append({"day": day, "kind": "wejście" if target else "wyjście", "target": target,
                                "close": close})
    state.target = target


def advance(state: PaperState, bars: bt.Bars, spec, gate: PaperGate | None, threshold: float, today: str) -> int:
    """Księguje zakończone dni od startu (albo od ostatniego zaksięgowanego)."""
    signal = st.rsi2_signal(bars.c)
    done = 0
    for k, day in enumerate(bars.dates):
        if day < state.start or (state.last_day is not None and day <= state.last_day):
            continue
        if day >= today:
            break  # dzień serwera jeszcze trwa: świeca niezakończona
        process_day(state, bars, spec, k, signal, gate, threshold)
        done += 1
    return done


# ---------- porównanie z modelem ----------

def model_rows(bars: bt.Bars, start: str, last_day: str) -> list[list]:
    """Model badania (wagi bez lota, koszt bazowy) od dnia startu paper do ostatniego zaksięgowanego dnia."""
    keep = [i for i, d in enumerate(bars.dates) if d <= last_day]
    cut = bt.Bars(bars.name, [bars.dates[i] for i in keep], [bars.o[i] for i in keep], [bars.h[i] for i in keep],
                  [bars.l[i] for i in keep], [bars.c[i] for i in keep], bars.costs, bars.commission,
                  bars.min_lot_value)
    signal = [s if d >= start else 0.0 for s, d in zip(st.rsi2_signal(cut.c), cut.dates)]
    run = bt.simulate([cut], [bt.schedule(signal, "open")])
    rows, equity = [], 1.0
    for d, r in zip(cut.dates, run.returns):
        equity *= 1 + r
        if d >= start:
            rows.append([d, equity])
    return rows


def monthly(rows: list, base: float) -> dict[str, float]:
    ends, out, prev = {}, {}, base
    for day, equity in rows:
        ends[day[:7]] = equity
    for month in sorted(ends):
        out[month] = ends[month] / prev - 1
        prev = ends[month]
    return out


def compare(state: PaperState, bars: bt.Bars) -> list[dict]:
    if not state.rows:
        return []
    paper = monthly(state.rows, state.capital0)
    model = monthly(model_rows(bars, state.start, state.last_day), 1.0)
    # iloraz pokazuje, czy różnica zostaje w skali ekspozycji (lot w dół: około 85% modelu); przy zwrocie modelu
    # bliskim zera iloraz nic nie mówi, więc go nie ma
    return [{"month": m, "paper": paper[m], "model": model.get(m), "diff_pp": (paper[m] - model.get(m, 0.0)) * 100,
             "ratio": paper[m] / model[m] if abs(model.get(m) or 0.0) >= 0.001 else None}
            for m in sorted(paper)]


# ---------- raport ----------

def write_report(path: Path, state: PaperState, rows: list[dict], notes: list[str]) -> None:
    equity = state.rows[-1][1] if state.rows else state.capital0
    b = state.brake_state
    closed = sum(1 for t in state.trades if t["volume_after"] == 0)
    L = ["# Paper RSI(2) na SP500.r (pakiet 40, nr 2)", "", f"**{LABEL}.**", "",
         f"- Aktualizacja: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, `scripts/paper_pakiet40.py`, "
         f"reguły `research/pakiet40/PAPIER_RSI2.md`.",
         *[f"- {n}" for n in notes],
         f"- Start: {state.start}; ostatni zaksięgowany dzień: {state.last_day or '-'}.",
         f"- Kapitał: {equity:.2f} USD (start {state.capital0:.2f}); gotówka {state.cash:.2f} USD.",
         f"- Pozycja: {state.volume:g} lota; ostatni sygnał: {state.target:g}"
         + ("; zlecenie czeka na otwarcie następnej świecy." if state.pending is not None else "."),
         f"- Transakcje: {len(state.trades)} (zamknięte pozycje: {closed}). Koszty: spread {state.costs['spread']:.2f}, "
         f"prowizja {state.costs['commission']:.2f}, finansowanie {state.costs['financing']:.2f} USD.",
         f"- Próg hamulca: {state.brake_threshold:.0%} od szczytu (decyzja: {state.brake_decision})."
         if state.brake_threshold is not None else "- Próg hamulca: nie zapisany.",
         f"- Hamulec: {'ZACIĄGNIĘTY ' + str(b['tripped_at']) if b['tripped'] else 'nie zadziałał'} "
         f"(szczyt {float(b['peak']):.2f} USD)."]
    if state.trades:
        L += ["", "| Dzień | Zmiana [lot] | Po zmianie | Cena | Spread [USD] |", "|---|---:|---:|---:|---:|"]
        L += [f"| {t['day']} | {t['change']:+g} | {t['volume_after']:g} | {t['price']:.2f} | {t['spread_cost']:.2f} |"
              for t in state.trades[-20:]]
    if state.refusals:
        L += ["", "Odmowy (ostatnie 10):", *[f"- {r['day']}: {r['reason']}" for r in state.refusals[-10:]]]
    if rows:
        L += ["", "Paper obok modelu badania (wagi bez lota). Lot zaokrąglany w dół daje paperowi około 85% ekspozycji "
              "modelu, więc iloraz paper/model powinien zostawać w tej okolicy; inny iloraz jest do wyjaśnienia.", "",
              "| Miesiąc | Paper | Model | Różnica [pp] | Paper/model |", "|---|---:|---:|---:|---:|"]
        L += [f"| {r['month']} | {r['paper'] * 100:.2f}% | "
              + ("—" if r["model"] is None else f"{r['model'] * 100:.2f}%") + f" | {r['diff_pp']:+.2f} | "
              + ("—" if r.get("ratio") is None else f"{r['ratio']:.2f}") + " |" for r in rows]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------- uruchomienie ----------

def acceptance_block(text: str) -> str | None:
    if "Status: PROJEKT" in text:
        return ("Reguły paper RSI(2) mają status PROJEKT (czekają na decyzję Karola o progu hamulca i kryteriach oceny). "
                "Do tego czasu paper nie startuje.")
    return None


def load_bars(folder: Path):
    bars = bt.load(SYMBOL, folder=folder, spreads=s2.load_spreads(s2.SPREAD_REPORT))
    return bars, s2.market_from_files(folder, SYMBOL).spec


def server_today() -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=SERVER_OFFSET_H)).date().isoformat()


def run(*, threshold: float, start: str | None, today: str, threshold_decision: str | None = None,
        data_dir: Path = DATA_DIR, out_dir: Path = OUT_DIR, rules: Path = RULES, capital: float = CAPITAL,
        bars=None, spec=None, now_fn=lambda: datetime.now(timezone.utc)) -> dict:
    block = acceptance_block(rules.read_text(encoding="utf-8"))
    if block:
        raise ValidationError(block)
    if bars is None:
        bars, spec = load_bars(data_dir)
    notes = []
    path = out_dir / ENVIRONMENT / "state.json"
    if path.exists():
        state = PaperState.load(path)
        if state.brake_threshold is not None and abs(state.brake_threshold - threshold) > 1e-12:
            if not threshold_decision:
                raise ValidationError(f"Próg hamulca {threshold} różni się od zapisanego {state.brake_threshold} "
                                      f"({state.brake_decision}). Zmiana wymaga decyzji Karola w --prog-decyzja.")
            notes.append(f"zmiana progu hamulca {state.brake_threshold} -> {threshold} ({threshold_decision})")
            state.brake_threshold, state.brake_decision = threshold, threshold_decision
    else:
        if start is None:
            raise ValidationError("Pierwsze uruchomienie wymaga --start (dzień startu paper).")
        if not threshold_decision:
            raise ValidationError("Pierwsze uruchomienie wymaga --prog-decyzja (kto i kiedy ustalił próg hamulca).")
        state = PaperState.new(capital, start)
        state.brake_threshold, state.brake_decision = threshold, threshold_decision
    # Świeżość liczona od ostatniej zakończonej świecy; świeca bieżącego dnia serwera jeszcze trwa i jest pomijana.
    finished = [d for d in bars.dates if d < today]
    report = check_freshness({SYMBOL: finished[-1] if finished else None}, today=today,
                             max_age_days={SYMBOL: FRESHNESS_DAYS})
    stale = [f"{r.symbol}: {r.reason}" for r in report.values() if not r.fresh]
    if stale:
        state.refusals.append({"day": today, "reason": "nieświeże dane: " + "; ".join(stale)})
        notes.append("Nieświeże dane, nic nie zaksięgowano: " + "; ".join(stale))
    else:
        database = Database.from_state_dir(out_dir / "state")
        database.initialize()
        gate = PaperGate(database, now_fn)
        booked = advance(state, bars, spec, gate, threshold, today)
        held, ledger = gate.units(), state.volume * float(spec.contract_size)
        notes.append(f"zaksięgowano {booked} dni")
        if abs(held - ledger) > 1e-6:
            state.refusals.append({"day": today, "reason": f"księga ({ledger}) różni się od wykonawcy ({held})"})
            notes.append("ROZBIEŻNOŚĆ księgi z wykonawcą")
    state.save(path)
    rows = compare(state, bars)
    write_report(out_dir / "RAPORT_PAPER_RSI2.md", state, rows, notes)
    return {"state": state, "comparison": rows, "stale": stale}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prog-hamulca", dest="threshold", type=float, required=True,
                    help="próg hamulca obsunięcia jako ułamek (ustala Karol)")
    ap.add_argument("--prog-decyzja", dest="decision", help='kto i kiedy ustalił próg, np. "Karol, 27.11.2026"')
    ap.add_argument("--start", help="dzień startu paper RRRR-MM-DD (tylko przy pierwszym uruchomieniu)")
    ap.add_argument("--dzien", help="bieżący dzień serwera (domyślnie UTC+2)")
    ap.add_argument("--dane", type=Path, default=DATA_DIR)
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:  # noqa: BLE001
        pass
    try:
        out = run(threshold=a.threshold, start=a.start, today=a.dzien or server_today(), data_dir=a.dane,
                  threshold_decision=a.decision)
    except ValidationError as exc:
        print(f"Odmowa: {exc}")
        return 2
    print(f"Raport: {OUT_DIR / 'RAPORT_PAPER_RSI2.md'}")
    return 1 if out["stale"] else 0


if __name__ == "__main__":
    sys.exit(main())
