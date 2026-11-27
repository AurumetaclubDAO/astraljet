# Pakiet 40 strategii — etap 1: backtest D1 (reguły v2)

- Obliczono: 2026-11-27 20:24 UTC, `research/pakiet40/run_etap1.py`. Reguły: `REGULY_ETAP1.md` w wersji 2, zapisane i wypchnięte przed tym liczeniem.
- Wynik wersji 1 (26.11) jest wycofany: liczył wykonanie na zamknięciu dnia sygnału, czyli zaglądał w przyszłość.
- Status: obliczenie modelu offline, nie rekord RUN ani zgoda na handel. Widok modelu: wagi bez lota, bez dźwigni; między decyzjami pozycja trzyma stałą liczbę jednostek (jak `run_seria2`).
- Wykonanie bazowe: otwarcie t+1; opóźnienie: otwarcie t+2; zamknięcie t tylko informacyjnie.
- Werdykt: protokół v1, 6 z 6 na okresie od 01.01.2025 (oglądanym wielokrotnie). 11 prób; DSR przy 71 próbach oraz, jako wrażliwość, przy 83 (z 12 próbami wycofanej wersji 1).

## Wyniki

W komórce: zwrot łączny / roczny / Sharpe / największe obsunięcie (koszt bazowy, otwarcie t+1, o ile nie zaznaczono inaczej). Okres zaczyna się od pierwszej świecy ciągłych danych rynku.

