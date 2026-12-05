# JalSanket Operational Runbook (v2)

**Emergency Fallback:** If JalSanket, Open-Meteo, or SMS gateways fail during flood season, direct field partners immediately to official bulletins (`https://ffs.india-water.gov.in/`, `https://mausam.imd.gov.in/`, `https://sachet.ndma.gov.in/`) and National Emergency Helpline **112**.

---

## 1. Starting the Service Locally

```powershell
.venv\Scripts\activate
python -m app.refresh_snapshots     # Refresh SQLite snapshots & web/data/fallback_snapshot.json
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In production (`ENVIRONMENT=production`), `AUTH_SECRET_KEY` MUST be set to a strong non-default secret; startup fails closed otherwise.

---

## 2. Database Backup, Restore & Export (`data/jalsanket.db`)

JalSanket stores subscribers, alerts, forecast snapshots, template versions, and threshold overrides in SQLite (`JALSANKET_DB_PATH`, default `data/jalsanket.db`) using WAL mode and versioned migrations (`schema_migrations`).

- **Create binary hot backup (`.db`):**
  ```powershell
  python -m app.db backup backups/jalsanket_YYYYMMDD.db
  ```
- **Export structured JSON snapshot of all tables:**
  ```powershell
  python -m app.db export backups/jalsanket_export_YYYYMMDD.json
  ```
- **Verify DB health via API:** `GET /healthz` (`db_ready: true`, `schema_version`) and `GET /api/status`.

---

## 3. Enabling Real SMS / Rotating Credentials

Currently **SMS delivery is simulated (`ALERT_PROVIDER=mock`)**. Enabling real SMS requires:

1. Register Principal Entity, Header (`JLSNKT` or approved 6-char ID), and DLT message templates on TRAI DLT portal before enabling `MSG91_ENABLED=true`.
2. Set `SUPERADMIN_WHITELIST_EMAILS` strictly to verified dispatch leads; leave review-only operators in `ADMIN_WHITELIST_EMAILS`.
3. Rotate `AUTH_SECRET_KEY` and provider tokens (`TWILIO_AUTH_TOKEN`, `MSG91_AUTH_KEY`) if compromised; existing cookie/Bearer sessions invalidate immediately upon `AUTH_SECRET_KEY` rotation.
4. Keep `DAILY_SMS_CAP` (default `100`) configured to prevent accidental SMS blasts or quota exhaustion.

---

## 4. Incident Procedures

- **Open-Meteo Unreachable (`502` or Stale Cache):**
  - Check `GET /api/status` (`data_fresh`, `forecast_age_hours`).
  - Frontend automatically falls back to `/data/fallback_snapshot.json` after 4.5s and shows a clear "cached snapshot (not guaranteed live)" banner.
  - Note that dispatch endpoints (`POST /api/alerts/send`, `/api/alerts/broadcast`) return `409 Conflict` when stored forecast data exceeds `MAX_FORECAST_AGE_HOURS` (`24h`) unless `allow_stale=true` is explicitly passed by Superadmin.
- **Model Retraining:**
  - Always define/inspect splits in `ml/config.py` first (`RUNBOOK` rule).
  - Run `python -m ml.fetch`, `python -m ml.thresholds`, `python -m ml.evaluate`, `python -m ml.generate_reports`, then verify zero `InconsistentVersionWarning` with `pytest tests/test_models.py tests/test_leakage.py`.
