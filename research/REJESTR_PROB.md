# Rejestr prób

Każdy uruchomiony wariant każdej hipotezy, także nieudany. Plik tworzy `research/tools/rejestr_prob.py`
z plików wyników. Nie edytuj go ręcznie. Zasady: `docs/research/PROTOKOL_WALIDACJI.md`.

Uruchomionych wariantów łącznie: 173. Im więcej prób, tym większa szansa, że dobry wynik jest
przypadkiem, dlatego ta liczba stoi na górze.

## Hipotezy

| Hipoteza | Opis | Werdykt | Kryteria spełnione | Warianty | Data | Dane (SHA-256) |
|---|---|---|---|---|---|---|
| H1 | tygodniowy model BTC/ETH z filtrem reżimu | FAIL | 1 z 6 | 12 | 2026-11-17 | 5012ca5fa526 |
| H2 | podążanie za trendem | FAIL | 4 z 6 | 12 | 2026-11-18 | w pliku wyniku |
| H3 | rotacja momentum | FAIL | 1 z 6 | 12 | 2026-11-18 | w pliku wyniku |
| H4 | trend w obie strony, koszyk CFD w lotach | FAIL | 1 z 6 | 12 | 2026-11-21 | 11 plików, w pliku wyniku |
| H5 | trend tylko długi, koszyk CFD w lotach | FAIL | 1 z 6 | 12 | 2026-11-21 | 11 plików, w pliku wyniku |
| P40-2 | RSI(2) Connorsa (SP500.r), DSR 0.32 przy 71 próbach | PASS | 6 z 6 | 12 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-8 | IBS + dolne pasmo (SP500.r), DSR 0.13 przy 71 próbach | FAIL | 5 z 6 | 12 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-15 | Timing SMA200 (SP500.r), DSR 0.02 przy 71 próbach | FAIL | 2 z 6 | 5 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-17 | Bollinger + SMA200 (SP500.r), DSR 0.17 przy 71 próbach | FAIL | 5 z 6 | 12 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-21 | Przełom miesiąca (SP500.r), DSR 0.04 przy 71 próbach | FAIL | 2 z 6 | 12 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-24 | Risk parity bez obligacji (SP500.r, XAUUSD+, USOUSD, EURUSD+), DSR 0.17 przy 71 próbach | PASS | 6 z 6 | 5 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-31 | Golden cross 50/200 (SP500.r, BTCUSD), DSR 0.00 przy 71 próbach | FAIL | 0 z 6 | 11 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-32 | Pary XAU/XAG (z-score) (XAUUSD+, XAGUSD), DSR 0.00 przy 71 próbach | FAIL | 0 z 6 | 11 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-35 | Przecięcie EMA 9/21 (SP500.r, BTCUSD, EURUSD+), DSR 0.03 przy 71 próbach | FAIL | 3 z 6 | 11 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-36 | Supertrend + DEMA200 (SP500.r, BTCUSD), DSR 0.01 przy 71 próbach | FAIL | 2 z 6 | 11 | 2026-11-27 | 8 plików, w pliku wyniku |
| P40-38 | Turtle / Donchian 20/10 (SP500.r, XAUUSD+, XAGUSD, USOUSD, EURUSD+, GBPUSD+, AUDUSD+, BTCUSD), DSR 0.01 przy 71 próbach | FAIL | 1 z 6 | 11 | 2026-11-27 | 8 plików, w pliku wyniku |

## Warianty

Liczby dotyczą próby poza strojeniem (od 01.01.2025).