| Nr | Strategia | Werdykt | DSR (N=71 / N=83) | Całość | 2009–2018 | 2019–2024 | od 2025 | Kup i trzymaj od 2025 | Stres od 2025 | Opóźnienie t+2 od 2025 | Śr. ekspozycja |
|---:|---|---|---:|---|---|---|---|---|---|---|---:|
| 2 | RSI(2) Connorsa | PASS w widoku modelu | 0.32 / 0.30 | +26.0% / +2.7% / 0.48 / 8.8% | +0.0% / +0.0% / 0.00 / 0.0% | +10.8% / +1.7% / 0.31 / 8.8% | +13.7% / +7.1% / 1.11 / 8.4% | +4.2% / +2.2% / 0.21 / 20.3% | +11.5% / +5.9% / 0.94 / 8.7% | +4.4% / +2.3% / 0.37 / 8.3% | 11% |
| 8 | IBS + dolne pasmo | FAIL (Sharpe ≥ 0,7) | 0.13 / 0.12 | +10.1% / +1.1% / 0.15 / 29.6% | -5.4% / -6.8% / -0.64 / 12.5% | +2.1% / +0.3% / 0.09 / 29.6% | +14.0% / +7.2% / 0.68 / 12.9% | +4.2% / +2.2% / 0.21 / 20.3% | +12.0% / +6.2% / 0.60 / 13.2% | +11.5% / +6.0% / 0.57 / 7.4% | 15% |
| 15 | Timing SMA200 | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; sąsiedzi dodatni) | 0.02 / 0.02 | +17.4% / +1.9% / 0.21 / 22.3% | +0.0% / +0.0% / 0.00 / 0.0% | +19.4% / +3.0% / 0.29 / 22.3% | -1.7% / -0.9% / -0.01 / 12.5% | +4.2% / +2.2% / 0.21 / 20.3% | -11.0% / -6.0% / -0.41 / 14.6% | -4.5% / -2.4% / -0.13 / 12.3% | 76% |
| 17 | Bollinger + SMA200 | FAIL (≥ 60% dodatnich kwartałów) | 0.17 / 0.16 | +14.0% / +1.5% / 0.19 / 32.1% | +0.0% / +0.0% / 0.00 / 0.0% | +2.7% / +0.4% / 0.10 / 32.1% | +11.0% / +5.7% / 0.76 / 7.8% | +4.2% / +2.2% / 0.21 / 20.3% | +8.8% / +4.6% / 0.62 / 8.0% | -3.0% / -1.6% / -0.17 / 10.0% | 12% |
| 21 | Przełom miesiąca | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.04 / 0.04 | +18.0% / +1.9% / 0.25 / 17.2% | +3.6% / +4.5% / 0.62 / 3.2% | +11.4% / +1.8% / 0.23 / 14.4% | +2.3% / +1.2% / 0.20 / 8.3% | +4.2% / +2.2% / 0.21 / 20.3% | -1.1% / -0.6% / -0.04 / 10.2% | -11.6% / -6.4% / -0.63 / 21.8% | 28% |
| 24 | Risk parity bez obligacji | PASS w widoku modelu, niewykonalny przy 2 500 USD | 0.17 / 0.16 | +8.7% / +1.0% / 0.15 / 20.6% | -8.2% / -10.3% / -1.74 / 10.9% | +5.7% / +0.9% / 0.15 / 20.6% | +11.9% / +6.2% / 0.75 / 10.5% | +9.7% / +5.1% / 0.42 / 17.0% | +5.6% / +2.9% / 0.38 / 11.9% | +11.8% / +6.1% / 0.74 / 10.3% | 97% |
| 31 | Golden cross 50/200 | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; obsunięcie ≤ 25%; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.00 / 0.00 | +121.3% / +8.7% / 0.47 / 41.5% | +3.8% / +2.3% / 0.22 / 24.6% | +203.1% / +20.3% / 0.82 / 41.5% | -29.7% / -17.1% / -0.85 / 34.9% | -22.4% / -12.6% / -0.32 / 34.7% | -35.4% / -20.7% / -1.04 / 40.1% | -31.2% / -18.1% / -0.91 / 36.4% | 55% |
| 32 | Pary XAU/XAG (z-score) | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; obsunięcie ≤ 25%; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.00 / 0.00 | -35.0% / -4.8% / -0.46 / 41.3% | -0.3% / -0.4% / -0.15 / 3.2% | -10.5% / -1.8% / -0.23 / 16.5% | -27.2% / -15.5% / -0.91 / 34.2% | +17.7% / +9.1% / 0.42 / 59.2% | -29.4% / -16.9% / -1.01 / 35.5% | -24.8% / -14.1% / -0.86 / 32.6% | 42% |
| 35 | Przecięcie EMA 9/21 | FAIL (Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.03 / 0.03 | +440.6% / +9.3% / 0.80 / 28.5% | +38.9% / +3.0% / 0.39 / 25.4% | +265.3% / +24.1% / 1.34 / 28.5% | +6.5% / +3.4% / 0.38 / 8.8% | -13.3% / -7.3% / -0.29 / 26.2% | +1.3% / +0.7% / 0.12 / 10.3% | +0.9% / +0.5% / 0.10 / 12.4% | 48% |
| 36 | Supertrend + DEMA200 | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.01 / 0.01 | +440.1% / +19.3% / 1.03 / 28.4% | +0.0% / +0.0% / 0.00 / 0.0% | +437.8% / +32.4% / 1.35 / 28.4% | +0.4% / +0.2% / 0.08 / 9.4% | -22.4% / -12.6% / -0.32 / 34.7% | -3.4% / -1.8% / -0.10 / 12.0% | -0.5% / -0.3% / 0.04 / 12.7% | 34% |
| 38 | Turtle / Donchian 20/10 | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; ≥ 60% dodatnich kwartałów; sąsiedzi dodatni) | 0.01 / 0.01 | -3.4% / -0.4% / -0.02 / 23.5% | +0.6% / +0.8% / 0.22 / 4.0% | -1.1% / -0.2% / 0.01 / 19.6% | -2.9% / -1.6% / -0.20 / 7.7% | +2.5% / +1.3% / 0.17 / 31.4% | -6.5% / -3.5% / -0.49 / 10.6% | -5.2% / -2.8% / -0.37 / 9.7% | 71% |

## Wykonanie na zamknięciu dnia sygnału (tylko informacyjnie, optymistycznie)

| Nr | Strategia | Całość | od 2025 |
|---:|---|---|---|
| 2 | RSI(2) Connorsa | +32.8% / +3.3% / 0.58 / 8.8% | +16.5% / +8.5% / 1.29 / 8.4% |
| 8 | IBS + dolne pasmo | +14.5% / +1.6% / 0.19 / 29.8% | +14.5% / +7.5% / 0.70 / 12.9% |
| 17 | Bollinger + SMA200 | +16.7% / +1.8% / 0.21 / 31.8% | +11.6% / +6.0% / 0.79 / 7.8% |
| 21 | Przełom miesiąca | +20.6% / +2.2% / 0.28 / 17.4% | +2.4% / +1.3% / 0.21 / 8.5% |

