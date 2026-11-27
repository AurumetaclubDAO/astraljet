# Pakiet 40 strategii — etap 1: reguły zapisane przed liczeniem

Data: 26.11.2026. Polecenie Karola (26.11): „Odpal natychmiast backtesting, zaczynając od dwudziestu sześciu
strategii łatwych do przetestowania na danych historycznych. Pipeline: backtesting, potem demo.”
Źródło listy: tabela „40 strategii tradingowych z Reddita i X” (canvas Cursor, stan na 26.11.2026); 26 z nich ma
przydatność do backtestu „Wysoka”. Etap 1 obejmuje te, które da się policzyć na naszych danych D1 z MT5.

Status wyniku: obliczenie modelu offline. Nie jest rekordem RUN ani zgodą na handel. Reguł nie stroimy:
parametry są wzięte z opisów w źródłach (wartości „podręcznikowe”) i nie zmieniają się po wyniku.

## Dane i rachunek

- Świece D1 z kopii zamrożonej `research/daily-data/data/uniwersum_seria2_2026-11-20/` (sumy SHA-256 w wyniku).
- Odpowiednik SPY/QQQ z długą historią: `SP500.r` (CFD na indeks, od 09.2009). Krypto: `BTCUSD`, `ETHUSD`.
- Widok modelu: waga jako ułamek kapitału, bez zaokrąglania do lota, bez dźwigni (suma |wag| ≤ 1).
  Wykonalność przy 2 500 USD (najmniejszy lot) jest podana osobno.
- Decyzja z danych do zamknięcia dnia t. Wykonanie na zamknięciu t albo na otwarciu t+1 — według reguły.
  Wariant z opóźnieniem: wykonanie o jedną świecę później.
- Koszty: spread (mediana z pomiaru na tickach, inaczej z danych świec), bazowy = połowa spreadu + 1 pb na stronę,
  stresowy = pełny spread + 2 pb; prowizja: Forex i metale 3 USD za stronę od pełnego lota, ETF-y 6 USD za
  transakcję (tu: nieużywane), indeksy, ropa i krypto 0; finansowanie pozycji trzymanej przez noc według swapów
  brokera (bazowo; stresowo × 1,5 + 1 pp rocznie), naliczane za dni kalendarzowe.
- Okresy w raporcie: całość, 2009–2018, 2019–2024 i od 2025 (ten ostatni oglądany wielokrotnie).

## Strategie (numery z tabeli)

| Nr | Strategia | Rynek | Reguła | Wykonanie |
|---:|---|---|---|---|
| 2 | RSI(2) Connorsa | SP500.r | długa, gdy zamknięcie > SMA200 i RSI(2) < 10; wyjście, gdy zamknięcie > SMA5 | zamknięcie |
| 8 | IBS + dolne pasmo | SP500.r | pasmo = najwyższe maksimum z 10 dni − 2,5 × średni zakres (max−min) z 25 dni; długa, gdy zamknięcie < pasmo i IBS < 0,3; wyjście, gdy zamknięcie > wczorajsze maksimum | zamknięcie |
| 14 | Overnight drift | SP500.r | długa od zamknięcia do otwarcia następnego dnia, codziennie | zamknięcie → otwarcie |
| 15 | Timing SMA200 | SP500.r | długa, gdy zamknięcie > SMA200, inaczej gotówka | otwarcie |
| 17 | Bollinger + SMA200 | SP500.r | długa, gdy zamknięcie < dolne pasmo BB(20; 2) i zamknięcie > SMA200; wyjście, gdy zamknięcie > SMA20 | zamknięcie |
| 21 | Przełom miesiąca | SP500.r | długa od zamknięcia 4. sesji przed końcem miesiąca do zamknięcia 3. sesji nowego miesiąca | zamknięcie |
| 24 | Risk parity (częściowo) | SP500.r, XAUUSD+, USOUSD, EURUSD+ | waga 1/zmienność z 60 dni, tylko długie, suma 1, rebalans miesięczny; brak obligacji (brak danych) | otwarcie |
| 31 | Golden cross | SP500.r, BTCUSD | długa, gdy SMA50 > SMA200 | otwarcie |
| 32 | Pary (kointegracja) | XAUUSD+ / XAGUSD | spread log-cen z betą z regresji 60 dni; z-score 60 dni; wejście |z| > 2 (krótka droższa noga, długa tańsza), wyjście |z| < 0,5; po 0,5 kapitału na nogę | otwarcie |
| 35 | Przecięcie EMA 9/21 | SP500.r, BTCUSD (długie); EURUSD+ (obie strony) | długa (krótka), gdy EMA9 > (<) EMA21 | otwarcie |
| 36 | Supertrend + DEMA200 | SP500.r, BTCUSD | długa, gdy Supertrend(10; 3) wzrostowy i zamknięcie > DEMA200 | otwarcie |
| 38 | Turtle / Donchian (system 1) | SP500.r, XAUUSD+, XAGUSD, USOUSD, EURUSD+, GBPUSD+, AUDUSD+, BTCUSD | wejście na wybiciu 20-dniowego maksimum (minimum), wyjście na 10-dniowym przeciwnym; równe ryzyko 1/zmienność, suma ≤ 1 | otwarcie |
| 7 | DCA BTC vs jednorazowo | BTCUSD | stała kwota co tydzień przez cały okres vs ta sama kwota na początku; raport wartości końcowej i obsunięć (nie jest strategią handlową, bez werdyktu) | zamknięcie |

Strategia z wieloma rynkami (31, 35, 36) to jedna próba z równym podziałem kapitału między rynki.

## Kryteria

Jak w protokole v1 (kryteria 1–5 na okresie od 01.01.2025 oraz ten sam zestaw na 2019–2024 informacyjnie);
kryterium 6 (sąsiedzi) nie dotyczy, bo parametry nie były strojone — sąsiedzi są liczeni informacyjnie
(parametry ±20%). Każda strategia to jedna próba w rejestrze. Przy 60 dotychczasowych wariantach i kolejnych
26 strategiach pojedynczy dobry wynik może być przypadkiem; dlatego wynik dopuszcza najwyżej do papieru,
a o DEMO decyduje Karol.

## Poza etapem 1

- Etap 2 (intraday, dane M1/M5 z terminala danych): 5 ORB, 19 VWAP fade, 33 grid bot, 39 London breakout.
- Etap 3 (dane spoza MT5, wymagają zgody na pobranie): 1 momentum akcji, 3 HFEA, 11 9Sig, 12 covered calls,
  23 krzywa VIX, 28 rotacja sektorowa (za krótka historia sektorów u brokera), 29 funding rate, 30 GEM, 34 PEAD.
