# Seria 3: sito 100 strategii w jedną noc — projekt badania

Data: 26.11.2026, poprawki po uwagach koordynatora tego samego dnia. Autor: Claude (wykonawca).
**Status: PROJEKT. Czeka na rozstrzygnięcie punktu 0 przez Karola, potem na jego akceptację.**
Do akceptacji nic nie jest liczone na danych rynkowych.

## 0. Sprawa otwarta: przy 2 500 USD koszyk B jest prawie niewykonalny

Najmniejsze pozycje (z `UNIWERSUM_DANE_2500.md`): XAUUSD+ 3 625 USD, XAGUSD 2 145, GBPUSD+ 1 309,
EURUSD+ 1 097, USOUSD 844, SP500.r 717, AUDUSD+ 666, BTCUSD 615, ETHUSD 17. Przy limicie 50% kapitału
na rynek (1 250 USD) złota, srebra i GBPUSD+ nie da się trzymać wcale, a przy wagach odwrotnych do
zmienności prawie każdy przydział poza ETHUSD jest mniejszy od najmniejszego lota. Ranking w lotach byłby
w praktyce rankingiem odmian „ETH plus gotówka”. Pełny koszyk B staje się wykonalny dopiero przy kapitale
rzędu 90 000 USD. Dwie drogi, wybiera Karol (pyta go koordynator):

- **A. Sito w widoku modelu:** wagi ciągłe, bez zaokrąglania do lota, z pełnymi kosztami (spread, prowizja,
  finansowanie). Odpowiada na pytanie, czy w tych rodzinach jest przewaga. Raport mówi wprost, że przy
  2 500 USD taki wynik jest niewykonalny; wykonalność (kapitał albo inne instrumenty) to osobna decyzja.
- **B. Wstrzymanie serii 3** do decyzji o kierunku (kapitał albo instrumenty), otwartej od 21.11.

Dalsze punkty opisują wariant A; punkt 4 o lotach dotyczy go tylko jako informacji o wykonalności.

## 1. Po co i czego to nie da

Karol zapytał, jak przetestować 100 strategii w jedną noc. Policzenie 100 strategii na świecach dziennych
trwa szacunkowo kilkanaście minut do godziny. Problem jest gdzie indziej: przy 100 próbach kilka wyników
wyjdzie dobrze przypadkiem. W projekcie mamy już 60 uruchomionych wariantów (`research/REJESTR_PROB.md`),
a okres od 2025 r. oglądaliśmy kilkadziesiąt razy.

Dlatego seria 3 to **sito, nie dowód**. Jej wynikiem jest krótka lista kandydatów (najwyżej 3). Kandydat
dostaje się na papier i dopiero nowe dane z papieru decydują o czymkolwiek dalej. Żaden wynik serii 3
nie dopuszcza do DEMO ani do LIVE.

## 2. Dane

- Świece dzienne z odczytu tylko do odczytu, zamrożone przed liczeniem (kopia z sumami SHA-256 w pliku wyniku).
- **Koszyk B (główny), 9 rynków notowanych w USD z długą historią:** EURUSD+, GBPUSD+, AUDUSD+, SP500.r,
  USOUSD, XAUUSD+, XAGUSD, BTCUSD, ETHUSD. Wspólna historia od 18.03.2018. Silnik serii 2 liczy tylko rynki
  w USD; kontrakty oparte na futures (np. CL-OIL) są poza koszykiem, jak w serii 2.
- Koszyk A (pomocniczy): 11 rynków serii 2. Historia ETF-ów zaczyna się w 2022 r., więc wyniki na A są
  tylko informacją, bez werdyktu.

## 3. Podział czasu

| Okres | Daty (koszyk B) | Do czego |
|---|---|---|
| Rozgrzewka | 18.03.2018 – ok. 03.2019 | historia do pierwszych decyzji (do 252 świec) |
| Wybór | do 31.12.2022 | ranking i wybór kandydatów |
| Walidacja słaba | 01.01.2023 – 31.12.2024 | werdykt kandydatów, raz, bez poprawek |
| Oglądany | od 01.01.2025 | tylko w raporcie; ten okres widzieliśmy już wiele razy |
| Papier | od dnia akceptacji | jedyny niezależny sprawdzian |

Okres 2023–2024 nie jest świeży: był częścią strojenia H2 i H3 i okresem przed próbą serii 2. Dlatego raport
nazywa go „walidacją słabą”. Jedynym niezależnym sprawdzianem jest papier.

**Najbardziej prawdopodobny wynik to zero kandydatów.** Przy 160 próbach (60 dotychczasowych + 100) i około
4 latach okresu wyboru próg Deflated Sharpe ≥ 0,95 wymaga rocznego Sharpe'a rzędu 1,5 lub więcej. Żadna
dotychczasowa hipoteza nie zbliżyła się do tego poziomu. Karol powinien to wiedzieć przed akceptacją.

