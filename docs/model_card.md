# JalSanket Model Card: Flood Discharge Forecasting System

> [!IMPORTANT]
> **Model Attribution and Truth in Hydrology:**
> All river discharge figures in JalSanket are **modelled discharge (GloFAS via Open-Meteo)**, not in-situ gauge observations.
> Model backtests are performed strictly **against GloFAS reanalysis**, never against CWC physical gauges.
> Alert thresholds (Watch, Warning, Danger) are calculated via extreme-value theory (Gumbel distribution) on GloFAS annual maxima.

## 1. System Overview
- **Product**: Machine learning river discharge forecasting at 1, 2, and 3-day horizons for river basins in West Bengal and Bihar.
- **Target Variables**: Log-transformed river discharge $\ln(Q_{t+h} + 10^{-3})$ at horizons $h \in \{1, 2, 3\}$ days.
- **Model Architecture**: Direct multi-step `HistGradientBoostingRegressor` (scikit-learn) with squared-error loss for point predictions, and quantile loss ($\alpha \in \{0.1, 0.5, 0.9\}$) for uncertainty ribbons.
- **Baseline**: Direct Persistence model $\hat{Q}(t+h) = Q(t)$.
- **Data Integrity Guarantee**: Strict leak-free temporal splitting. Training features at day $t$ depend solely on data $\le t$.

## 2. Temporal Splitting Protocol
Temporal splits are used to prevent time-series data leakage:
- **Training Period**: 1984-01-01 to 2016-12-31 (~33 years)
- **Validation Period (Config Selection)**: 2017-01-01 to 2020-12-31 (4 years)
- **Final Pre-Test Fit**: 1984-01-01 to 2020-12-31 (Train + Val combined after selection)
- **Gumbel Threshold Calibration**: 1984-01-01 to 2020-12-31 (strictly pre-test; 37 annual maxima)
- **Out-of-Sample Test Period (Backtest)**: 2021-01-01 to 2025-12-31 (5 years, 1,823 evaluated test days)

## 3. Station Performance Matrix (Test Period 2021-2025)

### 3A. All Days Performance & Interval Width

| Station | River | Basin | Horizon | NSE (ML) | NSE (Persistence) | RMSE (m³/s) | MAE (m³/s) | p10-p90 Cov. | Mean Width (m³/s) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Darakeswar at Arambagh** | Darakeswar | Rupnarayan-Darakeswar Basin | t+1d | **0.900** | 0.872 | 31.0 | 7.0 | 78.7% | 34.6 |
| **Darakeswar at Arambagh** | Darakeswar | Rupnarayan-Darakeswar Basin | t+2d | **0.791** | 0.665 | 44.8 | 11.0 | 77.5% | 41.8 |
| **Darakeswar at Arambagh** | Darakeswar | Rupnarayan-Darakeswar Basin | t+3d | **0.696** | 0.519 | 54.1 | 14.3 | 75.5% | 36.7 |
| **Damodar near Udaynarayanpur** | Damodar | Lower Damodar Basin | t+1d | **0.971** | 0.976 | 68.5 | 17.9 | 81.6% | 165.4 |
| **Damodar near Udaynarayanpur** | Damodar | Lower Damodar Basin | t+2d | **0.939** | 0.929 | 99.1 | 29.4 | 77.7% | 203.3 |
| **Damodar near Udaynarayanpur** | Damodar | Lower Damodar Basin | t+3d | **0.900** | 0.876 | 127.2 | 40.9 | 77.7% | 212.7 |
| **Kosi near Kursela** | Kosi | Kosi Basin | t+1d | **0.999** | 0.997 | 563.1 | 252.4 | 83.3% | 9095.3 |
| **Kosi near Kursela** | Kosi | Kosi Basin | t+2d | **0.995** | 0.989 | 1104.8 | 494.6 | 84.2% | 8864.8 |
| **Kosi near Kursela** | Kosi | Kosi Basin | t+3d | **0.989** | 0.977 | 1602.7 | 743.6 | 82.8% | 7277.6 |
| **Gandak at Hajipur** | Gandak | Gandak Basin | t+1d | **0.998** | 0.996 | 532.0 | 212.8 | 83.5% | 4191.2 |
| **Gandak at Hajipur** | Gandak | Gandak Basin | t+2d | **0.994** | 0.987 | 970.2 | 401.5 | 81.3% | 4533.1 |
| **Gandak at Hajipur** | Gandak | Gandak Basin | t+3d | **0.986** | 0.974 | 1461.3 | 626.9 | 82.8% | 5263.4 |

### 3B. Monsoon Season Only (June–October) & Flood Event Skill

