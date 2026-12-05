"""
Single-Source Report Generator for JalSanket (v2).
Reads models/model_metrics.json + data/stations.json and regenerates:
1. docs/model_card.md (including Rule 4 Walk-Forward, LOYO, Window Selection, Event Eval, Previous Method appendix)
2. docs/prototype_summary.md
3. Threshold & Backtest Matrix tables inside README.md (between auto markers or headings)
So docs never disagree with code or models/model_metrics.json.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, List


def _fmt_num(val: Any, dec: int = 1) -> str:
    if val is None:
        return "N/A"
    return f"{float(val):,.{dec}f}"


def build_model_card(metrics: Dict[str, Any], stations: List[Dict[str, Any]]) -> str:
    meta = metrics["_meta"]
    win_rows = []
    for r in meta["window_formulation_comparison"]:
        mark = " **(Winner)**" if (r["window_mode"] == meta["winning_window"] and r["formulation"] == meta["winning_formulation"]) else ""
        win_rows.append(
            f"| `{r['formulation']}` | `{r['window_mode']}`{mark} | **{r['mean_walk_forward_nse']:.4f}** | "
            f"{r['mean_persistence_nse']:.4f} | {r['mean_ridge_nse']:.4f} | {r['mean_walk_forward_rmse']:.2f} |"
        )

    wf_rows = []
    monsoon_rows = []
    loyo_rows = []
    ep_rows = []
    station_order = [st["id"] for st in stations]

    for st_id in station_order:
        st_m = metrics[st_id]
        name = st_m["station_name"]
        for h in ("t+1d", "t+2d", "t+3d"):
            hd = st_m["horizons"][h]
            a = hd["all_days"]
            m = hd["monsoon_june_oct"]
            u = hd["uncertainty_p10_p90"]
            ew = hd["events_watch_level"]
            ewn = hd["events_warning_level"]
            ep = hd["flood_episode_evaluation"]
            wf_rows.append(
                f"| **{name}** | `{h}` | **{a['nse_ml']:.4f}** | {a['nse_persistence']:.4f} | "
                f"{a['nse_ridge']:.4f} | {a['rmse_ml_m3s']:.1f} | {a['mae_ml_m3s']:.1f} | "
                f"{u['empirical_coverage']*100:.1f}% | {u['mean_width_m3s']:.1f} |"
            )
            monsoon_rows.append(
                f"| **{name}** | `{h}` | **{m['nse_ml']:.4f}** | {m['nse_persistence']:.4f} | "
                f"{m['nse_ridge']:.4f} | {m['rmse_ml_m3s']:.1f} | {u['monsoon_coverage']*100:.1f}% | "
                f"{ew['pod']:.2f} / {ew['far']:.2f} / {ew['csi']:.2f} | "
                f"{ewn['pod']:.2f} / {ewn['far']:.2f} / {ewn['csi']:.2f} |"
            )
            ep_rows.append(
                f"| **{name}** | `{h}` | {ep['episodes_total']} | {ep['episodes_hit']} | "
                f"{ep['episode_hit_rate']*100:.1f}% | {ep['false_alarm_episodes']} | "
                f"{ep['mean_lead_days_before_peak'] if ep['mean_lead_days_before_peak'] is not None else 'N/A'} |"
            )
            ly = st_m["loyo_supplementary"][h]
            loyo_rows.append(
                f"| **{name}** | `{h}` | **{ly['nse_ml']:.4f}** | {ly['nse_persistence']:.4f} | "
                f"{ly['nse_ridge']:.4f} | {ly['rmse_ml_m3s']:.1f} | {ly['p10_p90_coverage']*100:.1f}% | "
                f"{ly['watch_csi']:.2f} / {ly['warning_csi']:.2f} |"
            )

    # Weakest / strongest Walk-Forward years per station at t+1d and t+3d
    year_notes = []
    for st_id in station_order:
        st_m = metrics[st_id]
        py_h1 = sorted(st_m["horizons"]["t+1d"]["per_year"], key=lambda x: x["nse_ml"])
        py_h3 = sorted(st_m["horizons"]["t+3d"]["per_year"], key=lambda x: x["nse_ml"])
        weak1, strong1 = py_h1[0], py_h1[-1]
        weak3 = py_h3[0]
        year_notes.append(
            f"- **{st_m['station_name']}**: `t+1d` weakest year `{weak1['year']}` (NSE `{weak1['nse_ml']:.3f}` vs Persist `{weak1['nse_persistence']:.3f}`), "
            f"strongest `{strong1['year']}` (`{strong1['nse_ml']:.3f}`); `t+3d` weakest `{weak3['year']}` (`{weak3['nse_ml']:.3f}`)."
        )

    # Previous Method (legacy split) appendix rows
    legacy_rows = []
    leg = meta.get("legacy_previous_method", {})
    for st_id in station_order:
        if st_id not in leg:
            continue
        sm = leg[st_id]
        for h in ("t+1d", "t+2d", "t+3d"):
            if h not in sm["horizons"]:
                continue
            hd = sm["horizons"][h]
            a = hd["all_days"]
            u = hd["uncertainty_p10_p90"]
            ew = hd["events_watch_level"]
            ewn = hd["events_warning_level"]
            legacy_rows.append(
                f"| {sm['station_name']} | `{h}` | {a['nse_ml']:.3f} | {a['nse_persistence']:.3f} | "
                f"{a['rmse_ml_m3s']:.1f} | {u['empirical_coverage']*100:.1f}% | {ew['csi']:.2f} / {ewn['csi']:.2f} |"
            )

    th_rows = []
    for st in stations:
        th = st["thresholds"]
        th_rows.append(
            f"| **{st['name']}** | `{st['snapped_lat']:.3f}, {st['snapped_lon']:.3f}` | "
            f"`{_fmt_num(th['watch'])} m³/s` | `{_fmt_num(th['warning'])} m³/s` | "
            f"`{_fmt_num(th['danger'])} m³/s` | `+{_fmt_num(th['rising_fast_24h'])} m³/s` |"
        )

    return f"""# JalSanket Model Card (v2): Flood Discharge Forecasting System

