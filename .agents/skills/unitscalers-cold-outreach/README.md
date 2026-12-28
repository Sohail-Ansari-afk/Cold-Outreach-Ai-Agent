# UnitScalers cold-outreach skill (Antigravity)

## Install
Copy this whole folder to either:
- Workspace skill: `<your-project>/.agent/skills/unitscalers-cold-outreach/`
- Global skill: `~/.gemini/antigravity/skills/unitscalers-cold-outreach/`

## Before the first run
1. Open `config.json` and fill in `sender_name` and `postal_address` (required; the agent stops without them).
2. In Antigravity, make sure the browser agent/extension is enabled and Chrome is already signed in to the Gmail account that owns official@unitscalers.com. Never give the agent your password.
3. Keep `"mode": "draft"` for the first 2-3 days. Read the drafts in Gmail, then change it to `"send"` yourself.
4. Fill the real price, timeline and ownership terms on unitscalers.com FAQ before sending.

## Use
Say: "Run today's UnitScalers outreach" (or "check replies", "find 20 plumbing leads in Leeds").
The tracker is `data/outreach_tracker.csv`: open it in Excel or import into Google Sheets.
