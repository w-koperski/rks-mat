# Harmonogram klubu: przewodnik wolontariusza i operatora

Ten folder zawiera krótkotrwały skrypt synchronizujący dwa publiczne kalendarze Google z plikiem `/data/schedule.json`. Strona czyta tylko ten plik. Nikt na stronie nie łączy się z Google.

## Dla wolontariusza (jedna strona)

1. Otwórz w telefonie klubowy kalendarz **Treningi** lub **Turnieje**. Korzystaj z konta z prawem do zmiany wydarzeń. Oba kalendarze są publiczne.
2. **Odwołaj jeden trening:** kliknij ten dzień, wybierz „Usuń” (albo ustaw wydarzenie jako odwołane). W kalendarzu wielokrotnym wybierz tylko to wystąpienie, nie całą serię.
3. **Przenieś jeden trening:** otwórz wydarzenie, zmień datę lub godzinę i zapisz tylko to wystąpienie. Strona pokaże „Zmiana terminu”.
4. **Zmień stały dzień treningów:** w wydarzeniu wielokrotnym zmień powtarzanie („Ten i następne”) na nowy dzień tygodnia. Stara seria kończy się, nowa zaczyna.
5. **Przerwa / brak treningów:** odwołaj kolejne wystąpienia albo dodaj całodniowe wydarzenie w kalendarzu Treningi, którego tytuł zaczyna się od „Przerwa” (np. „Przerwa świąteczna”). Jego zakres wycisza zwykłe treningi w tych dniach; inne całodniowe ogłoszenia niczego nie wyciszają. Sam brak treningów to też poprawna przerwa: strona nie dopisze odwołanych zajęć.
6. **Grand Prix:** jeśli turniej zastępuje zajęcia, zmień tytuł tego jednego treningu na „Grand Prix” i popraw godzinę. Jeśli to dodatkowy turniej, dodaj go osobno w kalendarzu **Treningi**. Sprawdź datę każdej edycji.
7. **Ogłoszenie:** dodaj w kalendarzu **Treningi** całodniowe wydarzenie. Tekst ogłoszenia wpisz w tytule. Po ostatnim dniu ogłoszenie zniknie.
8. **Turniej:** w kalendarzu **Turnieje** dodaj całodniowe wydarzenie: tytuł, dzień początku i dzień końca (ostatni dzień turnieju). W opisie lub miejscu wklej linki grup, np. `Open https://...`, `U10 https://...`, `U12 https://...`. Akceptowane są tylko linki `https://` do `chessarbiter.com` i `chessmanager.com` (opcjonalne `www`); strona sama rozpozna ChessArbiter / ChessManager i etykiety grup. Nie wklejaj tam prywatnych danych.
9. **Nie wpisuj prywatnych rzeczy:** gości, e-maili, nazwisk uczestników, prywatnych notatek, haseł. Synchronizacja czyta tylko dozwolone pola publiczne (tytuł, daty, dla turniejów opis/miejsce tylko po linki).
10. **Sprawdź efekt:** po włączeniu synchronizacji odczekaj do 15 minut i odśwież zakładkę „Treningi” lub „Turnieje”. Sprawdź datę, grupę i link do wyników. Jeśli dane się nie zmieniły, powiadom administratora.

Tytuły i daty są publiczne. Daty całodniowe w kalendarzu Google mają koniec o północy następnego dnia; strona przelicza to na dzień ostatni turnieju.

## Interfejs pliku `/data/schedule.json`

Plik jest atomowo zastępowany po każdej udanej synchronizacji.

```json
{
	"updatedAt": "2026-05-01T08:00:00+02:00",
	"weekdays": [2, 4],
	"trainings": [
		{
			"title": "Trening",
			"start": "2026-05-05T18:00:00+02:00",
			"end": "2026-05-05T20:00:00+02:00",
			"kind": "training"
		},
		{
			"title": "Przerwa wakacyjna",
			"start": "2026-07-01",
			"end": "2026-08-01",
			"kind": "notice"
		}
	],
	"tournaments": [
		{
			"title": "Turniej otwarty",
			"start": "2026-06-13",
			"end": "2026-06-14",
			"links": [
				{
					"label": "ChessArbiter",
					"url": "https://www.chessarbiter.com/turnieje/2026/ti_123/"
				}
			]
		}
	]
}
```