| Hipoteza | Wariant | Rola | Parametry | Koszt | Opóźnienie | Zwrot | Obsunięcie | Sharpe |
|---|---|---|---|---|---|---|---|---|
| H1 | bazowy_40pb | główny | SMA 200, nachylenie 20 | 40 pb | 0 | -1.8% | 35.0% | 0.13 |
| H1 | stres_75pb | główny | SMA 200, nachylenie 20 | 75 pb | 0 | -2.6% | 35.1% | 0.11 |
| H1 | bazowy_40pb_opoznienie | główny | SMA 200, nachylenie 20 | 40 pb | 1 | -3.4% | 34.8% | 0.10 |
| H1 | stres_75pb_opoznienie | główny | SMA 200, nachylenie 20 | 75 pb | 1 | -4.2% | 34.9% | 0.08 |
| H1 | sasiad_sma160_nach16 | sąsiad | SMA 160, nachylenie 16 | 40 pb | 0 | +2.0% | 32.9% | 0.19 |
| H1 | sasiad_sma160_nach20 | sąsiad | SMA 160, nachylenie 20 | 40 pb | 0 | +2.0% | 32.9% | 0.19 |
| H1 | sasiad_sma160_nach24 | sąsiad | SMA 160, nachylenie 24 | 40 pb | 0 | +2.0% | 32.9% | 0.19 |
| H1 | sasiad_sma200_nach16 | sąsiad | SMA 200, nachylenie 16 | 40 pb | 0 | -1.8% | 35.0% | 0.13 |
| H1 | sasiad_sma200_nach24 | sąsiad | SMA 200, nachylenie 24 | 40 pb | 0 | -2.3% | 35.0% | 0.12 |
| H1 | sasiad_sma240_nach16 | sąsiad | SMA 240, nachylenie 16 | 40 pb | 0 | +0.8% | 35.2% | 0.18 |
| H1 | sasiad_sma240_nach20 | sąsiad | SMA 240, nachylenie 20 | 40 pb | 0 | +0.8% | 35.2% | 0.18 |
| H1 | sasiad_sma240_nach24 | sąsiad | SMA 240, nachylenie 24 | 40 pb | 0 | +0.8% | 35.2% | 0.18 |
| H2 | główny_base_opóźnienie0 | główny | 252, 60 | bazowy | 0 | +9.6% | 8.8% | 0.60 |
| H2 | główny_base_opóźnienie1 | główny | 252, 60 | bazowy | 1 | +9.7% | 9.2% | 0.60 |
| H2 | główny_stress_opóźnienie0 | główny | 252, 60 | stresowy | 0 | +2.8% | 9.5% | 0.21 |
| H2 | główny_stress_opóźnienie1 | główny | 252, 60 | stresowy | 1 | +3.3% | 9.5% | 0.24 |
| H2 | sąsiad_202_48 | sąsiad | 202, 48 | bazowy | 0 | +10.2% | 7.5% | 0.66 |
| H2 | sąsiad_202_60 | sąsiad | 202, 60 | bazowy | 0 | +10.0% | 7.5% | 0.66 |
| H2 | sąsiad_202_72 | sąsiad | 202, 72 | bazowy | 0 | +9.4% | 7.9% | 0.61 |
| H2 | sąsiad_252_48 | sąsiad | 252, 48 | bazowy | 0 | +9.8% | 9.2% | 0.60 |
| H2 | sąsiad_252_72 | sąsiad | 252, 72 | bazowy | 0 | +8.8% | 9.8% | 0.54 |
| H2 | sąsiad_302_48 | sąsiad | 302, 48 | bazowy | 0 | +9.8% | 9.2% | 0.59 |
| H2 | sąsiad_302_60 | sąsiad | 302, 60 | bazowy | 0 | +9.5% | 8.8% | 0.58 |
| H2 | sąsiad_302_72 | sąsiad | 302, 72 | bazowy | 0 | +9.4% | 9.7% | 0.56 |
| H3 | główny_base_opóźnienie0 | główny | 126, 3 | bazowy | 0 | -2.3% | 25.2% | 0.01 |
| H3 | główny_base_opóźnienie1 | główny | 126, 3 | bazowy | 1 | +1.2% | 22.6% | 0.12 |
| H3 | główny_stress_opóźnienie0 | główny | 126, 3 | stresowy | 0 | -11.0% | 27.8% | -0.28 |
| H3 | główny_stress_opóźnienie1 | główny | 126, 3 | stresowy | 1 | -7.9% | 25.4% | -0.17 |
| H3 | sąsiad_101_2 | sąsiad | 101, 2 | bazowy | 0 | -17.3% | 41.3% | -0.34 |
| H3 | sąsiad_101_3 | sąsiad | 101, 3 | bazowy | 0 | -13.8% | 29.3% | -0.37 |
| H3 | sąsiad_101_4 | sąsiad | 101, 4 | bazowy | 0 | -6.1% | 22.9% | -0.15 |
| H3 | sąsiad_126_2 | sąsiad | 126, 2 | bazowy | 0 | -21.6% | 37.8% | -0.46 |
| H3 | sąsiad_126_4 | sąsiad | 126, 4 | bazowy | 0 | +11.7% | 14.7% | 0.49 |
| H3 | sąsiad_151_2 | sąsiad | 151, 2 | bazowy | 0 | -5.0% | 30.9% | 0.00 |
| H3 | sąsiad_151_3 | sąsiad | 151, 3 | bazowy | 0 | +10.1% | 22.1% | 0.37 |
| H3 | sąsiad_151_4 | sąsiad | 151, 4 | bazowy | 0 | +4.3% | 15.4% | 0.22 |
| H4 | główny_base_opóźnienie0 | główny | 252, 60 | bazowy | 0 | -10.6% | 13.0% | -0.59 |
| H4 | główny_base_opóźnienie1 | główny | 252, 60 | bazowy | 1 | -8.7% | 10.6% | -0.49 |
| H4 | główny_stress_opóźnienie0 | główny | 252, 60 | stresowy | 0 | -29.0% | 29.0% | -1.60 |
| H4 | główny_stress_opóźnienie1 | główny | 252, 60 | stresowy | 1 | -29.2% | 29.2% | -1.81 |
| H4 | sąsiad_202_48 | sąsiad | 202, 48 | bazowy | 0 | -22.9% | 22.9% | -1.38 |
| H4 | sąsiad_202_60 | sąsiad | 202, 60 | bazowy | 0 | -21.7% | 21.7% | -1.32 |
| H4 | sąsiad_202_72 | sąsiad | 202, 72 | bazowy | 0 | -21.0% | 21.0% | -1.25 |
| H4 | sąsiad_252_48 | sąsiad | 252, 48 | bazowy | 0 | -13.7% | 16.2% | -0.75 |
| H4 | sąsiad_252_72 | sąsiad | 252, 72 | bazowy | 0 | -10.6% | 13.0% | -0.59 |
| H4 | sąsiad_302_48 | sąsiad | 302, 48 | bazowy | 0 | -20.8% | 21.2% | -1.07 |
| H4 | sąsiad_302_60 | sąsiad | 302, 60 | bazowy | 0 | -14.7% | 17.7% | -0.70 |
| H4 | sąsiad_302_72 | sąsiad | 302, 72 | bazowy | 0 | -15.7% | 17.9% | -0.74 |
| H5 | główny_base_opóźnienie0 | główny | 252, 60 | bazowy | 0 | -6.5% | 10.7% | -0.32 |
| H5 | główny_base_opóźnienie1 | główny | 252, 60 | bazowy | 1 | -3.4% | 10.4% | -0.15 |
| H5 | główny_stress_opóźnienie0 | główny | 252, 60 | stresowy | 0 | -17.8% | 19.0% | -0.98 |
| H5 | główny_stress_opóźnienie1 | główny | 252, 60 | stresowy | 1 | -16.4% | 17.1% | -0.95 |
| H5 | sąsiad_202_48 | sąsiad | 202, 48 | bazowy | 0 | -14.5% | 15.1% | -0.79 |
| H5 | sąsiad_202_60 | sąsiad | 202, 60 | bazowy | 0 | -12.4% | 13.5% | -0.66 |
| H5 | sąsiad_202_72 | sąsiad | 202, 72 | bazowy | 0 | -12.0% | 14.1% | -0.62 |
| H5 | sąsiad_252_48 | sąsiad | 252, 48 | bazowy | 0 | -10.3% | 12.3% | -0.54 |
| H5 | sąsiad_252_72 | sąsiad | 252, 72 | bazowy | 0 | -7.2% | 10.9% | -0.35 |
| H5 | sąsiad_302_48 | sąsiad | 302, 48 | bazowy | 0 | -12.7% | 14.6% | -0.58 |
| H5 | sąsiad_302_60 | sąsiad | 302, 60 | bazowy | 0 | -9.7% | 15.8% | -0.43 |
| H5 | sąsiad_302_72 | sąsiad | 302, 72 | bazowy | 0 | -7.7% | 15.4% | -0.32 |
| P40-2 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +13.7% | 8.4% | 1.11 |
| P40-2 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +11.5% | 8.7% | 0.94 |
| P40-2 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | +4.4% | 8.3% | 0.37 |
| P40-2 | zamknięcie_t | informacyjny | główne | bazowy | t (zamknięcie) | +16.5% | 8.4% | 1.29 |
| P40-2 | sąsiad_rsi_max=10, trend=160 | sąsiad | rsi_max=10, trend=160 | bazowy | t+1 | +11.9% | 8.4% | 0.99 |
| P40-2 | sąsiad_rsi_max=10, trend=240 | sąsiad | rsi_max=10, trend=240 | bazowy | t+1 | +12.3% | 8.4% | 0.95 |
| P40-2 | sąsiad_rsi_max=8, trend=200 | sąsiad | rsi_max=8, trend=200 | bazowy | t+1 | +11.0% | 8.4% | 1.01 |
| P40-2 | sąsiad_rsi_max=8, trend=160 | sąsiad | rsi_max=8, trend=160 | bazowy | t+1 | +11.0% | 8.4% | 1.01 |
| P40-2 | sąsiad_rsi_max=8, trend=240 | sąsiad | rsi_max=8, trend=240 | bazowy | t+1 | +9.2% | 8.4% | 0.81 |
| P40-2 | sąsiad_rsi_max=12, trend=200 | sąsiad | rsi_max=12, trend=200 | bazowy | t+1 | +11.5% | 8.4% | 0.87 |
| P40-2 | sąsiad_rsi_max=12, trend=160 | sąsiad | rsi_max=12, trend=160 | bazowy | t+1 | +15.1% | 8.4% | 1.16 |
| P40-2 | sąsiad_rsi_max=12, trend=240 | sąsiad | rsi_max=12, trend=240 | bazowy | t+1 | +13.7% | 8.4% | 1.00 |
| P40-8 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +14.0% | 12.9% | 0.68 |
| P40-8 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +12.0% | 13.2% | 0.60 |
| P40-8 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | +11.5% | 7.4% | 0.57 |
| P40-8 | zamknięcie_t | informacyjny | główne | bazowy | t (zamknięcie) | +14.5% | 12.9% | 0.70 |
| P40-8 | sąsiad_mult=2.5, ibs_max=0.24 | sąsiad | mult=2.5, ibs_max=0.24 | bazowy | t+1 | +17.8% | 12.9% | 0.86 |
| P40-8 | sąsiad_mult=2.5, ibs_max=0.36 | sąsiad | mult=2.5, ibs_max=0.36 | bazowy | t+1 | +15.6% | 12.9% | 0.75 |
| P40-8 | sąsiad_mult=2.0, ibs_max=0.3 | sąsiad | mult=2.0, ibs_max=0.3 | bazowy | t+1 | +11.5% | 13.3% | 0.55 |
| P40-8 | sąsiad_mult=2.0, ibs_max=0.24 | sąsiad | mult=2.0, ibs_max=0.24 | bazowy | t+1 | +12.3% | 13.3% | 0.59 |
| P40-8 | sąsiad_mult=2.0, ibs_max=0.36 | sąsiad | mult=2.0, ibs_max=0.36 | bazowy | t+1 | +12.4% | 13.3% | 0.58 |
| P40-8 | sąsiad_mult=3.0, ibs_max=0.3 | sąsiad | mult=3.0, ibs_max=0.3 | bazowy | t+1 | +20.1% | 12.9% | 0.99 |
| P40-8 | sąsiad_mult=3.0, ibs_max=0.24 | sąsiad | mult=3.0, ibs_max=0.24 | bazowy | t+1 | +20.1% | 12.9% | 0.99 |
| P40-8 | sąsiad_mult=3.0, ibs_max=0.36 | sąsiad | mult=3.0, ibs_max=0.36 | bazowy | t+1 | +21.8% | 12.9% | 1.06 |
| P40-15 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | -1.7% | 12.5% | -0.01 |
| P40-15 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -11.0% | 14.6% | -0.41 |
| P40-15 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -4.5% | 12.3% | -0.13 |
| P40-15 | sąsiad_n=160 | sąsiad | n=160 | bazowy | t+1 | +1.7% | 9.9% | 0.14 |
| P40-15 | sąsiad_n=240 | sąsiad | n=240 | bazowy | t+1 | -5.9% | 15.8% | -0.18 |
| P40-17 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +11.0% | 7.8% | 0.76 |
| P40-17 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +8.8% | 8.0% | 0.62 |
| P40-17 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -3.0% | 10.0% | -0.17 |
| P40-17 | zamknięcie_t | informacyjny | główne | bazowy | t (zamknięcie) | +11.6% | 7.8% | 0.79 |
| P40-17 | sąsiad_period=20, width=1.6 | sąsiad | period=20, width=1.6 | bazowy | t+1 | +8.3% | 8.7% | 0.56 |
| P40-17 | sąsiad_period=20, width=2.4 | sąsiad | period=20, width=2.4 | bazowy | t+1 | +12.5% | 7.2% | 1.03 |
| P40-17 | sąsiad_period=16, width=2.0 | sąsiad | period=16, width=2.0 | bazowy | t+1 | +17.4% | 7.2% | 1.22 |
| P40-17 | sąsiad_period=16, width=1.6 | sąsiad | period=16, width=1.6 | bazowy | t+1 | +12.2% | 8.2% | 0.84 |
| P40-17 | sąsiad_period=16, width=2.4 | sąsiad | period=16, width=2.4 | bazowy | t+1 | +6.3% | 7.2% | 0.58 |
| P40-17 | sąsiad_period=24, width=2.0 | sąsiad | period=24, width=2.0 | bazowy | t+1 | +4.9% | 7.8% | 0.34 |
| P40-17 | sąsiad_period=24, width=1.6 | sąsiad | period=24, width=1.6 | bazowy | t+1 | +3.1% | 8.2% | 0.23 |
| P40-17 | sąsiad_period=24, width=2.4 | sąsiad | period=24, width=2.4 | bazowy | t+1 | +7.5% | 7.2% | 0.59 |
| P40-21 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +2.3% | 8.3% | 0.20 |
| P40-21 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -1.1% | 10.2% | -0.04 |
| P40-21 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -11.6% | 21.8% | -0.63 |
| P40-21 | zamknięcie_t | informacyjny | główne | bazowy | t (zamknięcie) | +2.4% | 8.5% | 0.21 |
| P40-21 | sąsiad_before_end=4, after_start=2 | sąsiad | before_end=4, after_start=2 | bazowy | t+1 | -1.4% | 8.7% | -0.08 |
| P40-21 | sąsiad_before_end=4, after_start=4 | sąsiad | before_end=4, after_start=4 | bazowy | t+1 | -15.2% | 22.5% | -0.83 |
| P40-21 | sąsiad_before_end=3, after_start=3 | sąsiad | before_end=3, after_start=3 | bazowy | t+1 | +6.5% | 8.5% | 0.54 |
| P40-21 | sąsiad_before_end=3, after_start=2 | sąsiad | before_end=3, after_start=2 | bazowy | t+1 | +2.7% | 8.0% | 0.27 |
| P40-21 | sąsiad_before_end=3, after_start=4 | sąsiad | before_end=3, after_start=4 | bazowy | t+1 | -11.6% | 21.8% | -0.63 |
| P40-21 | sąsiad_before_end=5, after_start=3 | sąsiad | before_end=5, after_start=3 | bazowy | t+1 | +2.6% | 9.9% | 0.22 |
| P40-21 | sąsiad_before_end=5, after_start=2 | sąsiad | before_end=5, after_start=2 | bazowy | t+1 | -1.0% | 9.6% | -0.05 |
| P40-21 | sąsiad_before_end=5, after_start=4 | sąsiad | before_end=5, after_start=4 | bazowy | t+1 | -14.9% | 22.9% | -0.78 |
| P40-24 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +11.9% | 10.5% | 0.75 |
| P40-24 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +5.6% | 11.9% | 0.38 |
| P40-24 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | +11.8% | 10.3% | 0.74 |
| P40-24 | sąsiad_window=48 | sąsiad | window=48 | bazowy | t+1 | +12.3% | 10.3% | 0.77 |
| P40-24 | sąsiad_window=72 | sąsiad | window=72 | bazowy | t+1 | +11.5% | 10.2% | 0.72 |
| P40-31 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | -29.7% | 34.9% | -0.85 |
| P40-31 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -35.4% | 40.1% | -1.04 |
| P40-31 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -31.2% | 36.4% | -0.91 |
| P40-31 | sąsiad_fast=50, slow=160 | sąsiad | fast=50, slow=160 | bazowy | t+1 | -34.3% | 39.2% | -1.11 |
| P40-31 | sąsiad_fast=50, slow=240 | sąsiad | fast=50, slow=240 | bazowy | t+1 | -22.3% | 28.7% | -0.51 |
| P40-31 | sąsiad_fast=40, slow=200 | sąsiad | fast=40, slow=200 | bazowy | t+1 | -25.1% | 30.7% | -0.72 |
| P40-31 | sąsiad_fast=40, slow=160 | sąsiad | fast=40, slow=160 | bazowy | t+1 | -30.6% | 35.8% | -0.96 |
| P40-31 | sąsiad_fast=40, slow=240 | sąsiad | fast=40, slow=240 | bazowy | t+1 | -17.9% | 27.2% | -0.38 |
| P40-31 | sąsiad_fast=60, slow=200 | sąsiad | fast=60, slow=200 | bazowy | t+1 | -28.2% | 33.6% | -0.74 |
| P40-31 | sąsiad_fast=60, slow=160 | sąsiad | fast=60, slow=160 | bazowy | t+1 | -21.8% | 27.7% | -0.59 |
| P40-31 | sąsiad_fast=60, slow=240 | sąsiad | fast=60, slow=240 | bazowy | t+1 | -16.9% | 26.0% | -0.34 |
| P40-32 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | -27.2% | 34.2% | -0.91 |
| P40-32 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -29.4% | 35.5% | -1.01 |
| P40-32 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -24.8% | 32.6% | -0.86 |
| P40-32 | sąsiad_window=60, entry=1.6 | sąsiad | window=60, entry=1.6 | bazowy | t+1 | -34.5% | 39.0% | -1.17 |
| P40-32 | sąsiad_window=60, entry=2.4 | sąsiad | window=60, entry=2.4 | bazowy | t+1 | -24.7% | 33.5% | -0.85 |
| P40-32 | sąsiad_window=48, entry=2.0 | sąsiad | window=48, entry=2.0 | bazowy | t+1 | -21.0% | 27.5% | -0.79 |
| P40-32 | sąsiad_window=48, entry=1.6 | sąsiad | window=48, entry=1.6 | bazowy | t+1 | -26.0% | 32.8% | -1.01 |
| P40-32 | sąsiad_window=48, entry=2.4 | sąsiad | window=48, entry=2.4 | bazowy | t+1 | -20.2% | 27.0% | -0.77 |
| P40-32 | sąsiad_window=72, entry=2.0 | sąsiad | window=72, entry=2.0 | bazowy | t+1 | -11.1% | 43.2% | -0.02 |
| P40-32 | sąsiad_window=72, entry=1.6 | sąsiad | window=72, entry=1.6 | bazowy | t+1 | -18.5% | 49.3% | -0.10 |
| P40-32 | sąsiad_window=72, entry=2.4 | sąsiad | window=72, entry=2.4 | bazowy | t+1 | -9.5% | 42.2% | 0.00 |
| P40-35 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +6.5% | 8.8% | 0.38 |
| P40-35 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | +1.3% | 10.3% | 0.12 |
| P40-35 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | +0.9% | 12.4% | 0.10 |
| P40-35 | sąsiad_fast=9, slow=17 | sąsiad | fast=9, slow=17 | bazowy | t+1 | +3.6% | 9.6% | 0.24 |
| P40-35 | sąsiad_fast=9, slow=25 | sąsiad | fast=9, slow=25 | bazowy | t+1 | +5.4% | 10.7% | 0.33 |
| P40-35 | sąsiad_fast=7, slow=21 | sąsiad | fast=7, slow=21 | bazowy | t+1 | +1.8% | 10.8% | 0.15 |
| P40-35 | sąsiad_fast=7, slow=17 | sąsiad | fast=7, slow=17 | bazowy | t+1 | -5.1% | 15.1% | -0.24 |
| P40-35 | sąsiad_fast=7, slow=25 | sąsiad | fast=7, slow=25 | bazowy | t+1 | +8.1% | 9.8% | 0.46 |
| P40-35 | sąsiad_fast=11, slow=21 | sąsiad | fast=11, slow=21 | bazowy | t+1 | +3.1% | 12.4% | 0.21 |
| P40-35 | sąsiad_fast=11, slow=17 | sąsiad | fast=11, slow=17 | bazowy | t+1 | +4.9% | 10.5% | 0.30 |
| P40-35 | sąsiad_fast=11, slow=25 | sąsiad | fast=11, slow=25 | bazowy | t+1 | +5.2% | 12.1% | 0.32 |
| P40-36 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | +0.4% | 9.4% | 0.08 |
| P40-36 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -3.4% | 12.0% | -0.10 |
| P40-36 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -0.5% | 12.7% | 0.04 |
| P40-36 | sąsiad_atr_n=10, mult=2.4 | sąsiad | atr_n=10, mult=2.4 | bazowy | t+1 | -0.7% | 14.2% | 0.03 |
| P40-36 | sąsiad_atr_n=10, mult=3.6 | sąsiad | atr_n=10, mult=3.6 | bazowy | t+1 | -6.8% | 10.5% | -0.25 |
| P40-36 | sąsiad_atr_n=8, mult=3.0 | sąsiad | atr_n=8, mult=3.0 | bazowy | t+1 | +0.1% | 11.0% | 0.06 |
| P40-36 | sąsiad_atr_n=8, mult=2.4 | sąsiad | atr_n=8, mult=2.4 | bazowy | t+1 | +1.4% | 12.3% | 0.12 |
| P40-36 | sąsiad_atr_n=8, mult=3.6 | sąsiad | atr_n=8, mult=3.6 | bazowy | t+1 | -6.1% | 9.8% | -0.22 |
| P40-36 | sąsiad_atr_n=12, mult=3.0 | sąsiad | atr_n=12, mult=3.0 | bazowy | t+1 | -0.2% | 10.0% | 0.05 |
| P40-36 | sąsiad_atr_n=12, mult=2.4 | sąsiad | atr_n=12, mult=2.4 | bazowy | t+1 | -0.4% | 13.7% | 0.04 |
| P40-36 | sąsiad_atr_n=12, mult=3.6 | sąsiad | atr_n=12, mult=3.6 | bazowy | t+1 | -7.1% | 10.1% | -0.27 |
| P40-38 | główny_bazowy_t+1 | główny | główne | bazowy | t+1 | -2.9% | 7.7% | -0.20 |
| P40-38 | główny_stresowy_t+1 | główny | główne | stresowy | t+1 | -6.5% | 10.6% | -0.49 |
| P40-38 | główny_bazowy_t+2 | główny | główne | bazowy | t+2 | -5.2% | 9.7% | -0.37 |
| P40-38 | sąsiad_entry=20, exit_=8 | sąsiad | entry=20, exit_=8 | bazowy | t+1 | -0.7% | 7.2% | -0.03 |
| P40-38 | sąsiad_entry=20, exit_=12 | sąsiad | entry=20, exit_=12 | bazowy | t+1 | -4.6% | 8.7% | -0.31 |
| P40-38 | sąsiad_entry=16, exit_=10 | sąsiad | entry=16, exit_=10 | bazowy | t+1 | -3.9% | 8.3% | -0.26 |
| P40-38 | sąsiad_entry=16, exit_=8 | sąsiad | entry=16, exit_=8 | bazowy | t+1 | -1.8% | 7.5% | -0.10 |
| P40-38 | sąsiad_entry=16, exit_=12 | sąsiad | entry=16, exit_=12 | bazowy | t+1 | -4.3% | 9.0% | -0.27 |
| P40-38 | sąsiad_entry=24, exit_=10 | sąsiad | entry=24, exit_=10 | bazowy | t+1 | -1.2% | 6.6% | -0.06 |
| P40-38 | sąsiad_entry=24, exit_=8 | sąsiad | entry=24, exit_=8 | bazowy | t+1 | +1.6% | 6.0% | 0.16 |
| P40-38 | sąsiad_entry=24, exit_=12 | sąsiad | entry=24, exit_=12 | bazowy | t+1 | -2.9% | 7.6% | -0.18 |

