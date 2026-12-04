# Changelog

Notable changes to NeighborIQ. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
the API version is the one in [`services/api/openapi.json`](../../services/api/openapi.json).

## [Unreleased]

### Added

- Documentation site (VitePress) published to GitHub Pages. It includes an interactive cash-flow
  calculator, kept in sync with the Python implementation by shared fixtures, and an HTTP API reference
  generated from the OpenAPI snapshot.
- Playwright browser tests (`frontend/e2e`, `docker compose --profile test run --rm test-frontend-e2e`),
  ESLint (`npm run lint`) and a palette validator (`npm run check:palette`).
- CI: read-only token by default, duplicate PR runs cancelled, frontend lint + palette check + Playwright
  (report uploaded on failure), and an image scan after `build` (Grype, HIGH/CRITICAL with a fix fails the
  job, SARIF to code scanning). pip and npm caches in lint and audit.
- DigitalOcean App Platform spec (`.do/app.yaml`): static SPA, API, private Valkey, two workers with
  their schedulers, and migrate/bootstrap jobs, on a managed PostgreSQL with PostGIS. See
  [Deployment](../self-hosting/deployment.md#digitalocean-app-platform).
- `DATABASE_URL` accepts any libpq form (`postgres://`, `postgresql://`, with `sslmode`) and is converted for
  asyncpg and psycopg2, as managed platforms provide it.
- `scripts/smoke-test.sh` checks a running stack (web app, API health, listings, markets, calculator
  defaults, data sources).
- Animated README banner in light and dark variants, a social preview card and the NeighborIQ logo.
- Issue and pull-request templates, security policy, Dependabot configuration.

### Changed

- Glass redesign with a map-first shell: one persistent map behind every screen and content in docked glass
  sheets (left: Home, Explore, Analyze; right: Listing; centre: Portfolio, Data). Desktop gets a navigation
  rail and a top bar that holds the city; phones get a tab bar and a three-snap bottom sheet. Listing is
  split into Value / Cash flow / History / Area tabs (`?tab=`), with its comparables highlighted on the map;
  Analyze pins its result in the sheet. New sage palette, Italiana display type for titles.
- Maps show a street basemap by default (OpenFreeMap, OpenStreetMap data), tinted to the palette, with a
  data-only fallback when it can't load. Self-hosted PMTiles still takes precedence (`VITE_PMTILES_URL`);
  `VITE_BASEMAP=none` keeps the plain background.
- `/admin` is now the Admin tab of the Data screen (`/data?tab=admin`).
- Documentation reorganised by reader: **Guide** (using the app, methodology, data sources), **Self-hosting**
  (deployment, operations), **Development** (setup, testing, architecture, services) and **Reference**
  (HTTP API, changelog, licence). The changelog moved from the repository root into the docs. README and
  docs site follow the app's look; all media lives in `docs/public/media`.
- **Licence:** NeighborIQ is now proprietary, all rights reserved. Using, copying, modifying, hosting or
  distributing it requires written permission. Copies obtained under MIT (up to `4c7146f`) or FSL-1.1-ALv2
  (up to `50c9118`) keep those terms.
- Runtimes: Python 3.15 (code stays 3.13-compatible), Node 26 LTS, PostgreSQL 18 + PostGIS 3.7
  (**existing databases need a dump/restore**, see [Operations](../self-hosting/operations.md#backups); a
  database already on PostGIS 3.6 only needs `ALTER EXTENSION postgis UPDATE;`), Valkey 9 as the Celery
  broker in place of Redis 7, TypeScript 6.0 (TypeScript 7 waits for a `vue-tsc` that can run on it).
- Dependencies: FastAPI 0.165, uvicorn 0.55, Pydantic 2.14, SQLAlchemy 2.1.9, asyncpg 0.32, Celery 5.7,
  redis-py 8.2 (kombu 5.7 lifted the < 6.5 cap), Scrapy 2.20, cryptography 51, pwdlib 0.4, openai 3.63,
  Vite 8.4, Vue 3.5.47, Vue Router 5.6, MapLibre 6.20, Playwright 1.65, @types/node 26, mermaid 12.4; nginx
  1.30.8 pinned by digest; every GitHub Action at its latest release. Ruff and pip-audit are in
  `requirements-dev.txt`; Dependabot also updates Compose image tags, the shared test requirements and the
  Playwright image.
- The API pools database connections (`DB_POOL_SIZE`, default 5, plus `DB_MAX_OVERFLOW`, default 10)
  instead of opening one per request. `DB_NULL_POOL=1` restores the old behaviour; the API tests use it.
- `AZURE_OPENAI_API_VERSION` selects the Azure OpenAI API version for narratives (default `2024-10-21`).
- The insights worker uses the CPU-only XGBoost build on Linux, which shrinks its image from 1.55 GB to
  764 MB.
- Migrations squashed into `0001_baseline` (the same schema, verified column-for-column). Databases
  at the old head `005_open_data` are adopted automatically on the next upgrade.
- `shared/` now holds only code used by more than one deployable: models, database sessions, analytics.
  Token, password and schema code used only by the API moved into `services/api/app`. Shared-layer
  tests and their Docker image moved to `shared/tests` (Compose service `test-shared`).
- Partner feeds are fetched with an honest `NeighborIQ/…` user agent instead of rotating browser strings.
- API tests delete the listings they create, so a test run against the development database no longer
  leaves a "Testville" city on the map.
- Docs site: VitePress 2 (2.0.0-alpha.21) on Vite 8. `vitepress-plugin-mermaid`, which supports only
  VitePress 1, is gone: a small markdown rule hands ```` ```mermaid ```` fences to the site's own diagram
  component. Mermaid 12 with its `neo` look and the `redux-color` / `redux-dark-color` themes; it needs Node
  22.12 or newer. VitePress 2 reads page dates from git, so building the docs needs a git checkout. ELK is now the default layout engine, so the
  architecture diagram is rearranged into stacked stages, the request-flow labels wrap, and the data
  model reads left to right. All three diagrams are now at least half size at page width (before:
  0.52, 0.44 and 0.17).

### Fixed

- Docs site: diagrams no longer flash "Syntax error in text" while the page loads, and dark mode uses the
  matching dark diagram theme.

- nginx now re-resolves the `api` service, so restarting or scaling the API no longer leaves the frontend
  returning 502 until nginx restarts.
- The API container's Compose healthcheck called `curl`, which is no longer in the image.
- `0002_integrity` adds the foreign keys the legacy migrations never created: deleting a listing or user now
  removes its price history, amenity links and refresh tokens instead of leaving orphans. Orphans already
  present are removed first.
- `auth_users.email` is now unique in the database, not only in application code.
- Alembic log output (the format string was printed literally) and the missing `script.py.mako` template,
  without which `alembic revision` failed.
- The insights worker built a new database engine for every task and never closed it, so each run left
  idle connections open until PostgreSQL refused new ones. The worker and the ingestion CLI now share one
  engine per process.
- One failed write no longer fails the rest of an insights batch: each listing's prediction and yield are
  written in their own savepoint.
- Market narratives no longer pile up: a city's expired narratives are deleted when a new one is written.
- Partner feeds: a listing whose batch failed to reach PostgreSQL was still marked as seen, so for the next
  7 days every crawl dropped it as "unchanged" and it was never stored. Fingerprints are now recorded only
  after the batch commits, and validation runs before dedup so `"500000"` and `500000` are the same price.
  Listing ids from a rolled-back batch are no longer sent to the insights worker.
- CSV imports: an `images` cell was split into single characters; it now accepts a JSON array or
  `|`-separated URLs. A malformed `price_history` value is ignored instead of failing the import.
- Sorting by $/sq ft and the community median $/sq ft used integer division, which dropped the cents and
  mis-ordered close values.
- Changing a listing's `sqft` through the admin API now updates its area in m² as well.
- Search treats `%` and `_` literally instead of as wildcards.
- Email addresses are case-insensitive: `Foo@example.com` and `foo@example.com` can no longer register as
  two accounts, and either spelling signs in. New accounts are stored in lower case.
- Two simultaneous sign-ups with the same email returned a 500; the second now gets 409.
- A signed token whose subject isn't a user id returned a 500; it now gets 401.
- Reloading the app after the 15-minute access token expired signed the user out, because the session check
  (`/auth/me`) never tried the refresh token.
- The admin status page blocked the API's event loop for up to a second while it pinged the workers.
- A listing with a latitude but no longitude broke its valuation and the city's map points (500).
- Logout now expires the cookies with the same attributes they were set with.
- nginx: `/api/` and `/tiles/` URLs that end in an image or font extension were served as static files
  instead of being proxied, and unhashed files such as `favicon.svg` were cached for a year as immutable.
  Only Vite's hashed `/assets/` are cached that way now.
- A failed open-data download no longer leaves a truncated file in the download cache.

### Removed

- Dead code: the unused Redis cache layer, a second session factory and settings class, unused DTOs and
  schemas, the no-op coordinate pipeline, the stale insights-worker OpenAPI file, and the deployment
  script for the retired seven-service stack.
- Redundant indexes that duplicated another index or a unique constraint.
- The retired lavender banners.

### Security

- Upgraded every dependency to its latest release. The previous pins carried 33 published advisories:
  python-multipart (12), PyJWT (8), cryptography (7), Scrapy (6). `pip-audit` and `npm audit` now report
  none. Notable pins: FastAPI 0.165, Pydantic 2.14, SQLAlchemy 2.1.9, Celery 5.7, Scrapy 2.20,
  cryptography 51, PyJWT 2.15, XGBoost 3.4, numpy 2.5.
- Rate limits, including the sign-in brute-force limit, could be bypassed by sending a different
  `X-Forwarded-For` header on each request: uvicorn trusted the header from any peer and used its leftmost,
  client-supplied entry. It now trusts proxies on private networks only (`FORWARDED_ALLOW_IPS`) and uses
  the address the nearest of them saw.
- A refresh token could be redeemed twice by two simultaneous requests. Rotation now revokes it atomically,
  so only one of them succeeds.
- Frontend: `cross-spawn` updated to 7.1.2 (GHSA-ghv9-86vm-4v8m, critical; GHSA-m6qr-m48x-3xhh).
- Passwords are hashed with Argon2id (pwdlib) instead of passlib + bcrypt. Existing bcrypt hashes still
  verify and are upgraded at the next sign-in.
- CI actions are pinned to commit SHAs. The Trivy job is replaced by `pip-audit`, `npm audit` and Grype,
  after the March 2026 compromise of `aquasecurity/trivy-action` tags.
- Images contain no compilers or extra OS packages (wheels only) and run as a non-root user.
- Docs site: VitePress 2 runs on Vite 8.4, which replaces the earlier Vite 6.4.3 override and its four
  dev-server advisory fixes; `npm audit` reports none.
- Docs site: source-map-js updated to 1.2.2 (GHSA-68fv-2mgg-jv7q, high).

## [0.3.0] — 2026-09

### Added

- Canadian listing model (postal code, property type, sq ft, condo fee, property tax, status, source,
  synthetic flag) and price history.
- Fair value from comparable listings, with comps, a range and a confidence level.
- Cash-flow calculator under Canadian rules: semi-annual compounding, CMHC premiums, land transfer tax
  by province, cap rate, cash-on-cash, DSCR, break-even rent.
- Open-data loaders: neighbourhood boundaries, assessment rolls, 2021 census, GTFS transit, crime,
  building permits, Bank of Canada rates, StatCan new housing price index. Loads are logged with licence
  and attribution.
- Portfolio with notes and saved cash-flow assumptions.
- Redesigned UI: 3D hexagon market map, listing analysis, deal analyzer for any address, explore view,
  data provenance page.
- Production overlay with Caddy (automatic HTTPS); Ruff; CI with API contract check.

### Changed

- Seven HTTP services and a gateway consolidated into one API plus two Celery workers.
- Alembic owns the schema, applied by a one-shot `migrate` service.
- XGBoost estimates are backtested and hidden unless `ML_PREDICTIONS_ENABLED=1`.
- Market narratives only use computed statistics.
- License file updated (MIT at the time, 2025–2026), with a NOTICE file for third-party data licences.

### Removed

- The Lianjia scraper and Chinese-market data.

### Security

- Admin routes require the admin role, verified from the token.
- Services no longer trust identity headers; every protected route verifies the JWT itself.
- Refresh tokens rotate on every use and are stored hashed.
- Partner feed URLs are limited to an allow-list to prevent SSRF.
- Postgres, Redis and the API are no longer published on public interfaces.

## [0.2.0] — 2026-06

Microservices release: auth, house, search, portfolio, AI insights and scraper services behind a
gateway; Vue frontend; CI/CD. Superseded by 0.3.0.
