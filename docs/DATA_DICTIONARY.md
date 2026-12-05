# JalSanket Data Dictionary & Provenance (v2)

## 1. Hydrometeorological Model Inputs & Targets (`ml/fetch.py`, `ml/features.py`)

| Column / Artifact | Source | Units | Notes & Honest Caveats |
| :--- | :--- | :--- | :--- |
| `river_discharge` | Copernicus GloFAS v4 via Open-Meteo Flood API (`https://flood-api.open-meteo.com/v1/flood`) | `m³/s` | **Modelled discharge on ~0.05° (~5 km) grid — NOT physical CWC gauge observations.** Non-null records begin `1997-01-01` (pre-1997 Open-Meteo Flood returns null and is excluded in v2). |
| `upstream_discharge` | Open-Meteo Flood API at upstream river channel coordinates (`ml/config.py`) | `m³/s` | Upstream cell identified via 5x5 GloFAS channel flow accumulation check. Falls back safely to local discharge when unavailable. |
| `precipitation_sum` | Open-Meteo ERA5 Reanalysis / Forecast Archive (`https://archive-api.open-meteo.com/v1/archive`) | `mm/day` | Daily total rainfall over station grid cell. |
| `soil_moisture` | Open-Meteo ERA5 `soil_moisture_0_to_7cm_mean` | `m³/m³` | Topsoil volumetric moisture proxy for runoff readiness; filled to zero only where missing. |
| `q_t-k`, `q_roll*`, `api_decay` | Derived causally in `ml/features.py` | `m³/s` / index | Strict causal computation (`<= t`): lagged flows (`0..7d`), antecedent precipitation decay index (`0.85` decay), seasonality (`sin/cos` DOY, `is_monsoon`). |
| `y_t+1`, `y_t+2`, `y_t+3` | Observed GloFAS `river_discharge` at `t + h` | `m³/s` | Training/evaluation reference target is GloFAS reanalysis, not CWC gauge data. |

---

## 2. Model-Relative Return-Period Thresholds (`data/thresholds.json`)

Fitted via Gumbel Type-I method of moments over **1997–2026 annual maximum modelled discharges**:
- **Watch (`watch`):** 2-year modelled return period (`p = 0.50`)
- **Warning (`warning`):** 5-year modelled return period (`p = 0.80`)
- **Danger (`danger`):** 20-year modelled return period (`p = 0.95`)
- **Rising Fast (`rising_fast_24h`):** 95th percentile positive 24h discharge jump across monsoon/historical record.

Superadmins can persist temporary manual operational overrides in SQLite (`threshold_overrides`) with audit notes via `PUT /api/stations/{station_id}/thresholds`.

---

## 3. SQLite Schema (`app/db.py`, `schema_migrations` v1 & v2)

- **`subscribers`**: Registered officer/pilot test contacts (`id`, `name`, `phone` E.164 deduplicated, `station_id`, `village`, `language`, `opted_out`, `created_at`).
- **`alerts_log`**: Alert dispatch audit ledger (`message_id`, `timestamp`, `provider`, `recipient`, `station_id`, `village`, `river`, `level`, `language`, `segments`, `encoding`, `message`, `dry_run`, `status`, `delivery_status`, `forecast_asof`, `verified_after_72h`, `actual_peak_m3s`, `error`).
- **`forecast_snapshots`**: Forward-looking daily comparison snapshots (`issue_date`, `station_id`, `alert_level`, `jalsanket_3d_json`, `glofas_3d_json`, `feed_source`).
- **`template_versions`**: Multilingual SMS template versions & `review_status` (`draft` vs `native_reviewed`).
- **`threshold_overrides`**: Station threshold overrides applied on startup/runtime.
- **`rate_limits`**: Authentication sliding-window tracking table.