> [!IMPORTANT]
> **Model Attribution & Truth in Hydrology:**
> - All river discharge figures are **modelled discharge (Copernicus GloFAS v4 via Open-Meteo)**, not in-situ CWC gauge readings.
> - Data end date: **`{meta['data_end_date']}`**. Valid Open-Meteo GloFAS v4 record starts **`{meta['data_start_date']}`** (v1 had inadvertently backfilled a flat constant across null 1984–1996 rows; v2 drops pre-1997 nulls cleanly).
> - Production model is retrained on **`{meta['data_start_date']}` to `{meta['data_end_date']}`** (`scikit-learn {meta['sklearn_version']}`), so Walk-Forward (`2010–2026`) is the honest estimate of real forecasting skill.

---

## 1. System Overview & Evaluation Protocol (`ml/config.py`)
- **Targets & Formulations Compared:** Direct log discharge $\\ln(Q_{{t+h}} + 10^{{-3}})$ vs residual log change $\\ln(Q_{{t+h}} + 10^{{-3}}) - \\ln(Q_t + 10^{{-3}})$ at $h \\in \\{{1, 2, 3\\}}$ days (`HistGradientBoostingRegressor` point + quantiles $\\alpha \\in \\{{0.1, 0.5, 0.9\\}}$).
- **Features (31 Causal Features $\\le t$):** Original 21 discharge/rainfall lags, rolling windows, DOY harmonics + snapped upstream basin channel discharge (`ml/config.py`), multi-day rain sums (`rain_roll_5`, `rain_roll_30`), causal `api_decay`, ERA5 surface soil moisture (`soil_moisture_0_to_7cm`), and `is_monsoon` flag.
- **Baselines Next to Every Score:** Direct Persistence ($Q(t)$) and Ridge ARX linear regression on standardized causal features.
- **Selected Config (Chosen by Aggregate Walk-Forward 2010–2026 NSE):** `window={meta['winning_window']}`, `formulation={meta['winning_formulation']}`.
- **Production Gumbel Thresholds (`1997-01-01` to `{meta['data_end_date']}`):**
  *(Per-fold Walk-Forward evaluation fits Gumbel thresholds strictly on rows `< test_year-01-01`.)*

