# Pakiet 40 strategii — etap 1: backtest D1

- Obliczono: 2026-11-26 19:49 UTC, `research/pakiet40/run_etap1.py`. Reguły: `REGULY_ETAP1.md` (zapisane przed liczeniem).
- Status: obliczenie modelu offline, nie rekord RUN ani zgoda na handel. Widok modelu (wagi ciągłe, bez lota, bez dźwigni).
- Koszty: spread, prowizja od lota (Forex i metale), finansowanie przez noc; scenariusz bazowy, stresowy i bazowy z opóźnieniem o świecę.
- Werdykt: kryteria 1–5 protokołu v1 na okresie od 01.01.2025 (oglądanym wielokrotnie). To 12 kolejnych prób; pojedynczy PASS może być przypadkiem i dopuszcza najwyżej do papieru.
- Dane: kopia `uniwersum_seria2_2026-11-20`, sumy SHA-256 w `wynik_etap1.json`.

## Wyniki (koszt bazowy)

Kolumny okresów: zwrot łączny | roczny | Sharpe | największe obsunięcie.

| Nr | Strategia | Rynki | Werdykt (od 2025) | Całość | 2009–2018 | 2019–2024 | od 2025 | Kup i trzymaj od 2025 | Stres od 2025 | Opóźnienie od 2025 | Śr. ekspozycja |
|---:|---|---|---|---|---|---|---|---|---|---|---:|
| 2 | RSI(2) Connorsa | SP500.r | PASS | +30.8% | +1.6% | 0.36 | 10.7% | -1.5% | -0.2% | -0.05 | 8.3% | +14.0% | +2.2% | 0.38 | 8.8% | +16.5% | +8.5% | 1.29 | 8.4% | +4.1% | +2.2% | 0.21 | 20.0% | +14.2% | +7.3% | 1.13 | 8.7% | +3.1% | +1.6% | 0.27 | 8.3% | 11% |
| 8 | IBS + dolne pasmo | SP500.r | PASS | +13.6% | +0.7% | 0.13 | 29.8% | -6.6% | -0.7% | -0.11 | 14.5% | +6.2% | +1.0% | 0.14 | 29.8% | +14.5% | +7.5% | 0.70 | 12.9% | +4.1% | +2.2% | 0.21 | 20.0% | +12.5% | +6.5% | 0.62 | 13.1% | +6.5% | +3.4% | 0.36 | 7.3% | 15% |
| 14 | Overnight drift | SP500.r | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; obsunięcie ≤ 25%; ≥ 60% dodatnich kwartałów) | -72.3% | -7.2% | -0.61 | 78.0% | +9.8% | +1.0% | 0.12 | 14.4% | -65.5% | -16.3% | -5.24 | 65.5% | -26.6% | -15.2% | -3.47 | 27.3% | +4.1% | +2.2% | 0.21 | 20.0% | -42.0% | -25.2% | -6.09 | 42.4% | -26.6% | -15.2% | -3.47 | 27.3% | 0% |
| 15 | Timing SMA200 | SP500.r | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj) | +71.1% | +3.2% | 0.28 | 23.3% | +44.3% | +4.0% | 0.31 | 12.2% | +19.2% | +3.0% | 0.30 | 21.4% | -0.5% | -0.3% | 0.04 | 11.6% | +4.1% | +2.2% | 0.21 | 20.0% | -8.7% | -4.7% | -0.33 | 12.4% | -3.4% | -1.8% | -0.09 | 11.2% | 75% |
| 17 | Bollinger + SMA200 | SP500.r | FAIL (≥ 60% dodatnich kwartałów) | +20.0% | +1.1% | 0.17 | 33.1% | +2.9% | +0.3% | 0.16 | 6.5% | +4.5% | +0.7% | 0.12 | 31.7% | +11.6% | +6.0% | 0.79 | 7.7% | +4.1% | +2.2% | 0.21 | 20.0% | +9.4% | +4.9% | 0.66 | 7.9% | -4.5% | -2.4% | -0.27 | 10.1% | 11% |
| 21 | Przełom miesiąca | SP500.r | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów) | +97.9% | +4.1% | 0.36 | 17.4% | +70.4% | +5.9% | 0.43 | 8.0% | +13.4% | +2.1% | 0.26 | 14.2% | +2.4% | +1.3% | 0.21 | 8.5% | +4.1% | +2.2% | 0.21 | 20.0% | -0.9% | -0.5% | -0.03 | 10.4% | -9.4% | -5.1% | -0.52 | 19.5% | 28% |
| 24 | Risk parity (bez obligacji) | SP500.r, XAUUSD+, USOUSD, EURUSD+ | FAIL (zysk/obsunięcie > kup i trzymaj) | +11.6% | +1.3% | 0.19 | 20.1% | -8.3% | -10.4% | -1.71 | 11.2% | +7.9% | +1.3% | 0.18 | 20.1% | +12.7% | +6.6% | 0.80 | 10.4% | +18.0% | +9.2% | 0.72 | 13.6% | +6.4% | +3.4% | 0.43 | 11.8% | +12.9% | +6.7% | 0.80 | 10.2% | 97% |
| 31 | Golden cross 50/200 | SP500.r, BTCUSD | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; obsunięcie ≤ 25%; ≥ 60% dodatnich kwartałów) | +168.6% | +5.9% | 0.40 | 40.2% | +23.2% | +2.3% | 0.26 | 15.7% | +204.3% | +20.4% | 0.84 | 40.2% | -28.4% | -16.2% | -0.85 | 33.5% | -19.6% | -10.9% | -0.30 | 32.1% | -32.8% | -19.0% | -1.03 | 37.5% | -29.8% | -17.2% | -0.91 | 34.9% | 51% |
| 32 | Pary XAU/XAG (z-score) | XAUUSD+, XAGUSD | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; obsunięcie ≤ 25%; ≥ 60% dodatnich kwartałów) | -29.1% | -3.9% | -0.39 | 36.7% | -0.4% | -0.5% | -0.18 | 3.2% | -10.7% | -1.9% | -0.23 | 17.0% | -20.3% | -11.4% | -0.76 | 28.9% | +28.7% | +14.4% | 0.56 | 52.3% | -22.6% | -12.7% | -0.87 | 30.2% | -17.7% | -9.9% | -0.66 | 27.5% | 41% |
| 35 | Przecięcie EMA 9/21 | SP500.r, BTCUSD, EURUSD+ | FAIL (Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów) | +528.3% | +10.1% | 0.83 | 28.5% | +63.2% | +4.5% | 0.50 | 15.9% | +261.5% | +23.9% | 1.34 | 28.5% | +6.5% | +3.4% | 0.38 | 8.8% | -11.6% | -6.3% | -0.27 | 24.3% | +1.4% | +0.7% | 0.12 | 10.3% | +0.8% | +0.4% | 0.09 | 12.4% | 51% |
| 36 | Supertrend + DEMA200 | SP500.r, BTCUSD | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; ≥ 60% dodatnich kwartałów) | +545.5% | +11.5% | 0.80 | 28.3% | +21.8% | +2.2% | 0.31 | 3.3% | +427.5% | +31.9% | 1.34 | 28.3% | +0.4% | +0.2% | 0.08 | 9.4% | -19.6% | -10.9% | -0.30 | 32.1% | -3.4% | -1.8% | -0.10 | 12.0% | -0.5% | -0.3% | 0.04 | 12.7% | 32% |
| 38 | Turtle / Donchian 20/10 | SP500.r, XAUUSD+, XAGUSD, USOUSD, EURUSD+, GBPUSD+, AUDUSD+, BTCUSD | FAIL (koszt stresowy > 0; Sharpe ≥ 0,7; zysk/obsunięcie > kup i trzymaj; ≥ 60% dodatnich kwartałów) | -12.0% | -1.5% | -0.20 | 22.8% | +0.1% | +0.2% | 0.06 | 4.4% | -9.9% | -1.7% | -0.22 | 19.1% | -2.5% | -1.3% | -0.19 | 7.4% | +10.8% | +5.6% | 0.45 | 18.8% | -6.1% | -3.3% | -0.53 | 10.4% | -4.3% | -2.3% | -0.35 | 9.1% | 71% |

