# JalSanket Privacy, Consent & Security Note (v2)

1. **Purpose Limitation:** Phone numbers stored in the directory (`subscribers`) are used solely to test or deliver flood alert notifications in the selected language and basin (`darakeswar_arambagh`, `damodar_udaynarayanpur`, `kosi_kursela`, `gandak_hajipur`).
2. **Opt-In & Opt-Out (`PATCH /api/subscribers/{id}/opt-out`):**
   - No pre-seeded personal phone numbers exist in the codebase or SQLite schema.
   - Subscribers flagged `opted_out = 1` are automatically skipped during `POST /api/alerts/broadcast`.
3. **Public Phone Masking:**
   - Unauthenticated `GET /api/alerts/log` strictly masks every recipient phone number (for example `+91****3210`). Full recipients are visible only to signed-in authenticated operators.
4. **Local-Only Preference Storage:**
   - Language choice (`jalsanket_ui_lang`), theme (`jalsanket_theme`), and saved vicinity (`jalsanket_my_village`) stay strictly on the user's device in `localStorage` and are never transmitted as user tracking identifiers.
5. **Authentication & Transport Security:**
   - Operator sign-in uses email whitelisting (`ADMIN_WHITELIST_EMAILS` / `SUPERADMIN_WHITELIST_EMAILS`), salted SHA-256 OTP verification with per-IP/per-email rate limiting (`429`), HMAC-SHA256 signed `HttpOnly` + `SameSite=Lax` cookies, CSRF double-submit tokens (`X-CSRF-Token`) on cookie writes, and CSP/frame/XSS defense headers.
   - Wait for human DLT entity approval and consent sign-off sheets before importing any real citizen phone numbers via `POST /api/subscribers/import`.