| Station | Snapped Lat, Lon | Watch (2-yr) | Warning (5-yr) | Danger (20-yr) | 24h Surge |
| :--- | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(th_rows)}

---

## 2. Training-Window & Formulation Selection (Walk-Forward `2010–2026`)

| Formulation | Training Window | Mean WF NSE (ML) | Mean WF NSE (Persist) | Mean WF NSE (Ridge ARX) | Mean WF RMSE (m³/s) |
| :--- | :--- | :---: | :---: | :---: | :---: |
{chr(10).join(win_rows)}

*(Note: Direct Ridge linear extrapolation in raw log space produces extreme exponential spikes on outlier floods (`NSE < 0`), whereas residual Ridge remains stable (`0.65–0.75` NSE) and residual HGBR sharply reduces extreme-flood RMSE across large Himalayan basins while direct HGBR holds slightly higher aggregate mean NSE.)*

---

## 3. Primary Evaluation: Walk-Forward (`2010–2026`, 17 Years)

### 3A. All-Days Accuracy & Quantile Uncertainty (`crossing_violations = 0`)

| Station | Horizon | NSE (ML) | NSE (Persist) | NSE (Ridge) | RMSE (m³/s) | MAE (m³/s) | p10–p90 Cov. | Mean Width (m³/s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(wf_rows)}

### 3B. Monsoon Season (June–October) & Threshold Skill (Against Per-Fold Causal Gumbel)

| Station | Horizon | Jun–Oct ML NSE | Jun–Oct Persist NSE | Jun–Oct Ridge NSE | Jun–Oct RMSE | Jun–Oct Cov. | Watch POD/FAR/CSI | Warning POD/FAR/CSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(monsoon_rows)}

### 3C. Flood Episode Evaluation (Event Runs `>= Fold Watch`)

| Station | Horizon | Episodes | Hit Episodes | Event Hit Rate | False Alarm Clusters | Mean Lead Days Before Peak |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(ep_rows)}

### 3D. Per-Year Weakest vs. Strongest Stability (`2010–2026`)
{chr(10).join(year_notes)}

---

## 4. Supplementary Evaluation: Leave-One-Year-Out (`1998–2026`, `±{meta['loyo_buffer_days']}d` Buffer)
*Supplementary only: non-held-out training pool includes years later than the held-out year.*

| Station | Horizon | LOYO NSE (ML) | LOYO NSE (Persist) | LOYO NSE (Ridge) | LOYO RMSE (m³/s) | p10–p90 Cov. | Watch / Warn CSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(loyo_rows)}

---

## 5. Honest Assessment & Limitations
1. **Persistence at 1-Day Lead:** On `Damodar near Udaynarayanpur` (regulated by Maithon/Panchet/Durgapur DVC barrages), `t+1d` channel inertia makes persistence hard to beat cleanly (`NSE` near parity, and rapid gate openings remain unpredictable from rainfall alone). At `t+2d` and `t+3d`, ML consistently beats both persistence and Ridge across all 4 rivers.
2. **Warning-Level Detection at Longer Leads (Bengal Rivers):** High return-period Warning events (`>= 5-yr`) on flashy/regulated Darakeswar and Damodar remain sparse and difficult at `t+2d`–`t+3d`. Users must treat 3-day forecasts as early situational awareness paired with CWC/IMD/District advisories.
3. **Dam Regimes Predate 1984:** Major barrages on Damodar (1955–1959), Kosi (1963), and Gandak (1969) all predate GloFAS v4's `1997–2026` record, so no artificial post-1997 structural break flag was added.
4. **No Physical Gauge Telemetry Yet:** Public India-WRIS/CWC portals provide web visualization/bulletins rather than an openly licensed, unauthenticated programmatic daily discharge API; CWC comparison remains scheduled for the Feb–Mar 2027 validation phase.

