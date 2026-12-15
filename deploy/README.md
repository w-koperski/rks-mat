# Staging, smoke tests and rollback

The redesign is a static SvelteKit export served by unprivileged Nginx on port 8080. It does not run Node, PHP, PocketBase or a database in production. The web container reads an optional schedule snapshot from `/data/schedule.json`; a separate short-lived sync helper writes that file. Missing snapshot returns HTTP 200 with `null`, so the site stays usable before the first sync.

Legacy Fly.io production is untouched. Fly still uses `ghcr.io/w-koperski/rks-mat:master`.

## Local smoke test

Build and run the web image and shared schedule volume:

```sh
docker compose up --build -d web
```

Check behaviour without starting a dev server:

```sh
curl -i http://localhost:8080/healthz
curl -i http://localhost:8080/
curl -i http://localhost:8080/treningi
curl -i http://localhost:8080/treningi/
curl -i http://localhost:8080/calendar
curl -i http://localhost:8080/about
curl -i http://localhost:8080/contact
curl -i "http://localhost:8080/contact%20"
curl -i http://localhost:8080/posts
curl -i http://localhost:8080/gallery
curl -i http://localhost:8080/posts/a5nl5fclg3df38r
curl -i http://localhost:8080/blog/a5nl5fclg3df38r
curl -i http://localhost:8080/schedule.json
curl -i http://localhost:8080/does-not-exist
```

Expected:

- `/healthz` returns `200 ok`.
- `/treningi`, `/treningi.html` and other static pages load directly.
- `/treningi/` redirects to `/treningi`; legacy paths return `301` to the mappings in `deploy/nginx.conf`.
- `/schedule.json` returns `200` with `Cache-Control: no-store`; with no file it returns `null`.
- Unknown paths return `404` with the custom `404.html` body.
- No `Content-Security-Policy` header is set, so SvelteKit hydration is not blocked.
- A mounted schedule file is served from `/data/schedule.json`. For a disposable smoke test only, copy a fixture into a **new, empty** data directory. Its date is deliberately old, so the UI will ask for confirmation:

```sh
mkdir -p data
cp -n sync/fixtures/sample-snapshot.json data/schedule.json
docker compose up -d web
curl -i http://localhost:8080/schedule.json
```

Stop local containers, preserving data:

```sh
docker compose down
```

## Manual image build

`.github/workflows/redesign-images.yml` is manual (`workflow_dispatch`) and deploys nothing. It runs the web checks (`check`, `lint`, `test:unit --run`, `build`) and sync tests (`python3 -m unittest discover -s sync`) before building. It publishes only linux/amd64 images with redesign-only tags:

- `ghcr.io/<owner>/<repo>:redesign-web-<git-sha>`
- `ghcr.io/<owner>/<repo>:redesign-sync-<git-sha>`

The sync image builds `sync/Dockerfile` with context `sync/`. Use the digest recorded in the workflow summary, not the mutable tag name:

```text
ghcr.io/<owner>/<repo>@sha256:<digest>
```

The workflow contains no Fly commands, no automatic push trigger and never writes `:master`.

## Staging on Coolify

Use a staging hostname separate from `rksmat.pl`. Keep existing Fly DNS and service serving until approval.

1. Create a persistent volume for schedule data and mount it at `/data`. The web container only needs read access. Keep permissions readable by Nginx UID 101; the sync writer must leave the file world-readable (`0644`) or group-readable for that UID.
2. Create a Coolify docker-image application for the web image using the exact `@sha256:` digest from the manual workflow. Set container port to `8080` and health check path to `/healthz`.
3. Do not add Google credentials or calendar IDs to the web app. Put them only in the separate scheduled sync task/container. Run that sync image on a 15-minute schedule with the same `/data` volume mounted read-write, writing `/data/schedule.json` atomically (temp file then rename). Follow `sync/` documentation and its tests for required variables and command.
4. Ensure the staging domain has TLS before checking. Verify the pages above over HTTPS, plus the schedule refresh after a sync run and retention of the last valid file when sync fails.
5. Keep versioned calendar exports and a copy of the last valid snapshot off the node.

If no sync has run, `/schedule.json` may return `null`; this means "no snapshot", not an empty schedule. Date-sensitive UI reads the snapshot at visit time and must treat missing or stale data safely.

## Rollback

Before any cutover, record the current Fly DNS target and the current staging image digest.

- **Application regression:** in Coolify, redeploy the previous web image digest, then check `/healthz` and the affected route over HTTPS. If the regression is in sync, disable the scheduled task and restore the previous `/data/schedule.json` backup; the web container keeps serving the last valid file.
- **Bad schedule data:** restore the last valid snapshot atomically. If the file is absent or unreadable, the `null` fallback keeps every non-schedule page working.
- **Staging failure before cutover:** leave `rksmat.pl` on Fly. Do not modify `fly.toml` or Fly deploy workflows as part of a redesign rollback.
- **Cutover rollback:** point DNS back to the recorded Fly target, confirm the legacy site and its deep links respond, and only retire Fly after the agreed rollback window has passed.
