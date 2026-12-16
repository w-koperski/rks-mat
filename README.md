# RKS „Mat” Ruda Śląska — Skoczek z Bykowiny

Publiczna strona klubu szachowego. SvelteKit 2 generuje statyczne strony po polsku, Nginx udostępnia je na porcie 8080. Nie trzeba uruchamiać bazy danych ani podawać kluczy, żeby otworzyć stronę.

## GitHub Pages

Ustaw `main` jako domyślną gałąź i wybierz **Settings → Pages → GitHub Actions**. Workflow `GitHub Pages` publikuje po pushu na `main` lub ręcznie przez **Run workflow**. Po ustawieniu domeny `rksmat.pl` uruchom go ponownie, żeby zmienić ścieżkę z `/rks-mat` na `/`.

Bez konfiguracji strona pokazuje plan zastępczy. W **Settings → Secrets and variables → Actions** dodaj sekret `GOOGLE_API_KEY`, a następnie zmienne `TOURNAMENT_CALENDAR_ID` i `TRAINING_CALENDAR_ID`. Ta ostatnia włącza synchronizację przy publikacji i co 15 minut. Błąd synchronizacji zatrzymuje publikację, zachowując poprzednią wersję strony.

## Lokalnie

```sh
docker compose up --build -d --wait web
```

[Otwórz stronę](http://127.0.0.1:8080/). Zatrzymanie: `docker compose down`. Plik `data/schedule.json` jest opcjonalny. Serwer odczytuje go przy każdym żądaniu; wyłącznie ten plik z katalogu `data` jest dostępny przez HTTP.

## Praca nad stroną

Node 24 (wersja w `.node-version`), pnpm z `packageManager` w `package.json`:

```sh
corepack enable
pnpm install --frozen-lockfile --ignore-scripts
pnpm run dev
```

Reticle działa tylko w trybie deweloperskim. Porównania wizualne i testy przekierowań wykonuj na lokalnym obrazie Docker. Weryfikacja przed wydaniem:

```sh
pnpm run check
pnpm run lint
pnpm run test:unit --run
pnpm run build
python3 -m unittest discover -s sync
docker build -t rks-mat-sync:local sync
```

## Aktualizacja treści

- [Kalendarze i instrukcja dla klubu](sync/README.md): dwa dedykowane kalendarze Google, edytowane przez klub. Dane dostępowe dotyczą tylko procesu synchronizacji. Strona pobiera lokalny plik JSON i przelicza terminy według czasu w Warszawie. Pobranie `.ics` zapisuje kopię aktualnych terminów, nie subskrypcję.
- Przy braku kalendarza pokazujemy [plan ODK RSM Country](https://www.rsm.com.pl/country/harmonogram-zajec/) sprawdzony 15.12.2026 i zalecamy potwierdzenie zajęć. W razie zmiany stałego planu popraw również treść dla osób bez JavaScriptu w `src/routes/treningi/+page.svelte` i domyślne dni w `src/lib/schedule.ts`. Grand Prix wymaga osobnego wpisu.
- Kontakt i metadane: `src/lib/club.ts`. Archiwum: `src/lib/archive.ts`. Biogramy i wyniki: `src/lib/Coaches.svelte`, `src/lib/Results.svelte`. Bieżące relacje publikuje klub na Facebooku.
- Oryginały zdjęć i grafiki: `assets/originals/`. W `static/` są wersje do publikacji: herb, portrety oraz skoczek, wieża, pion, król, goniec i hetman po usunięciu tła. Zdjęcie Anny Hampel: Walusza Fotografia.
- [Porównanie i źródła](docs/legacy.md) · [Docker i procedura wycofania](deploy/README.md). Publikacja obrazów jest ręczna. Produkcyjny `fly.toml` dotyczy poprzedniej strony.