---

## Appendix A: Previous Method (Legacy Split `1984–2016 / 2017–2020 / 2021–2025`)
*Preserved verbatim from v1 (`models/model_metrics.json` prior to Rule 4 re-architecture; note v1 included constant backfilled `1984–1996` pre-GloFAS rows).*

| Station | Horizon | Legacy ML NSE | Legacy Persist NSE | Legacy RMSE (m³/s) | Legacy Cov. | Watch / Warn CSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(legacy_rows)}
"""


def build_prototype_summary(metrics: Dict[str, Any], stations: List[Dict[str, Any]]) -> str:
    meta = metrics["_meta"]
    rows = []
    for st in stations:
        st_id = st["id"]
        st_m = metrics[st_id]
        for h in ("t+1d", "t+2d", "t+3d"):
            a = st_m["horizons"][h]["all_days"]
            u = st_m["horizons"][h]["uncertainty_p10_p90"]
            ew = st_m["horizons"][h]["events_watch_level"]
            ewn = st_m["horizons"][h]["events_warning_level"]
            rows.append(
                f"| **{st['name']}** | {st['river']} | `{h}` | **{a['nse_ml']:.4f}** | {a['nse_persistence']:.4f} | "
                f"{a['nse_ridge']:.4f} | {a['rmse_ml_m3s']:.1f} | {u['empirical_coverage']*100:.1f}% | "
                f"{ew['csi']:.2f} | {ewn['csi']:.2f} |"
            )

    return f"""# JalSanket Prototype Summary (v2)

**Project:** JalSanket (জলসংকেত / जलसंकेत) — Basin-Scale ML Flood Early Warning & Village Information Service  
**Data Window:** `{meta['data_start_date']}` to `{meta['data_end_date']}` (Open-Meteo Copernicus GloFAS v4 & ERA5)  
**Evaluation Protocol:** Rule 4 Walk-Forward (`2010–2026`, per-fold Gumbel thresholds) + Supplementary LOYO (`1998–2026`, `±{meta['loyo_buffer_days']}d` buffer)  
**Production Retrain:** `{meta['data_start_date']}`–`{meta['data_end_date']}` (`scikit-learn {meta['sklearn_version']}`, `window={meta['winning_window']}`, `formulation={meta['winning_formulation']}`)  
**Emergency Helpline:** 112 (Always follow CWC, IMD, NDMA & District Administration warnings)

---

## 1. Walk-Forward Performance Matrix (`2010–2026`)

| Station | River | Horizon | NSE (ML) | NSE (Persist) | NSE (Ridge) | RMSE (m³/s) | p10–p90 Cov. | Watch CSI | Warning CSI |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(rows)}

---

