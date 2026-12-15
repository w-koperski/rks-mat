# Legacy rksmat.pl evidence and factual inventory

Captured **2026-12-15** against the public legacy site `https://rksmat.pl/` and repository baseline **`00260e300f74331bf9000a917b017e91e00fb029`**.

The paired WebP captures below live in this repository. The raw capture session was kept outside the public site; paths under `/tmp/opencode` are local working files, not a long-term archive.

| Viewport   | Before (public site)                  | After (local Docker)                  |
| ---------- | ------------------------------------- | ------------------------------------- |
| 1440 × 900 | [Legacy](comparison/before-1440.webp) | [Skoczek](comparison/after-1440.webp) |
| 390 × 844  | [Legacy](comparison/before-390.webp)  | [Skoczek](comparison/after-390.webp)  |

### Local redesign measurements

Lighthouse 13.5.0 with the same Chromium 160 executable, simulated throttling, one run per mode. The local image served compressed static HTML. Mobile: performance 98, accessibility 100, LCP 2.0 s, CLS 0.003, 325 KiB. Desktop: performance 100, accessibility 100, LCP 0.5 s, CLS 0.004, 219 KiB. The old host and loopback have different network paths. These are lab observations during development, not a measured improvement for real users or a WCAG certification.

Public sources added to the rebuild:

- [ODK RSM Country](https://www.rsm.com.pl/country/harmonogram-zajec/) lists beginners Tue 16:15–17:15 and Thu 16:00–17:15, advanced Tue and Thu 17:15–19:00 (live timetable columns checked 15 Dec 2026). Grand Prix normally starts at 17:00 per maintainer; no confirmed first/last Tuesday rule. Only dated calendar entries announce a specific tournament.
- [Muzeum Miejskie](https://muzeum.rsl.pl/wystawy/zbiory/eksponat-miesiaca-aktualna-wystawa) documents Huta Franciszka, the local porcelain works. The knight is a new artwork supplied by Wojciech, not a historical artifact.
- Coach photos and biographies are from the baseline homepage. The original Anna Hampel image credits Walusza Fotografia. Club history and venue details come from `/about` and `/contact` plus the original club footer.

## Evidence bundle

| Purpose                         | Path under `/tmp/opencode/rks-before/`                                                                                                                                                            |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Public HTML/text snapshots      | `home.html`, `home.txt`, `post-a5nl5fclg3df38r.html`, `page-posts.html`, `page-calendar.html`, `page-gallery.html`, `page-about.html`, `page-contact.html`, `page-sitemap.xml`, `page-robots.txt` |
| PocketBase public API snapshots | `pb-posts.json`, `pb-achievements.json`, `pb-tournaments.json`, `pb-tags.json`, `pb-postTags.json`                                                                                                |
| Matched home screenshots        | `home-desktop-1440x900.png`, `home-desktop-1440-full.png` (1440×4790), `home-mobile-390x844.png`, `home-mobile-390-full.png` (390×6347)                                                           |
| Matched post screenshots        | `post-desktop-1440x900.png`, `post-desktop-1440-full.png` (1440×1947), `post-mobile-390x844.png`, `post-mobile-390-full.png` (390×2411)                                                           |
| Short motion clips              | `home-desktop-1440x900-scroll.webm` / `.mp4` (12.56 s), `home-mobile-390x844-scroll.webm` / `.mp4` (12.28 s)                                                                                      |
| Capture scripts                 | `capture.mjs`, `verify-chessmanager.mjs`                                                                                                                                                          |
| Lighthouse reports              | `lighthouse-mobile.json`, `lighthouse-desktop.json`                                                                                                                                               |
| Tournament PDFs                 | `20-lecie-komunikat.pdf`, `rudzka-jesien-2024-komunikat.pdf`, `wosp-2025-komunikat.pdf`                                                                                                           |
| ChessArbiter HTML snapshots     | `chessarbiter-2024-ti-5401-.html`, `chessarbiter-2024-ti-5402-.html`, `chessarbiter-2025-ti-77-.html`, `chessarbiter-2025-ti-78-.html`, `chessarbiter-2025-ti-79-.html`                           |
| ChessManager browser captures   | `chessmanager-5973140147273728.txt`, `chessmanager-6711662306131968.txt`, `chessmanager-5116980992147456.txt`, `chessmanager-5691908502061056.txt`, `chessmanager-verification.json`              |

Note: `chessmanager-*.html` files in the bundle are Cloudflare 403 challenge pages fetched with `curl`; use the Playwright-rendered `chessmanager-*.txt` files and `chessmanager-verification.json` as the evidence for those pages.

## Source inventory

- **Baseline code**: `src/routes/(home)/+page.server.ts` fetched 4 posts (`type = 0`, sort `-created`), 4 achievements (sort `-created`), and 4 tournaments (sort `-startDate`). The old site used SvelteKit, Tailwind, Skeleton and PocketBase.
- **Live public route checks**: `/`, `/posts`, `/calendar`, `/about`, `/contact` returned HTTP 200; `/gallery` returned HTTP 500. `sitemap.xml` still has `lastmod 2023-07-14` and old post URLs `/posts/9d11afgcs7243b5` and `/posts/dx01wyd3d4i9b3d`.
- **Public PocketBase data**: 1 post, 5 achievements (4 shown on home), 1 tournament, no post tags.
- **Git history**: the 2023 development data predates the public events below. It is not a production backup or a source for the new site.

## Verified public content

### Post `/posts/a5nl5fclg3df38r` — 20-lecie (13 Dec 2025)

- **Public URL**: `https://rksmat.pl/posts/a5nl5fclg3df38r`
- **Title**: `20-lecie RKS Mat Ruda Śląska`
- **Author**: Ania Hampel
- **Created / updated**: `2025-11-21 16:09:09.425Z` / `2025-11-21 17:44:58.629Z`
- **Body copy**: `20-lecie klubu RKS Mat` · `13.12.2025` · `Szkoła Podstawowa nr 23 im. Jana Brzechwy` · invitation to a rapid tournament celebrating the club’s 20th anniversary.
- **Visible rendering defects**: link cards show `None` as description; the PDF link card shows `undefined` twice. Footer displays `21/11/25 17:09:09`.

All four ChessManager pages were verified in a real browser (HTTP 200), each showing date **13.12.2025**:

| Post group heading                           | Public URL                                                        | Verified page title                                               | Format shown       |
| -------------------------------------------- | ----------------------------------------------------------------- | ----------------------------------------------------------------- | ------------------ |
| `Grupa OPEN- do FIDE`                        | `https://www.chessmanager.com/pl-pl/tournaments/5973140147273728` | `20-lecie RKS MAT Ruda Śląska- RAPID Open do FIDE - ChessManager` | 10'+5", 9/9 rounds |
| `Grupa do lat 8- Turniej o V i IV kategorie` | `https://www.chessmanager.com/pl-pl/tournaments/6711662306131968` | `20-lecie RKS MAT Ruda Śląska- Grupa do lat 8 - ChessManager`     | 30', 6/6 rounds    |
| `Grupa do lat 10- do FIDE`                   | `https://www.chessmanager.com/pl-pl/tournaments/5116980992147456` | `20-lecie RKS MAT Ruda Śląska- Grupa do lat 10 - ChessManager`    | 10'+5", 7/7 rounds |
| `Grupa do lat 12- do FIDE`                   | `https://www.chessmanager.com/pl-pl/tournaments/5691908502061056` | `20-lecie RKS MAT Ruda Śląska- Grupa do lat 12 - ChessManager`    | 10'+5", 7/7 rounds |

Minor metadata difference: the post’s stored U8 link title has two spaces before the final hyphen (`... lat 8  - ChessManager`); the live page title has one.

Attachment link in the post:

`https://storage.googleapis.com/cdn.chessmanager.com/tournaments/5973140147273728/files/0787b6eb-8460-43e2-b241-019c6349de4a`

- HTTP 200, `application/pdf`, 183,755 bytes, metadata filename `Komunikat 20 lecie.pdf`.
- Confirms: 13.12.2025 at 10:00, SP nr 23, 11 Listopada 15, Ruda Śląska; Open 10+5 / 9 rounds / FIDE; U8 30 min / 6 rounds / V–IV categories; U10 and U12 10+5 / 7 rounds / FIDE; entry fee 50 zł per group.

The home tournament bar links elsewhere: `https://www.chessmanager.com/pl-pl/tournaments/4716102054313984`, displayed as `20-lecie RKS M...`, `zakończony`, button `Chessarbiter`. That target returned Cloudflare 403 to `curl` and was **not** browser-verified in this audit.

### Rudzka Jesień 2024 — ChessArbiter

- **Open**: `https://www.chessarbiter.com/turnieje/2024/ti_5402/` — HTTP 200; title `OPEN Rudzka Jesień 2024 [TOURNAMENT'S INFORMATION]`. Shows 2024-11-08/10, ODK Country ul. Sztygarska 9, 60+30, Anna Hampel, RKS Mat Ruda Śląska, 7 rounds, 24 players.
- **Group B / do lat 12**: `https://www.chessarbiter.com/turnieje/2024/ti_5401/` — HTTP 200; title `Rudzka Jesień 2024 do lat 12 [TOURNAMENT'S INFORMATION]`. Shows 2024-11-09/10, 30+30, 7 rounds, 32 players.
- **PDF**: `https://www.chessarbiter.com/turnieje/2024/ti_5402/file1.pdf` (identical bytes to `ti_5401/file1.pdf`) — `Rudzka Jesień 2024`, 08–10.11.2024; organizers Rudzki Klub Sportowy Mat and Rudzka Spółdzielnia Mieszkaniowa; venue ODK Country, Ruda Śląska Bykowina, ul. Sztygarska 9; Open 7 rounds 60+30, Grupa B do lat 12 (2012 and younger) 7 rounds 30+30.

### Gramy dla WOŚP 2025 — ChessArbiter

All three pages returned HTTP 200:

- **Open**: `https://www.chessarbiter.com/turnieje/2025/ti_77/` — `Gramy dla WOŚP (Grupa OPEN) [TOURNAMENT'S INFORMATION]`; 2025-01-24, ODK Country ul. Sztygarska 9, 10+0, Wojciech Koperski, RKS Mat Ruda Śląska, 7 rounds, 19 players.
- **U12**: `https://www.chessarbiter.com/turnieje/2025/ti_78/` — `Gramy dla WOŚP (Grupa do lat 12) [TOURNAMENT'S INFORMATION]`; 7 rounds, 14 players.
- **U9**: `https://www.chessarbiter.com/turnieje/2025/ti_79/` — `Gramy dla WOŚP (Grupa do lat 9) [TOURNAMENT'S INFORMATION]`; 7 rounds, 16 players.
- **PDF**: `https://www.chessarbiter.com/turnieje/2025/ti_77/file1.pdf` — `Gramy dla WOŚP`, 24.01.2025 (Friday); organizers RKS Mat and RSM; venue ODK Country, ul. Sztygarska 9; groups Open, do lat 12 (2013 and younger), do lat 9 (2016 and younger); 7 rounds, tempo 10+0; entry is any amount placed in the WOŚP collection box; start 17:00.

### Home — four achievements (club-reported)

These are **club-reported statements published on the public site**, captured from `https://rksmat.pl/` and `pb-achievements.json`. No independent verification of the individual results is claimed in this document. All four have an empty `post` field, so none is clickable.

1. **Puchar Prezydenta Miasta Chorzowa** — second among girls U10 and fourth among boys U12.
2. **Mistrzostwa Międzywojewódzkie Juniorów** — second place and qualification for the 2026 Polish Championships.
3. **Puchar Śląska w Ustroniu** — first and third places in U12 and participation in U10.
4. **Półfinały Mistrzostw Polski w Jastrzębiej Górze** — participation in the national semifinals.

## Visual and performance baseline

### Screenshots and clips

- Chromium via cached Playwright (`chromium-1259`, Chrome 160); no project dependencies added.
- Matched stills use fresh browser contexts, `deviceScaleFactor: 1`, locale `pl-PL`, timezone `Europe/Warsaw`, `networkidle` plus a short settle wait, and `animations: 'disabled'`. Viewports are exactly **1440×900** and **390×844**; full-page images extend vertically.
- Scroll clips record the home page at the same viewports (12.6 s desktop / 12.3 s mobile): load, downward wheel scroll through the sections, then a short upward scroll. Encoded to H.264 MP4 from Playwright WebM.
- Visual observation from the captured mobile viewport: the hero headline clips/overflows at 390 px width; the hero image/background remains visible. Desktop shows the intended split hero, nav, news card, trainers, achievements, tournaments, and footer.

### Lighthouse baseline

Lighthouse **13.5.0**, HeadlessChrome 160, one run per mode on **2026-12-15** (~20:26 UTC), default Lighthouse throttling for mobile and desktop preset, against `https://rksmat.pl/`:

| Metric              |              Mobile |             Desktop |
| ------------------- | ------------------: | ------------------: |
| Performance         |                  98 |                 100 |
| Accessibility       |                  82 |                  88 |
| Best Practices      |                  96 |                 100 |
| SEO                 |                 100 |                 100 |
| FCP                 |               1.4 s |               0.3 s |
| LCP                 |               2.4 s |               0.7 s |
| TBT                 |               20 ms |                0 ms |
| CLS                 |                   0 |                   0 |
| Speed Index         |               2.5 s |               0.8 s |
| Time to Interactive |               2.4 s |               0.7 s |
| Server response     |               80 ms |               40 ms |
| Total transfer      | 674 KiB (690,116 B) | 674 KiB (690,093 B) |
| Requests            |                  41 |                  41 |

Approximate transfer breakdown: 30 scripts (~105 KB), 7 images (~549 KB), document (~12 KB), 2 stylesheets (~15 KB), other (~9.5 KB). Largest images: `mt.webp` ~227 KB, `ah.webp` ~122 KB, `bg.webp` ~83 KB, `queen.webp` ~65 KB, `ds.webp` ~46 KB. Lighthouse estimates image savings of 387 KiB mobile / 427 KiB desktop and unused CSS ~12 KiB mobile.

Accessibility findings: missing accessible name on the mobile menu button (mobile), color contrast, heading order, no `<main>` landmark, invalid `<ul>` child structure; mobile also reports an image aspect-ratio warning.

### Gaps and limitations

- Screenshots and clips are a single capture session on one date/network/locale; they are not a pixel-diff suite.
- Lighthouse is a single run per mode; treat scores as an indicative baseline, not a statistically stable benchmark. Lighthouse 13 uses simulated throttling for mobile.
- ChessManager pages are Cloudflare-protected against plain `curl`; browser verification succeeded, but no long-term archive was created.
- Public source scope was limited to the live site, its public PocketBase API, tournament PDFs/pages, and git baseline/history. Four home achievements are cited as club-reported only, with no independent verification.
- `/gallery` returned HTTP 500 and was not explored further.

## How to repeat

Use a fresh Chromium profile, locale `pl-PL`, timezone `Europe/Warsaw`, `deviceScaleFactor: 1` and the viewport sizes above. Capture the homepage after the network settles and the introductory motion finishes. Run Lighthouse on the same host for each variant if measuring a speed difference. With Chrome and Lighthouse on your path:

```sh
lighthouse http://127.0.0.1:8080/ --output=json --output-path=mobile.json --chrome-flags=--headless
lighthouse http://127.0.0.1:8080/ --preset=desktop --output=json --output-path=desktop.json --chrome-flags=--headless
```