### Konwencje

- `updatedAt`: znacznik czasu ISO 8601 z offsetem, w strefie Europe/Warsaw, zaokrąglony do sekund. To czas synchronizacji, nie czas ręcznej edycji kalendarza. Frontend używa go do oceny świeżości (po 24 godzinach bez skutecznej synchronizacji ukrywa konkretne obietnice najbliższych zajęć i kieruje do potwierdzenia).
- `weekdays`: posortowane unikalne liczby `1..7`, gdzie `1` = poniedziałek, `7` = niedziela. Pochodzą wyłącznie z tygodniowych serii powtarzalnych w kalendarzu Treningi (masters pobrane przez API), nie z samych najbliższych dat. Liczy się zakres serii: początek mastera nie później niż dziś i ostatnie wystąpienie (także odwołane) nie wcześniej niż dziś, więc przyszła nowa seria po zmianie „ten i następne” nie zmienia podsumowania przed swoim startem. Seria całkowicie odwołana w oknie nie wnosi dnia. Puste `weekdays` i puste `trainings` to poprawna przerwa.
- `trainings[]`: dokładnie pola `title`, `start`, `end`, `kind`.
  - `kind`: `training`, `notice`, `cancelled`, `moved`, `grand-prix`.
  - `start` i `end`: albo para dat `YYYY-MM-DD` (wydarzenie całodniowe; `end` wyłączne, jak w Google), albo para znaczników ISO z offsetem w Europe/Warsaw (`end` wyłączne). `end` zawsze późniejszy niż `start`.
  - `moved`: wystąpienie serii, którego czas różni się od `originalStartTime`. `cancelled`: odwołane wystąpienie lub wydarzenie; nawet bez podanego końca dostaje koniec z serii/domyślny. `notice`: całodniowe. `grand-prix`: tytuł zawiera „Grand Prix”. Pozostałe punktualne wpisy to `training`.
  - Odwołane i przeniesione wystąpienia nie są po cichu usuwane: strona ma je pokazać jawnie.
- `tournaments[]`: dokładnie pola `title`, `start`, `end`, `links`.
  - `start` i `end`: `YYYY-MM-DD`; `end` jest **włączny** (ostatni dzień turnieju) i nie wcześniejszy niż `start`.
  - `links[]`: dokładnie `label` i `url`. Tylko `https` do domen `chessarbiter.com` / `www.chessarbiter.com` i `chessmanager.com` / `www.chessmanager.com`, bez poświadczeń w URL, port `:443` jest normalizowany/usuwany, bez nie-bezpiecznych schematów. Duplikaty usuwane. Etykieta to `ChessArbiter` / `ChessManager`; przy wielu linkach tego samego dostawcy rozpoznany prefiks przed URL (`Open`, `U8`, `U10`, `U12`, `U14`, `U16`, `U18`, `U20`) daje np. `ChessArbiter U10`, a bez prefiksu `ChessArbiter 1`, `ChessArbiter 2`, itd. Maks. 10 linków.
  - Turnieje usunięte (status `cancelled`) są pomijane. Wpisy są sortowane od najwcześniejszej daty; strona decyduje, co jest aktualne/przeszłe w czasie Warszawy.
- Wszystkie listy są ograniczone rozmiarem (max 2000 treningów, 1000 turniejów, 2 MiB pliku). Błąd walidacji przerywa synchronizację i zostawia poprzedni plik.

### Strefa czasowa i DST

- Okno synchronizacji: treningi od dzisiejszej północy w Europe/Warsaw do tej samej granicy za 365 dni; turnieje od północy 365 dni wstecz (żeby wyniki i zakończone turnieje nie znikały od razu) do tej samej granicy za 365 dni. Zapytania do API mają `singleEvents=true`, `showDeleted=true`, `orderBy=startTime`, jawne `timeMin`/`timeMax` z offsetem Warszawy. Pomijane są wydarzenia `tentative` oraz o widoczności innej niż publiczna/domyślna (`visibility`); usunięte pojedyncze wydarzenia bez daty (tombstone) są pomijane, nie przerywają synchronizacji.
- Google rozwija powtarzalność i wyjątki. Skrypt pobiera też osobno master każdej serii powtarzalnej (`GET /calendars/{id}/events/{eventId}`), żeby poznać prawdziwe dni tygodnia (RRULE `BYDAY`) po zmianie „ten i następne”.
- Daty całodniowe nie mają strefy i pozostają `YYYY-MM-DD`. Znaczniki czasowe są konwertowane do Europe/Warsaw z właściwym offsetem (+01:00 zimą, +02:00 latem). Przejście DST nie wymaga ręcznej zmiany niczego w kalendarzu: jeśli Google zwraca `2026-03-29T18:00:00+02:00`, plik ma ten sam dzień i offset. Północ jako koniec wydarzenia całodniowego jest wyłączna.