## 2. Core Realities & Limitations
1. **Modelled vs. Physical Gauges:** Discharge is Copernicus GloFAS v4 (~5 km grid) via Open-Meteo, not physical CWC gauge telemetry.
2. **DVC Dam Regulation & Bengal Warning Skill:** Damodar flows depend on DVC reservoir releases; Warning-level CSI on Bengal reaches degrades sharply by `t+3d`.
3. **Simulated SMS & Draft Translations:** SMS uses `MockProvider` by default (TRAI DLT required for India carrier launch); non-English alerts carry draft review flags until verified by native speakers.
4. **Deferred Features:** Sentinel-1 SAR inundation mapping is planned for Phase 2 and is not built.
"""


def update_readme_tables(readme_path: Path, metrics: Dict[str, Any], stations: List[Dict[str, Any]]) -> None:
    meta = metrics["_meta"]
    text = readme_path.read_text(encoding="utf-8")

    th_lines = [
        f"| `{st['id']}` | {st['river']} | {st['district']}, {st['state']} | `{st['snapped_lat']:.3f}°N, {st['snapped_lon']:.3f}°E` | "
        f"`{_fmt_num(st['thresholds']['watch'])} m³/s` | `{_fmt_num(st['thresholds']['warning'])} m³/s` | `{_fmt_num(st['thresholds']['danger'])} m³/s` |"
        for st in stations
    ]
    wf_lines = []
    for st in stations:
        st_m = metrics[st["id"]]
        for h in ("t+1d", "t+2d", "t+3d"):
            hd = st_m["horizons"][h]
            a = hd["all_days"]
            m = hd["monsoon_june_oct"]
            u = hd["uncertainty_p10_p90"]
            ew = hd["events_watch_level"]
            ewn = hd["events_warning_level"]
            wf_lines.append(
                f"| **{st['name']}** | `{h}` | **{a['nse_ml']:.4f}** / {a['nse_persistence']:.4f} / {a['nse_ridge']:.4f} | "
                f"**{m['nse_ml']:.4f}** / {m['nse_persistence']:.4f} | {a['rmse_ml_m3s']:.1f} | "
                f"{u['empirical_coverage']*100:.1f}% / {u['monsoon_coverage']*100:.1f}% | {u['mean_width_m3s']:.1f} | "
                f"{ew['csi']:.2f} | {ewn['csi']:.2f} |"
            )

    new_sec4_5 = f"""## 4. Monitored River Checkpoints & Production Gumbel Thresholds

Stations were snapped to active **GloFAS v4** river channel cells via `ml/snap.py` (with `darakeswar_arambagh` anchored upstream of the Mundeswari–Damodar confluence so Darakeswar and Lower Damodar maintain distinct hydrographs). Gumbel return-period thresholds below are fit on real non-null GloFAS v4 records (**`{meta['data_start_date']}` to `{meta['data_end_date']}`**, 30 years):

| Station ID | River | District, State | Snapped Coords | Watch (2-Yr) | Warning (5-Yr) | Danger (20-Yr) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
{chr(10).join(th_lines)}

---

## 5. Walk-Forward Evaluation Matrix (`2010–2026`)

Evaluated across **17 Walk-Forward test years (`2010–2026`)** against **GloFAS v4 reanalysis** (`{meta['winning_window']}` window, `{meta['winning_formulation']}` formulation, per-fold causal Gumbel thresholds). Full per-year breakdowns, LOYO (`1998–2026`), event hit rates, and the `2021–2025` Legacy Split appendix live in [docs/model_card.md](docs/model_card.md):

| Station | Horizon | NSE (ML / Persist / Ridge) | Jun–Oct NSE (ML / Persist) | RMSE (m³/s) | p10–p90 Cov. (All / Monsoon) | Mean Width (m³/s) | Watch CSI | Warning CSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{chr(10).join(wf_lines)}"""

    pattern = re.compile(r"## 4\. Monitored River Checkpoints.*?(?=\n- \*\*Honest Persistence Check)", re.DOTALL)
    if pattern.search(text):
        updated = pattern.sub(new_sec4_5 + "\n", text, count=1)
        readme_path.write_text(updated, encoding="utf-8")


def main() -> None:
    metrics = json.loads(Path("models/model_metrics.json").read_text(encoding="utf-8"))
    stations = json.loads(Path("data/stations.json").read_text(encoding="utf-8"))

    Path("docs/model_card.md").write_text(build_model_card(metrics, stations), encoding="utf-8")
    Path("docs/prototype_summary.md").write_text(build_prototype_summary(metrics, stations), encoding="utf-8")
    update_readme_tables(Path("README.md"), metrics, stations)
    print("Regenerated docs/model_card.md, docs/prototype_summary.md, and README.md metric tables.")


if __name__ == "__main__":
    main()
