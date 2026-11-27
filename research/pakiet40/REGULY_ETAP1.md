# Pakiet 40 strategii — etap 1: reguły zapisane przed liczeniem

Wersja 2 z 27.11.2026, zapisana przed ponownym liczeniem. Wersja 1 z 26.11.2026 (historia w Git) liczyła
wykonanie „na zamknięciu dnia sygnału”. To zaglądanie w przyszłość: sygnał z zamknięcia t jest znany dopiero
po zamknięciu, a dzienny przebieg rusza o 23:45. Wynik wersji 1 (dwa PASS) jest wycofany.

Polecenie Karola (26.11): „Odpal natychmiast backtesting, zaczynając od dwudziestu sześciu strategii łatwych
do przetestowania na danych historycznych. Pipeline: backtesting, potem demo.” Źródło listy: tabela
„40 strategii tradingowych z Reddita i X” (stan na 26.11.2026); 26 ma przydatność do backtestu „Wysoka”.
Etap 1 obejmuje te, które da się policzyć na naszych świecach D1 z MT5: **11 strategii = 11 prób** w rejestrze
(DCA BTC poza rejestrem).

Status wyniku: obliczenie modelu offline. Nie jest rekordem RUN ani zgodą na handel. Parametry są wzięte
z opisów w źródłach i nie zmieniają się po wyniku.

## Dane i rachunek

- Świece D1 z kopii zamrożonej `research/daily-data/data/uniwersum_seria2_2026-11-20/` (SHA-256 w wyniku).
  Świeca D1 jest liczona w czasie serwera brokera (GMT+2/+3), nie w godzinach sesji giełdowej.
- Odpowiednik SPY/QQQ z długą historią: `SP500.r` (CFD na indeks, notowany prawie całą dobę, od 09.2009).
- Widok modelu: waga jako ułamek kapitału, bez lota, bez dźwigni (suma |wag| ≤ 1). Między decyzjami pozycja
  trzyma stałą liczbę jednostek (waga dryfuje z ceną), tak jak w `run_seria2.simulate_account`; transakcja
  i jej koszt są tylko przy zmianie decyzji.
- **Wykonanie bazowe: otwarcie dnia t+1** po sygnale z zamknięcia t. Wariant z opóźnieniem: otwarcie t+2.
  Wykonanie na zamknięciu t jest pokazane tylko informacyjnie jako wynik optymistyczny i nie wchodzi do werdyktu.
- Koszty: spread (mediana z pomiaru na tickach, inaczej z danych świec), bazowy = połowa spreadu + 1 pb na stronę,
  stresowy = pełny spread + 2 pb; prowizja: Forex i metale 3 USD za stronę od pełnego lota (stresowo × 1,5);
  indeksy, ropa i krypto 0; finansowanie według swapów brokera (bazowo; stresowo × 1,5 + 1 pp rocznie),
  od wartości pozycji na zamknięciu, za dni kalendarzowe — jak w `run_seria2`.
- Zgodność rachunku sprawdzona testem z `run_seria2.simulate_account` (hipoteza BENCH, kapitał 1e7).
- Okresy w raporcie: całość, 2009–2018, 2019–2024 i od 2025 (ten ostatni oglądany wielokrotnie).

## Strategie

