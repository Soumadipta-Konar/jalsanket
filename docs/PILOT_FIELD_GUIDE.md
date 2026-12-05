# JalSanket 2027 Monsoon Pilot Field Guide

**Scope:** Community consultation protocol prior to any live village rollout in Arambagh/Udaynarayanpur (West Bengal) and Kursela/Dumariyaghat (Bihar).

> **Honest Pre-Condition:** No field pilot has been conducted as of December 2026. All village entries, SMS translations (`Draft`), shelters, and routes require in-person verification with Block/Panchayat officials and local speakers before active use.

---

## Pre-Pilot Checklist (`[TO VERIFY]` Before 2027 Monsoon)

1. **Replace Approximate Coordinates & Example Villages:**
   - [ ] Verify exact Gram Panchayat / ward names affected by Darakeswar, Lower Damodar, Kosi, and Gandak overflows.
   - [ ] Document local distance and elevation relative to the nearest **CWC physical gauge station** (`https://ffs.india-water.gov.in/`).
2. **Verify Non-Digital & Shelter Plans (`2027 Pilot Field Sheet` in App):**
   - [ ] `[TO VERIFY]` Record official District Magistrate / SDMA control-room phone numbers (`wbdmd.gov.in` and `bsdma.org` were unreachable from automated verification on 2026-12-05).
   - [ ] `[TO VERIFY]` Inspect 2–3 physical flood shelters / elevated pucca schools per Gram Panchayat and document which access road floods first.
   - [ ] `[TO VERIFY]` Identify Gram Panchayat / ASHA / school teacher volunteers who will announce alerts verbally (loudspeaker / bell / door-to-door) for households without active phones.
3. **Native-Speaker Message Review:**
   - [ ] Conduct read-aloud comprehension checks with native Bengali, Hindi, Bhojpuri, and Maithili speakers; mark reviewed templates as `native_reviewed` in Superadmin Template Manager.
4. **TRAI DLT Compliance & Dry Run:**
   - [ ] Complete TRAI DLT entity + template registration (`JLSNKT`).
   - [ ] Execute 7 days of `dry_run=true` drills before enabling live carrier dispatch.
   - [ ] Evaluate forecast snapshots after events via `GET /api/alerts/verification`.
