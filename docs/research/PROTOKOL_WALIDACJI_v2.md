# Protokół walidacji strategii — wersja 2 (sito wielu strategii)

Data: 26.11.2026. **Status: PROJEKT. Obowiązuje dopiero po akceptacji Karola, przed pierwszym testem serii 3.**
Protokół v1 (`PROTOKOL_WALIDACJI.md`) zostaje bez zmian dla pojedynczych hipotez (najwyżej 12 wariantów).
Wersja 2 dotyczy badań, w których naraz sprawdzamy wiele strategii. Pierwsze użycie:
`research/seria3/PROJEKT_SERIA3_100.md`.

Status każdego wyniku: obliczenie modelu offline. Nie jest rekordem RUN ani zgodą na handel.

## Dlaczego osobny protokół

Przy wielu strategiach naraz najlepszy wynik jest prawie zawsze zawyżony: przy 100 próbach i 5% szans na
fałszywy sukces spodziewamy się około 5 „zwycięzców”, którzy niczego nie potrafią. Wersja 2 podnosi próg
zaliczenia wraz z liczbą prób i rozdziela wybór od sprawdzenia.

## Trzy etapy

### Etap 1. Sito (okres wyboru)

- Lista strategii, parametry, koszty, dane i progi zapisane i zaakceptowane przed liczeniem. Po wynikach nic
  się nie zmienia; poprawiona strategia to nowa próba.
- Każda strategia liczona w czterech scenariuszach: koszt bazowy i stresowy, bez opóźnienia i z opóźnieniem
  wykonania o jedną świecę. Do rankingu wchodzi scenariusz bazowy bez opóźnienia.
- Wszystkie strategie trafiają do raportu i do rejestru prób, także przegrane. Każda strategia to jedna próba;
  cztery scenariusze są w tabeli, ale nie liczą się jako osobne próby.
- Kandydat musi spełnić wszystkie warunki naraz:
  1. **Deflated Sharpe Ratio ≥ 0,95**, przy liczbie prób równej wszystkim strategiom sita plus wszystkim
     wcześniejszym wariantom w rejestrze;
  2. **Reality Check White'a: p < 0,05** dla najlepszej strategii względem punktu odniesienia (bootstrap
     stacjonarny, 10 000 losowań); gdy warunek nie jest spełniony, żadna strategia nie przechodzi dalej;
  3. **Benjamini-Hochberg na poziomie 10%** na p-wartościach z bootstrapu stacjonarnego dziennej nadwyżki zwrotu
     nad punktem odniesienia; Reality Check i p-wartości korzystają z tych samych losowań;
  4. **sąsiedzi dodatni**: strategie o jeden krok siatki w dół i w górę w tej samej rodzinie mają dodatni zwrot
     po kosztach bazowych; rodziny bez siatki nie mogą spełnić tego warunku.
- Najwyżej 3 kandydatów, wybieranych według Deflated Sharpe Ratio.

### Etap 2. Walidacja (raz)

- Każdy kandydat liczony jeden raz na okresie walidacji, bez żadnych zmian.
- Kryteria 1–6 z protokołu v1 (koszt stresowy dodatni, Sharpe ≥ 0,7, zysk do obsunięcia lepszy niż punkt
  odniesienia, obsunięcie ≤ 25%, ≥ 60% dodatnich kwartałów, sąsiedzi dodatni). PASS wymaga wszystkich.
- Gdy okres walidacji był wcześniej oglądany przy innych hipotezach, raport nazywa ją „walidacją słabą”.

### Etap 3. Papier

- Kandydat z PASS w etapie 2 idzie na papier na bieżących danych (świeżość, decyzja, wielkość pozycji, bramka,
  księga, hamulec, porównanie z backtestem), jak seria 2.
- To jedyny niezależny sprawdzian. O DEMO i LIVE decyduje wyłącznie Karol, na podstawie wyników papieru.

## Widok modelu i wykonalność

Gdy rynki sita mają najmniejsze pozycje za duże na dostępny kapitał, sito może być liczone w widoku modelu
(wagi ciągłe, bez lota) z pełnymi kosztami. Raport musi wtedy pokazać osobno wykonalność w lotach przy
rzeczywistym kapitale i napisać wprost, czy wynik da się zrealizować. Wybór widoku zatwierdza Karol.

## Czego ten protokół nie załatwia

- Okresy wcześniej oglądane nie stają się świeże przez zmianę protokołu.
- Przy krótkiej historii i dużej liczbie prób najbardziej prawdopodobny wynik sita to zero kandydatów.
- Koszty pochodzą z odczytów warunków brokera; spread i swap zmieniają się w czasie.

## Zmiany protokołu

Progi zmienia tylko Karol i tylko przed pierwszym testem danej serii. Każda zmiana dostaje nowy numer wersji.
Wyniki policzone według starej wersji zostają bez zmian.