| Station | Horizon | Jun–Oct NSE (ML) | Jun–Oct NSE (Persist) | Jun–Oct RMSE | Jun–Oct MAE | Jun–Oct Cov. | Watch POD / FAR / CSI | Warning POD / FAR / CSI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Darakeswar at Arambagh** | t+1d | **0.864** | 0.825 | 46.8 | 15.3 | 76.3% | 0.67 / 0.14 / 0.60 | 0.67 / 0.33 / 0.50 |
| **Darakeswar at Arambagh** | t+2d | **0.717** | 0.540 | 67.5 | 24.1 | 74.8% | 0.43 / 0.14 / 0.40 | 0.00 / 0.00 / 0.00 |
| **Darakeswar at Arambagh** | t+3d | **0.582** | 0.337 | 81.9 | 31.5 | 74.8% | 0.34 / 0.17 / 0.32 | 0.00 / 0.00 / 0.00 |
| **Damodar near Udaynarayanpur** | t+1d | **0.962** | 0.968 | 104.8 | 39.2 | 81.6% | 0.96 / 0.02 / 0.94 | 0.76 / 0.20 / 0.64 |
| **Damodar near Udaynarayanpur** | t+2d | **0.920** | 0.907 | 151.3 | 64.1 | 79.1% | 0.93 / 0.02 / 0.90 | 0.32 / 0.20 / 0.30 |
| **Damodar near Udaynarayanpur** | t+3d | **0.867** | 0.835 | 194.7 | 89.5 | 79.6% | 0.87 / 0.03 / 0.85 | 0.05 / 0.00 / 0.05 |
| **Kosi near Kursela** | t+1d | **0.997** | 0.992 | 858.8 | 541.5 | 81.7% | 0.99 / 0.01 / 0.97 | 0.83 / 0.06 / 0.79 |
| **Kosi near Kursela** | t+2d | **0.986** | 0.971 | 1684.6 | 1068.4 | 81.4% | 0.95 / 0.05 / 0.90 | 0.72 / 0.19 / 0.62 |
| **Kosi near Kursela** | t+3d | **0.971** | 0.942 | 2444.0 | 1609.7 | 78.6% | 0.91 / 0.08 / 0.84 | 0.56 / 0.23 / 0.48 |
| **Gandak at Hajipur** | t+1d | **0.996** | 0.992 | 815.5 | 471.1 | 83.1% | 0.95 / 0.01 / 0.94 | 0.79 / 0.12 / 0.72 |
| **Gandak at Hajipur** | t+2d | **0.986** | 0.971 | 1487.7 | 895.9 | 80.5% | 0.95 / 0.04 / 0.92 | 0.76 / 0.18 / 0.65 |
| **Gandak at Hajipur** | t+3d | **0.967** | 0.942 | 2245.2 | 1401.4 | 79.6% | 0.91 / 0.06 / 0.85 | 0.55 / 0.33 / 0.43 |

## 4. Honest Assessment: Model vs Persistence Baseline
In river hydrology, persistence ($Q_{t+h} = Q_t$) is a strong baseline at 1-day lead time due to channel routing inertia.

- **1-Day Lead Time (t+1d)**: ML trails persistence on Damodar near Udaynarayanpur (`0.971` vs `0.976`) and leads on Darakeswar at Arambagh (`0.900` vs `0.872`), Kosi near Kursela (`0.999` vs `0.997`), Gandak at Hajipur (`0.998` vs `0.996`).
- **2-Day and 3-Day Lead Times (t+2d, t+3d)**: ML outperforms persistence on 8/8 station-horizon pairs across all 4 stations.
- **Calibrated & Non-Crossing Uncertainty Bounds**: Enforcing monotonic ordering ($p_{10} \le \hat{y} \le p_{90}$) yields zero crossing violations and empirical coverage of **75.5%–84.2%** across all days.

## 5. Known Limitations & Roadmap
1. **GloFAS Spatial Resolution (~5 km)**: Global grids cannot resolve localized embankment breaches, rapid convective flash floods, or intra-village topography.
2. **Dam Operations / Human Regulation**: Lower Damodar flows are regulated by DVC reservoirs (Maithon, Panchet, Durgapur); unannounced gate releases cause prediction lag.
3. **No Historical Operational GloFAS Archive via Open-Meteo**: Open-Meteo's historical Flood API serves GloFAS reanalysis, not archived past 1–3 day operational GloFAS forecast issuances; therefore historical backtesting compares against persistence on reanalysis, while prospective live logging tracks future GloFAS-vs-JalSanket comparisons.
4. **Absence of Real-time CWC Gauges & Live SMS**: CWC physical gauge telemetry, Sentinel-1 SAR inundation mapping, and TRAI DLT commercial SMS registration belong to the proposed pilot/Phase 2 roadmap.