| Nr | Strategia | Rynek | Reguła (parametry główne) | Sąsiedzi ±20% (kryterium 6) |
|---:|---|---|---|---|
| 2 | RSI(2) Connorsa | SP500.r | długa, gdy zamknięcie > SMA200 i RSI(2) < 10; wyjście, gdy zamknięcie > SMA5 | próg RSI {8, 10, 12} × SMA {160, 200, 240} |
| 8 | IBS + dolne pasmo | SP500.r | pasmo = maksimum z 10 dni − 2,5 × średni zakres z 25 dni; długa, gdy zamknięcie < pasmo i IBS < 0,3; wyjście, gdy zamknięcie > wczorajsze maksimum. IBS liczony ze świecy w czasie serwera: przybliżenie wersji ze źródła | mnożnik {2,0; 2,5; 3,0} × próg IBS {0,24; 0,30; 0,36} |
| 15 | Timing SMA200 | SP500.r | długa, gdy zamknięcie > SMA200, inaczej gotówka | SMA {160, 240} |
| 17 | Bollinger + SMA200 | SP500.r | długa, gdy zamknięcie < dolne pasmo BB(20; 2) i > SMA200; wyjście, gdy zamknięcie > SMA20 | okres {16, 20, 24} × szerokość {1,6; 2; 2,4} |
| 21 | Przełom miesiąca | SP500.r | długa przez ostatnie 4 sesje miesiąca i pierwsze 3 sesje nowego (sesje z kalendarza pon–pt, świece w czasie serwera: przybliżenie) | sesje przed końcem {3, 4, 5} × po początku {2, 3, 4} |
| 24 | Risk parity bez obligacji | SP500.r, XAUUSD+, USOUSD, EURUSD+ | waga 1/zmienność z 60 dni, tylko długie, suma 1, rebalans miesięczny. TLT ma w kopii tylko 142 świece, więc obligacji nie dodajemy | okno {48, 72} |
| 31 | Golden cross 50/200 | SP500.r, BTCUSD (po równo) | długa, gdy SMA50 > SMA200 | szybka {40, 50, 60} × wolna {160, 200, 240} |
| 32 | Pary XAU/XAG | XAUUSD+, XAGUSD | beta z regresji 60 dni, z-score 60 dni; wejście |z| > 2, wyjście |z| < 0,5; po 0,5 kapitału na nogę | okno {48, 60, 72} × wejście {1,6; 2; 2,4} |
| 35 | Przecięcie EMA 9/21 | SP500.r, BTCUSD (długie), EURUSD+ (obie strony), po równo | długa (krótka), gdy EMA9 > (<) EMA21 | szybka {7, 9, 11} × wolna {17, 21, 25} |
| 36 | Supertrend + DEMA200 | SP500.r, BTCUSD (po równo) | długa, gdy Supertrend(10; 3) wzrostowy i zamknięcie > DEMA200 | ATR {8, 10, 12} × mnożnik {2,4; 3; 3,6} |
| 38 | Turtle / Donchian 20/10 | SP500.r, XAUUSD+, XAGUSD, USOUSD, EURUSD+, GBPUSD+, AUDUSD+, BTCUSD | wejście na wybiciu 20-dniowego maksimum (minimum), wyjście na 10-dniowym przeciwnym; wielkość 1/zmienność ustalana przy wejściu, suma ≤ 1 | wejście {16, 20, 24} × wyjście {8, 10, 12} |
| 7 | DCA BTC vs jednorazowo | BTCUSD | 100 USD co tydzień vs ta sama kwota na początku (bez werdyktu, poza rejestrem) | — |

Nr 14 (overnight drift) przechodzi do etapu 2: świece D1 `SP500.r` są w czasie serwera, więc przejście od
zamknięcia do otwarcia to dzienna przerwa w notowaniach CFD, a nie noc giełdowa. Etap 2 policzy go na świecach
H1 lub M5 od 16:00 do 09:30 czasu nowojorskiego.

## Kryteria

Protokół v1 bez zmian: 6 z 6 na okresie od 01.01.2025, wariant główny = wykonanie na otwarciu t+1, koszt
bazowy. Kryterium 6: wszyscy sąsiedzi z tabeli mają dodatni zwrot netto (koszt bazowy, od 2025).
Obok werdyktu: Deflated Sharpe Ratio przy liczbie prób 60 + 11 = 71 (rozrzut Sharpe'a z prób tego etapu).
Najwyżej papier; o DEMO decyduje Karol dla konkretnej strategii.

## Poprawka danych po pierwszym przeliczeniu wersji 2 (27.11.2026)

SP500.r ma w kopii lukę od 30.04.2011 do 15.03.2018. Pierwsze przeliczenie wersji 2 traktowało ją jak jeden
dzień: skok ceny o 102% i finansowanie za 2513 dni naraz, co w scenariuszu stresowym dało ujemny kapitał.
Każdy rynek liczymy więc od ostatniej przerwy w świecach dłuższej niż 10 dni (`MAX_GAP_DAYS` z `run_seria2`).
Druga poprawka dotyczy wzorca „kup i trzymaj” (kryterium 3: zysk do obsunięcia): wchodzi teraz na początku każdego okresu.
Wcześniej wchodził w 2018, płacił finansowanie z gotówki i od 2025 miał wagę około 1,6, co zawyżało jego
obsunięcie i ułatwiało kryterium 3. Strategie, parametry i progi kryteriów są bez zmian.

## Poza etapem 1

- Etap 2 (świece H1/M5/M1 z terminala danych): 5 ORB, 14 overnight drift, 19 VWAP fade, 33 grid bot,
  39 London breakout.
- Etap 3 (dane spoza MT5, wymagają zgody na pobranie): 1 momentum akcji, 3 HFEA, 11 9Sig, 12 covered calls,
  23 krzywa VIX, 28 rotacja sektorowa, 29 funding rate, 30 GEM, 34 PEAD.
