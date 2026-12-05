# JalSanket Prototype Summary (v2)

**Project:** JalSanket (জলসংকেত / जलसंकेत) — Basin-Scale ML Flood Early Warning & Village Information Service  
**Data Window:** `1997-01-01` to `2026-12-04` (Open-Meteo Copernicus GloFAS v4 & ERA5)  
**Evaluation Protocol:** Rule 4 Walk-Forward (`2010–2026`, per-fold Gumbel thresholds) + Supplementary LOYO (`1998–2026`, `±14d` buffer)  
**Production Retrain:** `1997-01-01`–`2026-12-04` (`scikit-learn 1.7.2`, `window=all_history`, `formulation=direct`)  
**Emergency Helpline:** 112 (Always follow CWC, IMD, NDMA & District Administration warnings)

---

## 1. Walk-Forward Performance Matrix (`2010–2026`)

| Station | River | Horizon | NSE (ML) | NSE (Persist) | NSE (Ridge) | RMSE (m³/s) | p10–p90 Cov. | Watch CSI | Warning CSI |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Darakeswar at Arambagh** | Darakeswar | `t+1d` | **0.9307** | 0.8892 | -155.8365 | 21.9 | 84.4% | 0.66 | 0.00 |
| **Darakeswar at Arambagh** | Darakeswar | `t+2d` | **0.8052** | 0.7019 | -111.9960 | 36.7 | 81.3% | 0.17 | 0.00 |
| **Darakeswar at Arambagh** | Darakeswar | `t+3d` | **0.7121** | 0.5657 | -62.3738 | 44.6 | 80.3% | 0.00 | 0.00 |
| **Damodar near Udaynarayanpur** | Damodar | `t+1d` | **0.9850** | 0.9775 | -154.3189 | 40.5 | 84.5% | 0.81 | 0.33 |
| **Damodar near Udaynarayanpur** | Damodar | `t+2d` | **0.9619** | 0.9312 | -374.3391 | 64.7 | 82.8% | 0.69 | 0.17 |
| **Damodar near Udaynarayanpur** | Damodar | `t+3d` | **0.9247** | 0.8798 | -370.8460 | 90.9 | 81.3% | 0.55 | 0.00 |
| **Kosi near Kursela** | Kosi | `t+1d` | **0.9983** | 0.9970 | 0.9167 | 629.9 | 84.5% | 0.92 | 0.57 |
| **Kosi near Kursela** | Kosi | `t+2d` | **0.9946** | 0.9890 | 0.8944 | 1115.3 | 82.4% | 0.79 | 0.26 |
| **Kosi near Kursela** | Kosi | `t+3d` | **0.9884** | 0.9779 | 0.8799 | 1638.9 | 80.6% | 0.64 | 0.15 |
| **Gandak at Hajipur** | Gandak | `t+1d` | **0.9974** | 0.9968 | 0.9203 | 631.5 | 86.2% | 0.93 | 0.56 |
| **Gandak at Hajipur** | Gandak | `t+2d` | **0.9939** | 0.9882 | 0.9136 | 962.3 | 83.6% | 0.84 | 0.38 |
| **Gandak at Hajipur** | Gandak | `t+3d` | **0.9881** | 0.9762 | 0.9068 | 1343.2 | 80.8% | 0.73 | 0.18 |

---

## 2. Core Realities & Limitations
1. **Modelled vs. Physical Gauges:** Discharge is Copernicus GloFAS v4 (~5 km grid) via Open-Meteo, not physical CWC gauge telemetry.
2. **DVC Dam Regulation & Bengal Warning Skill:** Damodar flows depend on DVC reservoir releases; Warning-level CSI on Bengal reaches degrades sharply by `t+3d`.
3. **Simulated SMS & Draft Translations:** SMS uses `MockProvider` by default (TRAI DLT required for India carrier launch); non-English alerts carry draft review flags until verified by native speakers.
4. **Deferred Features:** Sentinel-1 SAR inundation mapping is planned for Phase 2 and is not built.
