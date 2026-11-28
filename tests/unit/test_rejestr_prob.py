"""Rejestr prób: warianty serii 2 trafiają do tabeli i do łącznej liczby prób."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'research' / 'tools'))

import rejestr_prob as rp  # noqa: E402


def variant(label: str, scenario: str = 'base', delay: int = 0, params=(252, 60)) -> dict:
    return {'label': label, 'params': list(params), 'scenario': scenario, 'delay': delay,
            'out_of_sample': {'net_return': -0.05, 'max_drawdown': 0.1, 'sharpe': -0.2}}


class SeriesTwoRows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        saved = (rp.H1_FILE, rp.H23_FILE, rp.DIAG_FILE, rp.S2_FILE, rp.P40_FILE, rp.P40_DIAG_FILE)
        self.addCleanup(lambda: setattr_all(saved))
        rp.H1_FILE = rp.H23_FILE = rp.DIAG_FILE = rp.P40_FILE = rp.P40_DIAG_FILE = folder / 'brak.json'
        self.folder = folder
        rp.S2_FILE = folder / 'wynik_seria2_2500.json'
        result = {'hypothesis': 'H4', 'verdict': 'FAIL', 'checks': [{'passed': True}] + [{'passed': False}] * 5,
                  'variants': [variant(f'główny_{s}_opóźnienie{d}', s, d) for s in ('base', 'stress') for d in (0, 1)],
                  'neighbours': [variant(f'sąsiad_{l}_{v}', params=(l, v)) for l, v in
                                 [(202, 48), (202, 60), (202, 72), (252, 48), (252, 72), (302, 48), (302, 60), (302, 72)]],
                  'benchmark': variant('punkt_odniesienia')}
        rp.S2_FILE.write_text(json.dumps({'generated_at': '2026-11-21T03:00:00+00:00', 'capital': 2500, 'gross': 1,
                                          'data_sha256': {'IWM': 'a' * 64, 'ETHUSD': 'b' * 64},
                                          'results': [result, {**result, 'hypothesis': 'H5'}]}), encoding='utf-8')

    def test_both_hypotheses_and_all_variants_are_counted(self):
        text = rp.build()
        self.assertIn('Uruchomionych wariantów łącznie: 24.', text)
        self.assertEqual(text.count('| H4 | '), 1 + 12)
        self.assertEqual(text.count('| H5 | '), 1 + 12)
        self.assertIn('| H4 | trend w obie strony, koszyk CFD w lotach | FAIL | 1 z 6 | 12 | 2026-11-21 |', text)

    def test_benchmark_is_not_counted_as_a_trial(self):
        self.assertNotIn('punkt_odniesienia', rp.build())


class Pakiet40Rows(SeriesTwoRows):
    """Pakiet 40: jeden wiersz hipotezy na strategię, warianty główne, informacyjny i sąsiedzi, przebiegi diagnostyczne."""

    def setUp(self):
        super().setUp()
        oos = {'total': 0.137, 'max_dd': 0.084, 'sharpe': 1.11}
        periods = {'periods': {'od 2025': oos, 'całość': oos}}
        strategy = {'nr': 2, 'name': 'RSI(2) Connorsa', 'markets': ['SP500.r'], 'verdict': 'PASS', 'failed': [],
                    'dsr': 0.32, 'dsr_trials': 71, 'bazowy': periods, 'stresowy': periods, 'opoznienie_t2': periods,
                    'zamkniecie_informacyjnie': periods, 'kup_i_trzymaj': periods,
                    'sasiedzi': [{'params': {'rsi_max': 10, 'trend': 160}, 'od 2025': oos},
                                 {'params': {'rsi_max': 8, 'trend': 200}, 'od 2025': None}]}
        failed = {**strategy, 'nr': 15, 'name': 'Timing SMA200', 'verdict': 'FAIL', 'failed': ['a', 'b'],
                  'sasiedzi': strategy['sasiedzi'][:1]}
        del failed['zamkniecie_informacyjnie']
        rp.P40_FILE = self.folder / 'wynik_etap1.json'
        rp.P40_FILE.write_text(json.dumps({'generated_at': '2026-11-27T20:00:00+00:00', 'data_sha256': {'SP500.r': 'c' * 64},
                                           'results': [strategy, failed]}), encoding='utf-8')
        rp.P40_DIAG_FILE = self.folder / 'przebiegi_diagnostyczne.json'
        rp.P40_DIAG_FILE.write_text(json.dumps({'runs': [
            {'data': '2026-11-26', 'kto': 'sesja', 'przebiegi': 36, 'opis': 'wersja 1 (wycofana)', 'zrodlo': 'commit 0f86861'},
            {'data': '2026-11-26', 'kto': 'koordynator', 'przebiegi': 8, 'opis': 'rachunek kontrolny', 'zrodlo': 'zgłoszenie'}]}),
            encoding='utf-8')

    def test_both_hypotheses_and_all_variants_are_counted(self):
        text = rp.build()
        self.assertIn('Uruchomionych wariantów łącznie: 34.', text)       # 24 z serii 2 + 6 + 4
        self.assertEqual(text.count('| P40-2 | '), 1 + 6)                 # 3 główne, zamknięcie, 2 sąsiadów
        self.assertEqual(text.count('| P40-15 | '), 1 + 4)                # 3 główne, 1 sąsiad, bez zamknięcia
        self.assertIn('| P40-2 | RSI(2) Connorsa (SP500.r), DSR 0.32 przy 71 próbach | PASS | 6 z 6 | 6 | 2026-11-27 |', text)
        self.assertIn('| P40-15 | Timing SMA200 (SP500.r), DSR 0.32 przy 71 próbach | FAIL | 4 z 6 | 4 |', text)
        self.assertIn('| P40-2 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +13.7% | 8.4% | 1.11 |', text)
        self.assertIn('| P40-2 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 |', text)
        self.assertIn('| P40-2 | zamknięcie_t | informacyjny |', text)
        self.assertIn('| P40-2 | sąsiad_rsi_max=8, trend=200 | sąsiad | rsi_max=8, trend=200 | bazowy | t+1 | brak | brak | brak |', text)

    def test_diagnostic_runs_include_retracted_version_and_control_runs(self):
        text = rp.build()
        self.assertIn('## Przebiegi diagnostyczne pakietu 40', text)
        self.assertIn('Liczba przebiegów: 44.', text)
        self.assertIn('| 2026-11-26 | sesja | 36 | wersja 1 (wycofana) | commit 0f86861 |', text)
        self.assertNotIn('kup_i_trzymaj', text)


def setattr_all(saved) -> None:
    rp.H1_FILE, rp.H23_FILE, rp.DIAG_FILE, rp.S2_FILE, rp.P40_FILE, rp.P40_DIAG_FILE = saved


if __name__ == '__main__':
    unittest.main()