## Kalendarze i konfiguracja

Dwa osobne kalendarze Google należące do klubu, oba **publiczne** („Udostępnij wszystkim, którzy mają link” / publiczne szczegóły; bez prywatnych wydarzeń i bez gości):

- `TRAINING_CALENDAR_ID`: kalendarz Treningów (powtarzalne serie wtorki/czwartki, wyjątki, ogłoszenia, Grand Prix).
- `TOURNAMENT_CALENDAR_ID`: kalendarz Turniejów (całodniowe zakresy z linkami dostawców).

Zmienne środowiskowe skryptu:

| Zmienna                  | Wymagana | Opis                                                                                                                          |
| ------------------------ | -------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `GOOGLE_API_KEY`         | tak      | Sekretny klucz API Google (Calendar API v3, tylko odczyt). Nie zapisuj w Git ani w logach; skrypt redaguje go w komunikatach. |
| `TRAINING_CALENDAR_ID`   | tak      | ID publicznego kalendarza treningów.                                                                                          |
| `TOURNAMENT_CALENDAR_ID` | tak      | ID publicznego kalendarza turniejów.                                                                                          |
| `SCHEDULE_PATH`          | nie      | Ścieżka pliku wynikowego, domyślnie `/data/schedule.json`.                                                                    |

Klucz API ogranicz do Google Calendar API. Kalendarze muszą być przyznane jako publiczne do odczytu (API key odczytuje tylko publiczne wydarzenia). Odwołaj/zablokuj klucz, jeśli wycieknie. Skrypt nie loguje klucza, pełnych URL, treści opisów ani prywatnych pól.

Uwaga o prywatności: nawet jeśli w wydarzeniu są goście, organizator lub prywatne notatki, skrypt żąda wąskich pól (`fields`) bez `attendees`/`organizer` i ignoruje prywatne treści. Wydarzenia prywatne/poufne i `tentative` są pomijane na podstawie pola `visibility` i statusu. Nie wklejaj jednak prywatnych treści do tytułów ani opisów turniejów: tytuł jest publiczny, a linki z opisu/miejsca są wyciągane i publikowane tylko jeśli należą do dozwolonych domen. Nie używaj kalendarza z prywatnymi wpisami; załóż dedykowane publiczne kalendarze klubu.

## Uruchamianie i harmonogram

Utwórz na koncie klubu dwa osobne kalendarze w strefie Europe/Warsaw i udostępnij je do edycji co najmniej dwóm osobom. Nie udostępniaj kalendarza osobistego. Po potwierdzeniu godzin utwórz osobną cotygodniową serię z godziną rozpoczęcia i zakończenia dla każdej grupy i dnia. Pierwsze wystąpienie wyznacza początek obowiązywania serii. Strona nie uzupełnia brakujących wpisów po pierwszej synchronizacji.

Wymagania: Python 3.11+ lub obraz z `sync/Dockerfile`, strefa `Europe/Warsaw` (w obrazie `tzdata`). Brak dodatkowych bibliotek: tylko standard library.

Ręcznie / lokalnie:

```sh
export GOOGLE_API_KEY='...'
export TRAINING_CALENDAR_ID='...'
export TOURNAMENT_CALENDAR_ID='...'
export SCHEDULE_PATH='/data/schedule.json'
python3 sync/schedule_sync.py
```

Obraz kontenera:

```sh
docker build -t rks-schedule-sync sync
docker run --rm --memory=128m \
  -e GOOGLE_API_KEY \
  -e TRAINING_CALENDAR_ID \
  -e TOURNAMENT_CALENDAR_ID \
  -v /srv/rks-data:/data \
  rks-schedule-sync
```