## Wykonalność przy 2 500 USD (najmniejszy lot przy ostatniej cenie)

| Nr | Rynek | Najmniejszy lot [USD] | Budżet rękawu [USD] | Wykonalne |
|---:|---|---:|---:|---|
| 2 | SP500.r | 717 | 2500 | tak |
| 8 | SP500.r | 717 | 2500 | tak |
| 14 | SP500.r | 717 | 2500 | tak |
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
| 38 | SP500.r | 717 | 496 | NIE |
| 38 | XAUUSD+ | 3625 | 497 | NIE |
| 38 | XAGUSD | 2145 | 285 | NIE |
| 38 | USOUSD | 844 | 188 | NIE |
| 38 | EURUSD+ | 1097 | 815 | NIE |
| 38 | GBPUSD+ | 1309 | 726 | NIE |
| 38 | AUDUSD+ | 666 | 606 | NIE |
| 38 | BTCUSD | 615 | 145 | NIE |

## 7. DCA BTC vs jednorazowo (bez werdyktu)

- Okres 2017-05-02 – 2026-11-19, 100 USD co tydzień: wpłacono 49900 USD.
- DCA: wartość końcowa 236164 USD. Ta sama kwota jednorazowo na początku: 2153466 USD (największe obsunięcie po drodze 83%).
- To porównanie sposobu wejścia, nie strategia z przewagą; zależy głównie od tego, kiedy zaczynamy.

## Czego ten wynik nie mówi

- Od 2025 to niecałe dwa lata i 7–8 kwartałów; okres był oglądany przy wcześniejszych hipotezach.
- SP500.r zastępuje SPY/QQQ; wyniki na ETF-ach (prowizja 6 USD za transakcję) byłyby gorsze dla strategii z częstym handlem.
- Risk parity bez obligacji nie jest „All Weather” z tabeli.
- Strategie intraday i wymagające danych spoza MT5 są w etapach 2 i 3.
