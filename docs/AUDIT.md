# JalSanket v2 Independent Audit Report (Part A)

**Audit Date:** 2026-12-05  
**Scope:** Dev/CI tooling, live Vercel (`https://jalsanket.vercel.app`) & Render (`https://jalsanket.onrender.com`) deployments at 360 px on throttled 3G, link/source verification, red-team operator security review, and data/persistence integrity checks.

---

## 1. What Was Tested

1. **Dev Tooling & Automated Suite (`requirements-dev.txt`):**
   - Added `pytest>=8.0.0,<10.0.0` and `axe-playwright-python>=0.1.10,<1.0.0` alongside `playwright`, `flake8`, `mypy`, `pip-audit`, and `types-requests`.
   - Installed via `pip install -r requirements-dev.txt` and `playwright install chromium`.
   - Executed full `pytest -v` including unit, leakage (`±14d` LOYO + walk-forward boundaries), model artifact checks, security tests, and mobile E2E + `axe` accessibility tests.
2. **Live Production Deployment Check (`360×800`, Regular 3G CDP Emulation: 750 kbps down / 250 kbps up / 100 ms RTT):**
   - **Render Backend (`https://jalsanket.onrender.com/healthz`):** First probe after idle timed out at 25 s (cold start); subsequent warm check succeeded in **2.12 s** (`HTTP 200`, `version: 2.0.0`, `stations_loaded: 4`, `models_ready: true`).
   - **Vercel Frontend (`https://jalsanket.vercel.app/`):** Clean Chromium context loaded DOM in **3.78 s** and rendered live Darakeswar forecast in **9.20 s**, `overflow: false`, `console_errors: []`.
   - Verified interactive 360 px 3G journeys on live Vercel: 4 station cards, `2024-09-16` Replay hindcast, Hindi UI + draft notice, Bengali UI (`বন্যার অবস্থা`), 6 Learn cards, alert preview composer, and Service Worker offline reload (`live_sw_active: true`, page title & H1 rendered offline).
   - Ran full 4-category **Lighthouse** on `https://jalsanket.vercel.app/`: **Performance 95 / Accessibility 100 / Best Practices 100 / SEO 100**.
   - Ran **axe-core** (`axe-playwright-python`) on live 360 px mobile viewport.
3. **Link & Learn Source Content Crawl:**
   - Extracted and requested every `http://` / `https://` URL across `README.md`, `docs/model_card.md`, `docs/prototype_summary.md`, `web/index.html`, `web/js/app.js`, `web/js/learn_data.js`, and `web/manifest.webmanifest`.
   - Inspected HTTP status, TLS certificate validation, page title, and body text to verify whether Learn cards matched linked sources.
4. **Red-Team Security Review (`tests/test_security.py`):**
   - Tested OTP brute-force resistance, `X-Forwarded-For` header spoofing bypass against rate limits, session fixation across login & logout token replay, `admin` -> `superadmin` privilege escalation, CSRF enforcement on cookie auth, XSS injection in subscriber/preview/template inputs, CSV formula injection (`=`, `+`, `-`, `@`) on import & export, oversized (>512 KB) request payloads, and `ENVIRONMENT=production` fail-closed startup without `AUTH_SECRET_KEY`.
5. **Data & Persistence Verification:**
   - Ran `tests/test_leakage.py` (random-`t` truncation, future perturbation invariance, Walk-Forward `< test_year`, LOYO `±14d` boundary buffer) and `tests/test_models.py` (`scikit-learn 1.7.2` unpickle zero warnings).
   - Inspected Render `GET /api/forecasts/snapshots` and SQLite local persistence across cold `Database` recreation.

---

## 2. What Failed During Audit (Before Fixes)

1. **Broken & Unverified Links in `web/js/learn_data.js`:**
   - `https://ndma.gov.in/Natural-Hazards/Floods` returned **HTTP 404** (`पृष्ठ नहीं मिला | NDMA`).
   - `https://indiawris.gov.in/wris/` failed strict Python/standard CA TLS verification (`SSLCertVerificationError: unable to get local issuer certificate`).
2. **`axe-core` Serious Accessibility Violation (`wcag253`):**
   - `label-content-name-mismatch` (2 nodes, impact: `serious`) on `<button data-size="14" aria-label="Decrease text size">A-</button>` and `<button data-size="18" aria-label="Increase text size">A+</button>` because visible text (`A-`, `A+`) did not appear inside the `aria-label`.
