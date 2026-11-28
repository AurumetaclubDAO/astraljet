# Pakiet 40, nr 2: paper RSI(2) Connorsa na SP500.r

Status: PRZYJĘTE przez Karola 28.11.2026, paper działa od sesji 30.11.2026. Przegląd koordynatora zakończony
27.11.2026 (stan z commitów 37255cf i 074c0d4).

Decyzja Karola z 28.11.2026. Na pytanie „Startujemy papier RSI(2) z hamulcem obsunięcia 20% i oceną po co najmniej
3 miesiącach i 3 zamkniętych pozycjach, czy wolisz hamulec 15%?” Karol odpowiedział: „Hamulec 15%”.
Próg hamulca: 15% od szczytu. Pytanie było łączne, więc kryteria oceny z ostatniej sekcji sesja przyjmuje jako
zaakceptowane tą samą odpowiedzią (to interpretacja sesji; Karol może je zmienić osobno).

Decyzja Karola z 27.11.2026 po wyniku etapu 1 (reguły v2, commit 230c641): „Najpierw papier”.
Paper nie jest nowym testem statystycznym i nie zmienia werdyktu badania (PASS przy DSR 0,32, czyli bez
istotności). Sprawdza drogę: dane, sygnał, wielkość pozycji, bramkę wykonawcy, księgę, koszty i zgodność
z modelem. Nic nie idzie do brokera. O DEMO decyduje Karol osobno, po raporcie z paper.

## Strategia (bez zmian względem `REGULY_ETAP1.md`)

- Rynek `SP500.r`, tylko pozycja długa, waga 1 albo 0.
- Wejście, gdy zamknięcie > SMA200 i RSI(2) < 10; wyjście, gdy zamknięcie > SMA5. Kod: `strategie_etap1.rsi2_signal`,
  ten sam, którego używa backtest.
- Sygnał z zamknięcia świecy D1 dnia t (czas serwera), zlecenie na otwarciu następnej świecy, po cenie otwarcia
  z pliku D1.

## Rachunek paper

- Kapitał wirtualny 2 500 USD. Wielkość pozycji w lotach według specyfikacji brokera, w dół do kroku lota
  (`astraljet.lab.position_sizing`, limit sumy 1, limit jednego rynku 1, bo to strategia jednego rynku).
  Krok lota to 0,1 (około 717 USD przy obecnej cenie). Zaokrąglenie zawsze w dół, bez dźwigni: dziś to 0,3 lota,
  około 2 150 USD, a reszta kapitału zostaje w gotówce.
- Zlecenia wyłącznie przez `PaperExecutor`: środowisko `paper-pakiet40-rsi2`, mandat PAPER
  (`max_notional` i `max_gross_exposure` = 100% bieżącego kapitału, bez krótkiej pozycji). Limit nie jest niższy
  niż wartość trzymanej pozycji, żeby zamknięcie zawsze przeszło: koszt i finansowanie schodzą z gotówki,
  więc pozycja bywa warta odrobinę więcej niż kapitał. Sygnał to 0 albo 1, a zlecenie powstaje tylko przy zmianie
  celu, więc limit ponad kapitał działa wyłącznie przy zamknięciu pozycji.
  Klucz zlecenia = środowisko:dzień:rynek, więc ponowne uruchomienie nie wykona zlecenia drugi raz.
- Koszt bazowy jak w backteście: połowa spreadu (z pomiaru na tickach) + 1 pb na stronę, prowizja 0 (indeks),
  finansowanie według swapu z warunków brokera za dni kalendarzowe od wartości pozycji na zamknięciu.
- Hamulec obsunięcia `astraljet.lab.drawdown_brake`: próg to wymagany parametr, ustala go Karol.
  Obowiązuje 15% od szczytu (decyzja z 28.11.2026; w badaniu od 2025 największe obsunięcie to 8,4%). Po zadziałaniu sygnał jest ignorowany (waga 0) do zwolnienia przez Karola.
- Dzień t jest księgowany dopiero, gdy jest zakończony (data świecy wcześniejsza niż bieżący dzień serwera).
  Świeca bieżącego dnia jest pomijana. Dzień serwera skrypt liczy jako UTC+2 (stała `SERVER_OFFSET_H`).
  Od końca marca serwer chodzi w UTC+3: przebieg o 23:45 uzna wtedy świecę z tego dnia za niezakończoną
  i zaksięguje ją dzień później. Kierunek jest bezpieczny (świeca w trakcie nigdy nie jest brana za zakończoną,
  cena otwarcia i tak pochodzi z pliku), rośnie tylko opóźnienie raportu. Do poprawy przed końcem marca 2027:
  przesunięcie brane z czasu serwera zapisanego przy odczycie.