## Sąsiedzi ±20% (kryterium 6, zwrot od 2025, koszt bazowy)

- 2 RSI(2) Connorsa: rsi_max=10/trend=160: +11.9%, rsi_max=10/trend=240: +12.3%, rsi_max=8/trend=200: +11.0%, rsi_max=8/trend=160: +11.0%, rsi_max=8/trend=240: +9.2%, rsi_max=12/trend=200: +11.5%, rsi_max=12/trend=160: +15.1%, rsi_max=12/trend=240: +13.7%
- 8 IBS + dolne pasmo: mult=2.5/ibs_max=0.24: +17.8%, mult=2.5/ibs_max=0.36: +15.6%, mult=2.0/ibs_max=0.3: +11.5%, mult=2.0/ibs_max=0.24: +12.3%, mult=2.0/ibs_max=0.36: +12.4%, mult=3.0/ibs_max=0.3: +20.1%, mult=3.0/ibs_max=0.24: +20.1%, mult=3.0/ibs_max=0.36: +21.8%
- 15 Timing SMA200: n=160: +1.7%, n=240: -5.9%
- 17 Bollinger + SMA200: period=20/width=1.6: +8.3%, period=20/width=2.4: +12.5%, period=16/width=2.0: +17.4%, period=16/width=1.6: +12.2%, period=16/width=2.4: +6.3%, period=24/width=2.0: +4.9%, period=24/width=1.6: +3.1%, period=24/width=2.4: +7.5%
- 21 Przełom miesiąca: before_end=4/after_start=2: -1.4%, before_end=4/after_start=4: -15.2%, before_end=3/after_start=3: +6.5%, before_end=3/after_start=2: +2.7%, before_end=3/after_start=4: -11.6%, before_end=5/after_start=3: +2.6%, before_end=5/after_start=2: -1.0%, before_end=5/after_start=4: -14.9%
- 24 Risk parity bez obligacji: window=48: +12.3%, window=72: +11.5%
- 31 Golden cross 50/200: fast=50/slow=160: -34.3%, fast=50/slow=240: -22.3%, fast=40/slow=200: -25.1%, fast=40/slow=160: -30.6%, fast=40/slow=240: -17.9%, fast=60/slow=200: -28.2%, fast=60/slow=160: -21.8%, fast=60/slow=240: -16.9%
- 32 Pary XAU/XAG (z-score): window=60/entry=1.6: -34.5%, window=60/entry=2.4: -24.7%, window=48/entry=2.0: -21.0%, window=48/entry=1.6: -26.0%, window=48/entry=2.4: -20.2%, window=72/entry=2.0: -11.1%, window=72/entry=1.6: -18.5%, window=72/entry=2.4: -9.5%
- 35 Przecięcie EMA 9/21: fast=9/slow=17: +3.6%, fast=9/slow=25: +5.4%, fast=7/slow=21: +1.8%, fast=7/slow=17: -5.1%, fast=7/slow=25: +8.1%, fast=11/slow=21: +3.1%, fast=11/slow=17: +4.9%, fast=11/slow=25: +5.2%
- 36 Supertrend + DEMA200: atr_n=10/mult=2.4: -0.7%, atr_n=10/mult=3.6: -6.8%, atr_n=8/mult=3.0: +0.1%, atr_n=8/mult=2.4: +1.4%, atr_n=8/mult=3.6: -6.1%, atr_n=12/mult=3.0: -0.2%, atr_n=12/mult=2.4: -0.4%, atr_n=12/mult=3.6: -7.1%
- 38 Turtle / Donchian 20/10: entry=20/exit_=8: -0.7%, entry=20/exit_=12: -4.6%, entry=16/exit_=10: -3.9%, entry=16/exit_=8: -1.8%, entry=16/exit_=12: -4.3%, entry=24/exit_=10: -1.2%, entry=24/exit_=8: +1.6%, entry=24/exit_=12: -2.9%

## Wykonalność przy 2 500 USD (najmniejszy lot przy ostatniej cenie)