## 4. Wspólne zasady wszystkich strategii

- Łączna ekspozycja G ≤ 1 (bez dźwigni), najwyżej 50% kapitału na rynek.
- Ranking (wariant A z punktu 0): widok modelu, wagi ciągłe bez zaokrąglania do lota.
- Osobna tabela wykonalności: te same wagi przeliczone na loty przy 2 500 USD
  (`astraljet.lab.position_sizing`, zaokrąglenie w dół) — ile rynków i jaka część wagi da się w ogóle otworzyć.
- Wykonanie na otwarciu następnej świecy po decyzji. Warianty z opóźnieniem o jedną świecę są raportowane.
- Koszty jak w serii 2: bazowy (połowa spreadu + 1 pb na stronę, finansowanie z danych brokera)
  i stresowy (pełny spread + 2 pb, finansowanie × 1,5 + 1 pp). Spread z pomiaru na tickach tam, gdzie jest.
- Prowizja według tabeli brokera (rachunek RAW ECN): Forex i metale szlachetne 6 USD za lot w obie strony,
  czyli 3 USD za stronę **od pełnego lota** (proporcjonalnie do wolumenu); ETF-y 6 USD za stronę transakcji;
  indeksy, ropa i krypto 0. Silnik liczy prowizję od lota, nie tylko stałą kwotę za transakcję.
- Waga w obrębie wybranych rynków: odwrotność zmienności z 60 dni, chyba że rodzina mówi inaczej.
- Rebalans miesięczny, chyba że rodzina mówi inaczej.

## 5. Lista 100 strategii

| Rodzina | Reguła | Siatka parametrów | Liczba |
|---|---|---|---:|
| F1 trend czasowy | znak zwrotu z L świec | L ∈ {21, 63, 126, 189, 252} × strona {tylko długie, obie} × rebalans {miesięczny, tygodniowy} | 20 |
| F2 przecięcie średnich | szybka nad wolną = długa (pod = krótka lub gotówka) | {10/50, 20/100, 50/150, 50/200, 100/200} × strona {tylko długie, obie} | 10 |
| F3 wybicie z kanału | wejście na N-dniowym maksimum (minimum), wyjście na N/2-dniowym przeciwnym, decyzja tygodniowa | N ∈ {20, 55, 100, 150, 250} × strona {tylko długie, obie} | 10 |
| F4 momentum przekrojowe | k najlepszych rynków z L świec | L ∈ {63, 126, 252} × k ∈ {2, 3, 4} × pominięcie ostatnich 21 świec {nie, tak} | 18 |
| F5 podwójne momentum | k najlepszych, tylko gdy ich zwrot > 0, inaczej gotówka | L ∈ {126, 252} × k ∈ {2, 3} | 4 |
| F6 trend z filtrem reżimu | F1 (tylko długie), tylko gdy SP500.r nad średnią M | M ∈ {100, 150, 200} × L ∈ {126, 252} | 6 |
| F7 niska zmienność | k rynków o najniższej zmienności z V dni, tylko długie | V ∈ {60, 120} × k ∈ {3, 4, 5} | 6 |
| F8 parytet ryzyka | wszystkie rynki, waga 1/zmienność, tylko długie, bez sygnału | V ∈ {20, 60, 120} × rebalans {miesięczny, kwartalny} | 6 |
| F9 celowana zmienność | F8 (V = 60) skalowany do zmienności portfela σ, nadal G ≤ 1 | σ ∈ {5%, 8%, 10%, 12%} | 4 |
| F10 odwrócenie krótkie | k najsłabszych z ostatnich D świec, tylko długie, rebalans tygodniowy | D ∈ {5, 21} × k ∈ {2, 3} | 4 |
| F11 sezonowość | koniec i początek miesiąca (4 dni przed, 3 po); „listopad–kwiecień” | 2 reguły | 2 |
| F12 trend z wyjściem po stracie | F1 (L = 252); pozycja na zero po spadku o X% od jej szczytu, powrót przy następnej decyzji | X ∈ {5%, 10%} × strona {tylko długie, obie} | 4 |
| F13 bliskość rocznego maksimum | k rynków najbliżej maksimum z 252 świec, tylko długie | k ∈ {2, 3} | 2 |
| F14 kombinacje | równe połowy dwóch strategii: F1(252, obie)+F4(126, k3); F1(126, długie)+F8(60); F2(50/200, długie)+F7(60, k4); F4(252, k3)+F11(koniec miesiąca) | 4 pary | 4 |
| **Razem** | | | **100** |

Punkt odniesienia (kup i trzymaj koszyk, waga 1/zmienność) jest raportowany, ale nie liczy się do 100.