W Coolify uruchom to jako **scheduled task co 15 minut** (krótkotrwały proces, nie usługa ciągła), z limitem pamięci 128 MiB i wolumenem na `/data`. Katalog `/data` musi być zapisywalny dla UID 1000 (użytkownik `sync` w obrazie). Proces kończy się sam; równoległe uruchomienie jest blokowane plikiem `/data/schedule.json.lock`. Kod wyjścia `0` = sukces lub pominięcie z powodu trwającej operacji, `1` = błąd.

Limity: timeout HTTP 20 s, max 10 stron i 2000 wydarzeń na kalendarz, max 50 serii (masterów), max 2 MiB odpowiedzi i snapshotu. Pamięć procesu powinna mieścić się w założonym budżecie 128 MiB (Python stdlib w Alpine; zmierz na AMD64 przed wycięciem wersji).

## Błędy, poprzedni snapshot i odzyskiwanie

- Po udanej synchronizacji nowy plik jest zapisywany do pliku tymczasowego w tym samym katalogu, `fsync`, potem atomowa zamiana `os.replace`. Brak połowicznie zapisanego pliku.
- Poprzedni poprawny plik jest kopiowany do `/data/schedule.previous.json`. Jeśli bieżący plik jest uszkodzony/niepoprawny, następna udana synchronizacja i próba odzyskania przy błędzie przywracają poprzedni poprawny snapshot atomowo. Uszkodzony bieżący plik nigdy nie nadpisuje poprzedniego.
- Nieudana synchronizacja (błąd sieci, HTTP, walidacji, brak wymaganych zmiennych) **nie zmienia** poprawnego bieżącego pliku; skrypt próbuje tylko odzyskać bieżący z `previous`, jeśli bieżący jest uszkodzony, i kończy się kodem `1`. Logi trafiają na stderr z redakcją sekretu.
- Brak snapshotu lub brak skryptu nie może psować strony: strona ma działać bez harmonogramu, a po 24 godzinach od `updatedAt` frontend ma ukryć konkretne obietnice najbliższych zajęć i skierować do potwierdzenia. Nie sztucznie odświeżaj `updatedAt` przy błędzie.
- Pusty poprawny harmonogram oznacza przerwę. Nie generuj z niego starych zajęć.

## Eksport i przywracanie (poza węzłem)

Snapshot jest małym plikiem JSON. Wersjonowany eksport trzymaj **poza węzłem** (repozytorium/backup kontrolowany przez klub), nie tylko na serwerze. Przykładowy poprawny plik testowy jest w `sync/fixtures/sample-snapshot.json`.

Przywrócenie z pliku eksportu (waliduje dokładny kontrakt, normalizuje poprawne linki, pomija linki z niepoprawnym URL, nie wymaga klucza Google, atomowo instaluje i zachowuje poprzedni bieżący jako `.previous`):

```sh
SCHEDULE_PATH=/data/schedule.json python3 sync/schedule_sync.py --restore /backup/schedule-2026-05-01.json
# w kontenerze:
docker run --rm -v /srv/rks-data:/data -v /srv/backup:/backup:ro \
  rks-schedule-sync --restore /backup/schedule-2026-05-01.json
```

Niepoprawny plik eksportu kończy się kodem `1` i nie zmienia bieżącego snapshotu. Po przywróceniu uruchom normalną synchronizację, aby sprawdzić, że kalendarze i klucz działają, i zaplanuj próbę odzyskania na staging/środowisku testowym.

## Testy i fixtures

```sh
python3 -m unittest discover -s sync -p 'test_*.py' -v
```

Testy używają mocków (bez sieci i bez prawdziwego klucza): sprawdzają rozwinięcie serii i wyjątków (`singleEvents` + masters), przyszłe serie tygodniowe, odwołania, przeniesienia, zmianę dnia serii, przerwę „Przerwa” wyciszającą zwykłe treningi, DST i granice roku, łączność czasów, zakres turniejów z ostatnich 365 dni, całodniowe turnieje z końcem włącznym, bezpieczeństwo linków i etykiety grup, pomijanie prywatnych/tentative/tombstone, brak wycieku prywatnych pól/klucza, walidację kontraktu, atomową zamianę, kopię `.previous`, odzyskanie uszkodzonego pliku, blokadę równoległości oraz CLI `--restore` z normalizacją i pomijaniem złych linków. Fixture `sync/fixtures/sample-snapshot.json` jest przykładem poprawnego kontraktu i jest używany w teście przywracania.
