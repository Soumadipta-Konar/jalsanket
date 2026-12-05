# JalSanket API Reference (Auto-Generated from OpenAPI)

Version: 2.0.0

## /
- **GET** — Index
## /api/alerts/broadcast
- **POST** — Broadcast Station Alerts
## /api/alerts/compose
- **POST** — Compose Alert Admin
## /api/alerts/log
- **GET** — Get Alerts Log
## /api/alerts/preview
- **POST** — Preview Alert
## /api/alerts/send
- **POST** — Send Alert
## /api/alerts/verification
- **GET** — Get Alert Verification
## /api/auth/logout
- **POST** — Auth Logout
## /api/auth/me
- **GET** — Auth Me
## /api/auth/request-otp
- **POST** — Auth Request Otp
## /api/auth/verify-otp
- **POST** — Auth Verify Otp
## /api/config
- **GET** — Get System Config
## /api/forecasts/snapshots
- **GET** — Get Forecast Snapshots
## /api/metrics
- **GET** — Get Metrics
## /api/metrics/summary
- **GET** — Get Metrics Summary
## /api/providers/status
- **GET** — Get Providers Status
## /api/station/{station_id}/live
- **GET** — Get Station Live
## /api/station/{station_id}/replay
- **GET** — Get Station Replay
## /api/stations
- **GET** — Get Stations
## /api/stations/{station_id}/thresholds
- **PUT** — Update Station Thresholds
## /api/status
- **GET** — Get Operational Status
## /api/subscribers
- **GET** — List Subscribers
- **POST** — Add Subscriber
## /api/subscribers/export
- **GET** — Export Subscribers Csv
## /api/subscribers/import
- **POST** — Import Subscribers Csv
## /api/subscribers/{sub_id}
- **DELETE** — Remove Subscriber
## /api/subscribers/{sub_id}/opt-out
- **PATCH** — Set Subscriber Opt Out
## /api/templates
- **GET** — List Alert Templates
- **PUT** — Update Alert Template
## /api/templates/{level}/{language}/history
- **GET** — Get Alert Template History
## /api/webhooks/sms
- **POST** — Sms Delivery Webhook
## /healthz
- **GET** — Health Check
## /manifest.webmanifest
- **GET** — Pwa Manifest
## /sw.js
- **GET** — Pwa Service Worker
