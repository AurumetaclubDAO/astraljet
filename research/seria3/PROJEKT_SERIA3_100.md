# Seria 3: sito 100 strategii w jedną noc — projekt badania

Data: 26.11.2026. Autor: Claude (wykonawca). **Status: PROJEKT. Czeka na uzgodnienie z koordynatorem
i akceptację Karola.** Do akceptacji nic nie jest liczone na danych rynkowych.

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
| Walidacja | 01.01.2023 – 31.12.2024 | werdykt kandydatów, raz, bez poprawek |
| Oglądany | od 01.01.2025 | tylko w raporcie; ten okres widzieliśmy już wiele razy |
| Papier | od dnia akceptacji | jedyny niezależny sprawdzian |

Okres 2023–2024 był częścią strojenia H2 i H3 (24 warianty), więc nie jest zupełnie świeży. Raport napisze to wprost.

## 4. Wspólne zasady wszystkich strategii

- Kapitał 2 500 USD, łączna ekspozycja G ≤ 1 (bez dźwigni), najwyżej 50% kapitału na rynek.
- Wielkość pozycji: `astraljet.lab.position_sizing`, w lotach, zaokrąglenie w dół.
- Wykonanie na otwarciu następnej świecy po decyzji. Warianty z opóźnieniem o jedną świecę są raportowane.
- Koszty jak w serii 2: bazowy (połowa spreadu + 1 pb na stronę, finansowanie z danych brokera)
  i stresowy (pełny spread + 2 pb, finansowanie × 1,5 + 1 pp). Spread z pomiaru na tickach tam, gdzie jest.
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
2. **Wszystkie 100 w raporcie i w rejestrze prób**, także przegrane, z liczbą prób łącznie (60 + 100 × warianty).
3. **Korekta za liczbę prób** na okresie wyboru:
   - *Deflated Sharpe Ratio* (Bailey, López de Prado) z liczbą prób równą wszystkim dotychczasowym wariantom
     plus 100; kandydat musi mieć DSR ≥ 0,95;
   - test *Reality Check* White'a (bootstrap stacjonarny, 10 000 losowań) dla najlepszej strategii względem
     punktu odniesienia, p < 0,05; bez tego żadna strategia nie przechodzi dalej;
   - kontrola odsetka fałszywych odkryć Benjaminiego-Hochberga na poziomie 10% dla listy kandydatów.
4. **Stabilność parametrów:** sąsiedzi w siatce tej samej rodziny (parametr o jeden krok w dół i w górę)
   też muszą mieć dodatni wynik po kosztach bazowych.
5. **Walidacja raz:** najwyżej 3 kandydatów, liczonych jeden raz na okresie 2023–2024 według kryteriów 1–6
   protokołu v1 (koszt stresowy dodatni, Sharpe ≥ 0,7, obsunięcie ≤ 25%, ≥ 60% dodatnich kwartałów,
   zysk do obsunięcia lepszy niż punkt odniesienia, sąsiedzi dodatni).
6. **Papier:** kandydat, który przejdzie walidację, idzie na papier jak seria 2 (codziennie, hamulec, porównanie
   z backtestem). O DEMO i LIVE decyduje wyłącznie Karol, po wynikach z papieru.

## 7. Zmiana protokołu

Protokół v1 dopuszcza najwyżej 12 wariantów na hipotezę. Seria 3 potrzebuje **protokołu v2**: 100 strategii
jako jedno sito, korekta z punktu 6.3 i podział czasu z punktu 3. Według protokołu zmianę zatwierdza tylko
Karol, przed pierwszym testem serii.

## 8. Wykonanie techniczne

- Uogólnienie silnika serii 2: strategia jako funkcja „historia → wagi docelowe” i częstotliwość rebalansu.
  Rachunek, koszty i wielkość pozycji bez zmian (test: dla H4 i H5 wynik identyczny z serią 2).
- Liczenie równoległe na rdzeniach SOLYG-OMEN; każda strategia × {bazowy, stresowy} × {bez opóźnienia, z opóźnieniem}.
- Testy na danych sztucznych przed jakimkolwiek przebiegiem na danych rynkowych: każda rodzina, korekty
  statystyczne na znanych przykładach, brak zaglądania w przyszłość.
- Wynik: `research/seria3/reports/` (ranking 100, DSR, p-wartości, kandydaci, sumy SHA-256 danych);
  dane poza Git; aktualizacja rejestru prób.
- Przebieg nocny ręcznie albo zadaniem — tylko na decyzję Karola.

## 9. Decyzje do podjęcia

| Kto | Co |
|---|---|
| Koordynator | uwagi do listy, koszyka B, podziału czasu i korekt; zgodność z protokołem i rejestrem |
| Karol | akceptacja protokołu v2 i tego projektu (lista 100, koszyk B, progi z punktu 6) |

Wynik to obliczenie modelu. Nie jest rekordem RUN ani zgodą na handel.