## 6. Jak wybieramy kandydatów (bezpieczniki)

1. **Lista i reguły zapisane przed liczeniem.** Ten plik, po akceptacji, ma status ZAAKCEPTOWANE. Po
   wynikach nic nie zmieniamy; poprawiona strategia to nowa próba w rejestrze.
2. **Wszystkie 100 w raporcie i w rejestrze prób**, także przegrane. Każda strategia to jedna próba
   w rejestrze, z czterema scenariuszami (koszt bazowy i stresowy, bez opóźnienia i z opóźnieniem) w tabeli.
3. **Korekta za liczbę prób** na okresie wyboru:
   - *Deflated Sharpe Ratio* (Bailey, López de Prado) przy liczbie prób 160 (100 strategii + 60 dotychczasowych
     wariantów); scenariusze kosztów i opóźnienia nie są osobnymi próbami; kandydat musi mieć DSR ≥ 0,95;
   - p-wartość każdej strategii z bootstrapu stacjonarnego (10 000 losowań, ten sam zestaw losowań dla
     wszystkich) dziennej nadwyżki zwrotu nad punktem odniesienia, koszt bazowy, bez opóźnienia;
   - test *Reality Check* White'a na tych samych losowaniach, dla najlepszej strategii, p < 0,05; bez tego
     żadna strategia nie przechodzi dalej;
   - kontrola odsetka fałszywych odkryć Benjaminiego-Hochberga na poziomie 10% na tych samych p-wartościach.
4. **Stabilność parametrów:** sąsiedzi w siatce tej samej rodziny (parametr o jeden krok w dół i w górę)
   też muszą mieć dodatni wynik po kosztach bazowych. Rodziny F11, F13 i F14 nie mają siatki, więc nie mogą
   spełnić tego warunku: są w rankingu i w rejestrze, ale nie mogą zostać kandydatami.
5. **Walidacja raz:** najwyżej 3 kandydatów, liczonych jeden raz na okresie 2023–2024 według kryteriów 1–6
   protokołu v1 (koszt stresowy dodatni, Sharpe ≥ 0,7, obsunięcie ≤ 25%, ≥ 60% dodatnich kwartałów,
   zysk do obsunięcia lepszy niż punkt odniesienia, sąsiedzi dodatni).
6. **Papier:** kandydat, który przejdzie walidację, idzie na papier jak seria 2 (codziennie, hamulec, porównanie
   z backtestem). O DEMO i LIVE decyduje wyłącznie Karol, po wynikach z papieru.

## 7. Zmiana protokołu

Protokół v1 dopuszcza najwyżej 12 wariantów na hipotezę i zostaje dla pojedynczych hipotez. Seria 3 potrzebuje
**protokołu v2** (projekt: `docs/research/PROTOKOL_WALIDACJI_v2.md`) z trzema etapami: sito z korektami,
walidacja raz według kryteriów 1–6 z v1, papier. Progi zapisane przed liczeniem; zmienia je tylko Karol
i tylko przed testem serii.

## 8. Wykonanie techniczne

- Uogólnienie silnika serii 2 robi koordynator w `run_seria2.py`: parametry `decide=` (strategia jako funkcja
  „historia → wagi docelowe”) i `rebalance=` (miesięcznie, tygodniowo, kwartalnie), widok modelu (wagi ciągłe),
  prowizja od lota. Test: H4 i H5 identyczne jak w serii 2. Prace ruszają dopiero po akceptacji Karola.
- Wykonawca pisze definicje 100 strategii, korekty statystyczne, raport i aktualizację rejestru.
- Liczenie równoległe na rdzeniach SOLYG-OMEN; każda strategia × {bazowy, stresowy} × {bez opóźnienia, z opóźnieniem}.
- Testy na danych sztucznych przed jakimkolwiek przebiegiem na danych rynkowych: każda rodzina, korekty
  statystyczne na znanych przykładach, brak zaglądania w przyszłość.
- Wynik: `research/seria3/reports/` (ranking 100, DSR, p-wartości, kandydaci, sumy SHA-256 danych);
  dane poza Git; aktualizacja rejestru prób.
- Przebieg nocny ręcznie albo zadaniem — tylko na decyzję Karola.

## 9. Decyzje do podjęcia

| Kto | Co |
|---|---|
| Karol | punkt 0: sito w widoku modelu albo wstrzymanie serii 3 (pyta koordynator) |
| Karol | potem akceptacja protokołu v2 i tego projektu (lista 100, koszyk B, progi z punktu 6) |
| Koordynator | uwagi z 26.11 wprowadzone; ostatni przegląd przed przedstawieniem Karolowi |

Wynik to obliczenie modelu. Nie jest rekordem RUN ani zgodą na handel.