## Przebiegi diagnostyczne

Bez werdyktu, na okresie oglądanym wcześniej. Liczba przebiegów: 6 (2026-11-18). Też są spojrzeniem na próbę, więc liczą się do ostrożności.

| Diagnoza | Strategia | Mnożnik finansowania | Zwrot | Obsunięcie | Sharpe |
|---|---|---|---|---|---|
| wpływ finansowania | H2 | 0.0 | +20.3% | 8.4% | 1.16 |
| wpływ finansowania | punkt_odniesienia | 0.0 | +23.3% | 8.9% | 1.15 |
| wpływ finansowania | H2 | 0.5 | +14.8% | 8.5% | 0.88 |
| wpływ finansowania | punkt_odniesienia | 0.5 | +17.0% | 9.1% | 0.87 |
| wpływ finansowania | H2 | 1.0 | +9.6% | 8.8% | 0.60 |
| wpływ finansowania | punkt_odniesienia | 1.0 | +10.5% | 9.5% | 0.57 |

## Przebiegi diagnostyczne pakietu 40

Poza werdyktem, na okresie oglądanym wcześniej. Liczba przebiegów: 158. Wycofany wynik też został obejrzany, więc liczy się do ostrożności.

| Data | Kto | Przebiegi | Opis | Źródło |
|---|---|---|---|---|
| 2026-11-26 | sesja AstralJet | 36 | Wersja 1 etapu 1 (wycofana): 12 strategii × 3 scenariusze, wykonanie na zamknięciu dnia sygnału, czyli z zaglądaniem w przyszłość. Wyniki zostały obejrzane. | commit 0f86861, research/pakiet40/reports/wynik_etap1.json |
| 2026-11-27 | koordynator | 8 | Rachunek kontrolny na kodzie wersji 1: nr 2, 8, 17 i 21, każda w dwóch trybach wykonania (zamknięcie t i otwarcie t+1), policzony przed lekturą reguł wersji 2. | zgłoszenie koordynatora z 27.11.2026; wyniki u koordynatora |
| 2026-11-27 | sesja AstralJet | 113 | Pierwsze przeliczenie wersji 2 przed poprawką danych (luka SP500.r 2011–2018 liczona jak jeden dzień) i przed poprawką wzorca kup i trzymaj. Te same 113 wariantów co w wyniku; werdykty i DSR od 2025 wyszły takie same. | REGULY_ETAP1.md, sekcja o poprawce danych; tego przeliczenia nie ma w Git, commit 230c641 ma wynik po poprawkach |
| 2026-11-27 | sesja AstralJet | 1 | Przebieg próbny paper RSI(2) na zamrożonej kopii danych od 01.01.2025 (2 500 USD, loty, bez hamulca): test drogi, nie nowy wynik. | research/pakiet40/PAPIER_RSI2.md |