- Świeżość danych: ostatnia zakończona świeca SP500.r nie starsza niż 4 dni. Przy nieświeżych danych nic nie jest
  księgowane, a powód trafia do raportu.

## Codzienny przebieg

O 23:45 czasu polskiego jest 00:45 czasu serwera, czyli przerwa w notowaniach: świeca dnia t jest zamknięta,
a świecy t+1 jeszcze nie ma. Sygnał z dnia t jest więc zapisywany tego samego wieczoru, a transakcję po cenie
otwarcia świecy t+1 księguje następny przebieg.

Wrapper `scripts/paper_seria2_dzienny.py` (zadanie `AstraJet-Paper-Seria2`, pon–pt 23:45) dostaje dwa kroki
po krokach serii 2: odczyt D1 `SP500.r` z terminala danych do `research/daily-data/data/paper_pakiet40`
i krok `scripts/paper_pakiet40.py`. Samo zadanie Harmonogramu się nie zmienia. Błąd serii 2 nie blokuje kroków RSI(2)
i odwrotnie. Kroki RSI(2) działają dopiero po ręcznym starcie paper (istnieje plik stanu); próg hamulca wrapper
bierze z tego pliku. Stan i raport poza Git: `.runtime/paper-pakiet40/`.

Start (raz, ręcznie, po akceptacji reguł i decyzji o progu): odczyt D1 `SP500.r` do katalogu danych paper, potem
`scripts/paper_pakiet40.py --prog-hamulca <próg> --prog-decyzja "Karol, <data>" --start <dzień>`.

Start wykonany 28.11.2026 (sobota): próg 0,15, dzień startu 30.11.2026, czyli pierwsza sesja po decyzji.
Pierwszy sygnał powstaje z zamknięcia 30.11, pierwsza możliwa transakcja to otwarcie 01.12. Terminal danych był
tego dnia wyłączony, więc jednorazowy odczyt do założenia stanu poszedł z terminala głównego (tylko dane rynkowe,
świece do 27.11). Z tego odczytu nic nie zostało zaksięgowane. Codzienne odczyty robi wrapper z terminala danych
i za każdym razem zapisuje cały plik od nowa.

## Porównanie z modelem

Co miesiąc: zwrot paper obok zwrotu modelu `backtest_d1.simulate` na tych samych plikach, od dnia startu paper
(koszt bazowy, wagi bez lota). Różnica wynika z zaokrąglenia do lota i z gotówki poza pozycją: paper ma około 85%
ekspozycji modelu. Raport podaje iloraz paper/model, żeby było widać, czy różnica zostaje w tej skali.
Test sprawdza, że przy dużym kapitale (bez wpływu lota) paper i model dają ten sam wynik.

Przebieg próbny (27.11.2026, katalog tymczasowy, zamrożona kopia danych, start 01.01.2025, bez hamulca) sprawdził
tylko drogę na okresie już obejrzanym w badaniu: 488 dni, 44 zlecenia po 0,3–0,4 lota, zero odmów bramki,
paper +11,0% obok modelu +14,3% (pozycja to około 85% kapitału przez zaokrąglenie do lota). To nie jest nowy wynik.

## Czas trwania i ocena (przyjęte 28.11.2026 razem z progiem hamulca)

- Strategia jest w rynku przez około 11% dni, czyli kilka transakcji na kwartał. Paper sprawdzi wykonanie
  (sygnały, księgowania, koszty). Przewagi nie sprawdzi: na to próba będzie za krótka.
- Co najmniej 3 miesiące i co najmniej 3 zamknięte pozycje (w danych od 2018 było to około 8–12 wejść rocznie).
  Po spełnieniu obu warunków raport wraca do Karola z pytaniem o DEMO.
- Ocena drogi: zero rozbieżności między księgą a pozycją wykonawcy, zero pominiętych dni bez zapisanego powodu,
  zlecenia na otwarciu następnej świecy po każdej zmianie sygnału, zwrot paper zgodny z modelem po uwzględnieniu lota.
- Wynik idzie do Karola. DEMO tylko po jego decyzji dla tej strategii; komponent wysyłający zlecenia uruchamia Karol.