| Nr | Rynek | Najmniejszy lot [USD] | Największy budżet rynku [USD] | Wykonalne |
|---:|---|---:|---:|---|
| 2 | SP500.r | 717 | 2500 | tak |
| 8 | SP500.r | 717 | 2500 | tak |
| 15 | SP500.r | 717 | 2500 | tak |
| 17 | SP500.r | 717 | 2500 | tak |
| 21 | SP500.r | 717 | 2500 | tak |
| 24 | SP500.r | 717 | 826 | tak |
| 24 | XAUUSD+ | 3625 | 925 | NIE |
| 24 | USOUSD | 844 | 351 | NIE |
| 24 | EURUSD+ | 1097 | 1551 | tak |
| 31 | SP500.r | 717 | 1250 | tak |
| 31 | BTCUSD | 615 | 1250 | tak |
| 32 | XAUUSD+ | 3625 | 1250 | NIE |
| 32 | XAGUSD | 2145 | 1250 | NIE |
| 35 | SP500.r | 717 | 833 | tak |
| 35 | BTCUSD | 615 | 833 | tak |
| 35 | EURUSD+ | 1097 | 833 | NIE |
| 36 | SP500.r | 717 | 1250 | tak |
| 36 | BTCUSD | 615 | 1250 | tak |
| 38 | SP500.r | 717 | 374 | NIE |
| 38 | XAUUSD+ | 3625 | 416 | NIE |
| 38 | XAGUSD | 2145 | 277 | NIE |
| 38 | USOUSD | 844 | 171 | NIE |
| 38 | EURUSD+ | 1097 | 813 | NIE |
| 38 | GBPUSD+ | 1309 | 665 | NIE |
| 38 | AUDUSD+ | 666 | 602 | NIE |
| 38 | BTCUSD | 615 | 139 | NIE |

## 7. DCA BTC vs jednorazowo (bez werdyktu, poza rejestrem)

- Okres 2017-05-02 – 2026-11-19, 100 USD co tydzień: wpłacono 49900 USD; DCA 236164 USD, jednorazowo 2153466 USD (największe obsunięcie po drodze 83%).

## Czego ten wynik nie mówi

- Od 2025 to niecałe dwa lata; okres był oglądany przy wcześniejszych hipotezach.
- Świece D1 są w czasie serwera brokera: IBS (nr 8) i przełom miesiąca (nr 21) to przybliżenie wersji ze źródła.
- SP500.r zastępuje SPY/QQQ; nr 14 (overnight drift) jest w etapie 2.
- Dane: każdy rynek liczony od ostatniej przerwy w świecach dłuższej niż 10 dni (jak `run_seria2`). SP500.r ma lukę 30.04.2011–15.03.2018, więc SP500.r, XAUUSD+, XAGUSD i USOUSD zaczynają się w 03.2018, BTCUSD w 05.2017, Forex w 11.2007. Kolumna 2009–2018 dla tych rynków to w praktyce tylko 2018. Poprawkę dodano po pierwszym przeliczeniu wersji 2, gdy luka dawała ujemny kapitał w scenariuszu stresowym; werdykty i DSR (liczone od 2025) się nie zmieniły.
- Finansowanie liczone z dzisiejszych swapów dla całej historii, także dla lat niskich stóp. Płacone jest z gotówki, więc przy długim trzymaniu bez nowej decyzji waga pozycji rośnie ponad 1 (jak na rachunku CFD).
- „Kup i trzymaj” wchodzi na początku każdego okresu osobno. W pierwszym przeliczeniu wersji 2 wchodził w 2018 i do 2025 miał już wagę około 1,6 od zapłaconego finansowania, co zawyżało jego obsunięcie i ułatwiało kryterium 3 (zysk do obsunięcia lepszy niż kup i trzymaj).
- Protokół v1 mówi o 8 sąsiadach. Strategie z jednym parametrem mają ich mniej: nr 15 (2), nr 24 (2). Sprawdzenie odporności (kryterium 6) jest dla nich słabsze.
- Nr 24: PASS tylko w widoku modelu. Sharpe 0.75 przy progu 0,70, w stresie 0.38. Przy 2 500 USD nie da się go złożyć w lotach, więc nie idzie na papier.
- DSR: rozrzut Sharpe'a liczony z 11 prób tego etapu (Sharpe'ów dziennych z wcześniejszych 60 prób nie mamy w jednym zbiorze).