3. **Security Gaps Caught by Red-Teaming:**
   - **Role Fixation / Privilege Claim (`app/services/auth_service.py`):** `verify_token()` trusted `payload["role"]` instead of capping strictly against current `get_role_for_email(email)`, allowing a stale or forged `superadmin` role claim if a user was demoted to `admin`.
   - **Session Fixation & Missing Server Logout Revocation (`auth_service.py`, `app/main.py`):** Tokens lacked a random `jti`, `POST /api/auth/logout` only cleared client cookies without server-side revocation, and `verify_otp` did not revoke pre-login cookies.
   - **Spoofable Client IP Rate Limiting (`app/main.py`):** `_client_ip()` trusted leftmost `X-Forwarded-For`, allowing callers to rotate `X-Forwarded-For` headers to bypass per-IP OTP limits.
   - **CSV Formula Injection (`app/services/subscriber_service.py`):** `export_csv()` and `import_csv()` did not neutralize spreadsheet formula prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`).
   - **Missing Schema Markup Guard & Hard Request Size Limit (`app/schemas.py`, `app/main.py`, `web/js/app.js`):** Text inputs allowed `<script>`/`<img ...>` characters, several `.innerHTML` templates lacked HTML escaping, and no middleware capped >512 KB payloads.
4. **CSP Blocked External Font CSS Read During `axe-core`:**
   - `connect-src 'self'` triggered a Chromium CSP console error when `axe-core` probed the Google Fonts stylesheet URL.
5. **E2E Preview Race Check Weak Assertion (`tests/test_e2e_mobile.py`):**
   - Live E2E check observed `"Loading alert message..."` immediately upon switching to the composer tab before the async preview resolved; local E2E now explicitly asserts placeholder text is replaced.

---

## 3. What Was Fixed (Verified by `37/37` Passing Pytest + Playwright + Axe)

- **`web/js/learn_data.js`:** Replaced broken `https://ndma.gov.in/Natural-Hazards/Floods` (404) with verified `https://sachet.ndma.gov.in/` (HTTP 200, carries official Do's & Don'ts + CAP alerts) alongside `https://ndma.gov.in/` (200), and replaced TLS-failing `https://indiawris.gov.in/wris/` with `https://cwc.gov.in/` (200, valid SSL) + `https://ffs.india-water.gov.in/` (200). Confirmed `https://open-meteo.com/en/docs/flood-api` (200), `https://mausam.imd.gov.in/` (200), and `https://github.com/Soumadipta-Konar/jalsanket/blob/main/docs/model_card.md` (200) match their card summaries (`lastChecked: 2026-12-05`).
- **`web/index.html`:** Updated `A-` / `A` / `A+` `aria-label` attributes (`A- decrease text size`, `A default text size`, `A+ increase text size`) — reducing serious/critical `axe-core` violations on mobile 390px to **0**.
- **`app/services/auth_service.py` & `app/main.py`:** Added per-token `jti`, server-side revocation on logout and login (`verify_otp`), strict whitelist role capping in `verify_token()`, proxy-safe `_client_ip()`, 512 KB `HTTP 413` body-size middleware guard, and Google Fonts `connect-src` allowance.
- **`app/schemas.py`, `app/services/subscriber_service.py`, `web/js/app.js`:** Blocked `<`, `>`, `javascript:`, and formula prefixes in API inputs; added `'` formula-prefix escaping in `export_csv()` (while preserving valid `+\d+` phone numbers); added `escapeHtml()` around DOM template interpolations.
- **`render.yaml`:** Documented `ENVIRONMENT=production`, `SUPERADMIN_WHITELIST_EMAILS`, `ALLOW_ORIGINS`, and `DAILY_SMS_CAP`.
- **`tests/test_security.py` & `tests/test_e2e_mobile.py`:** Added automated regression tests covering every security finding above plus `axe-playwright-python` enforcement (`37/37 passed`).

---

## 4. What Could Not Be Verified / Remains Open

1. **Render Persistent Storage Across Container Restarts (`plan: free`):**
   - Verified locally that SQLite (`data/jalsanket.db`) survives process recreation (`test_sqlite_persistence_survives_instance_recreation`).
   - However, **Render's free web service tier (`plan: free` in `render.yaml`) has an ephemeral filesystem** with no mounted persistent disk. Live `GET /api/forecasts/snapshots` on Render returned 4 rows timestamped `2026-12-05T13:13:57Z` created by our audit fetch — meaning snapshots, subscribers, and alert logs on Render Free Tier **will wipe on service restart/redeploy** until upgraded to a paid Render Disk (`disk:` in `render.yaml`) or external Postgres/LibSQL database.
2. **Scheduled Daily Refresh Workflow Run History:**
   - `.github/workflows/daily_refresh.yml` exists on branch `v2` (`01:30 UTC` / `07:00 IST`), not yet merged into default branch `main`, so automated multi-day GitHub Actions cron history could not yet be observed.
3. **Live Operator OTP Sign-In & Real Carrier SMS on Render:**
   - Full live OTP login on `https://jalsanket.onrender.com` was not executed because production `ADMIN_WHITELIST_EMAILS` / `SMTP_*` secrets belong to deployment configuration; Twilio/MSG91 live SMS dispatch was tested exclusively via mocked HTTP tests (`test_twilio_real_sms_http_integration`).
4. **Offline Sub-Asset Fonts & CDN Tiles:**
   - Full Service Worker offline caching of shell + API fallback was verified on Chrome (`test_e2e_mobile.py` & live CDP test), whereas external OpenStreetMap tiles and Google Fonts remain unavailable offline by design.
