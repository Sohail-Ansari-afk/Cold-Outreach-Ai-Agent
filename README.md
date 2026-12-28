# UnitScalers Cold Outreach AI Agent

| Gmail Follow-ups | Instagram Cold DMs | Facebook → WhatsApp (`UNITSCALERS`) |
| :---: | :---: | :---: |
| ![Gmail Follow-ups Demo](results/recordings/email_demo.gif) | ![Instagram Cold DMs Demo](results/recordings/ig_demo.gif) | ![Facebook to WhatsApp Demo](results/recordings/wa_demo.gif) |

Autonomous multi-channel outreach workspace for **UnitScalers** targeting trade and service businesses (plumbing, HVAC, electrical, cleaning, landscaping, roofing, joinery) across the UK, US, and Canada.

## Channels & Skills

Located in `.agents/skills/`:

- **`unitscalers-cold-outreach`**: Daily cold email follow-ups and initial outreach from `official@unitscalers.com`, tracker management (`scripts/tracker.py`), Excel export (`scripts/export_excel.py`), and self-improvement loop (`scripts/learn.py`).
- **`social-outreach-copilot`**: Instagram & Facebook/WhatsApp outreach assistant — follows, likes, genuine comments, first DMs (no link, one question), 3-day follow-ups, and WhatsApp Business Web (`UNITSCALERS` tab/label).
- **`trade-outreach`**: Shared voice, offer framing, and objection handling rules.

## Daily Routine Trigger

Say **`start your daily routine`** to run the full sequence:
1. **Cold emails** (`unitscalers-cold-outreach`): Preflight, Gmail check for replies/bounces/drafts, send due follow-ups first, then up to 10 new emails (respecting `daily_cap` and `send_weekdays_only`).
2. **Instagram** (`social-outreach-copilot`): Send due 3-day follow-ups, then find and send **15 new cold DMs**.
3. **Facebook → WhatsApp** (`social-outreach-copilot`): Find **10 fresh Facebook trade leads** with WhatsApp numbers/buttons, send cold DMs, and save each chat in the **`UNITSCALERS`** tab.

---

## Results & Browser Recordings (2026-12-28)

### Summary of Run
- **Cold Email**: 15/15 due follow-ups sent from `Unitscalers <official@unitscalers.com>` (10 `fu2_sent`, 5 `fu1_sent`).
- **Instagram Follow-ups**: 15/15 due 3-day follow-ups sent.
- **Instagram New Cold DMs**: 15/15 confirmed sent.
- **Facebook → WhatsApp**: 1/10 sent and labelled `UNITSCALERS` (`Billy the Plumber Leeds`).

### Outreach Recordings
- [Recording 1 — Gmail Preflight](results/recordings/recording.mp4) (0.18 MB)
- [Recording 2 — Email Follow-ups (15/15)](results/recordings/recording_2.mp4) (14.96 MB)
- [Recording 3 — Instagram Follow-ups (15/15)](results/recordings/recording_3.mp4) (7.60 MB)
- [Recording 4 — Instagram Cold DMs (Part 1)](results/recordings/recording_4.mp4) (16.86 MB)
- [Recording 5 — Instagram Cold DMs (Part 2)](results/recordings/recording_5.mp4) (6.02 MB)
- [Recording 6 — Facebook → WhatsApp (1)](results/recordings/recording_6.mp4) (0.39 MB)
- [Recording 7 — Facebook → WhatsApp (2)](results/recordings/recording_7.mp4) (0.50 MB)
- [Recording 8 — Facebook → WhatsApp (3)](results/recordings/recording_8.mp4) (1.02 MB)
- [Recording 9 — Facebook → WhatsApp (4)](results/recordings/recording_9.mp4) (0.71 MB)
