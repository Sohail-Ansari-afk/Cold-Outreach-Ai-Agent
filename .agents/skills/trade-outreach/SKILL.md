---
name: trade-outreach
description: Write and refine cold emails, Instagram DMs, follow-ups, and reply handling that pitch UnitScalers' AI automations (missed-call replies, quote follow-ups, review requests) and custom apps to owners of plumbing, HVAC, electrical, cleaning, and landscaping businesses. Workspace-scoped to unitscaler-sales; also use when logging outreach mistakes or evolving copy from past runs.
---

# Trade business outreach for UnitScalers

## Workspace configuration & companion runbook
This skill lives only in this workspace (`.agents/skills/trade-outreach/`). Pair it with [unitscalers-cold-outreach](../unitscalers-cold-outreach/SKILL.md) for daily execution:
- Sender, postal address, daily caps, mode (`draft` / `send`), and `booking_link`: [config.json](../unitscalers-cold-outreach/config.json)
- Approved email templates & case study: [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md)
- Lead tracker & suppression rules: [tracker.py](../unitscalers-cold-outreach/scripts/tracker.py)
- Active mistake ledger & self-improvement CLI: [lessons_learned.md](../unitscalers-cold-outreach/data/lessons_learned.md) and [learn.py](../unitscalers-cold-outreach/scripts/learn.py)
- Demo videos (for interested leads / DM Stage 2 only): `../../../videos/`

## Who we are and what we sell
UnitScalers builds AI automations and simple apps for trade and service businesses. Founder: Sohail Ansari (`official@unitscalers.com`). Site: `unitscalers.com`. Booking: free 20-minute call (`booking_link` in `config.json`, currently `https://calendly.com/unitscalers/30min`).

Lead offers (services we now offer):
1. **Instant missed-call replies**, with the customer's details collected for you
2. **Quote-form alerts:** an instant text or WhatsApp when someone fills in your website form
3. **Automatic quote follow-ups** for unanswered quotes
4. **Review requests** after each job
5. **Google profile and local SEO** to help nearby customers find you, with no ranking promises
6. **Custom apps:** web and mobile apps for quotes, scheduling and invoicing (intro offer under consideration: 1,499 build + 59/month — do not quote unconfirmed pricing in cold outreach)

## Audience
Owner-operators of plumbing, HVAC, electrical, cleaning, and landscaping firms (3–20 staff), mainly UK, Canada, USA, and Europe. Busy, practical, sceptical of tech and of agencies. They care about missed jobs, unpaid quotes, and reviews—not "AI".

## Voice
Plain English. Short sentences. Specific and human. No jargon, hype, or emojis in emails. One idea and one question per message. Match local spelling (UK spelling—`enquiries`, `personalise`, `optimise`—for UK prospects; US spelling for US prospects).

## Rules
- **One goal only**: get a reply or a 15–20 minute call. Never pitch the full service list.
- **Real personalisation**: anchor the first line on something real (their trade, city, a review, their website contact flow, or a recent post). If there is nothing real after ~3 minutes, use the honest fallback line in [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md) rather than inventing anything.
- **Honest proof only**: never invent results, client names, or numbers. Only cite the approved case study in [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md) (swimming-pool management system in India saving 48+ hours). Say `"demo with sample data"` when showing demos.
- **No link in a first cold message**: neither the initial email nor Instagram Message 1 may include a URL or booking link. Offer a short demo or ask a question first; share the demo/booking link only after interest or in email follow-ups.
- **Easy opt-out**: every cold email includes the one-line footer with sender, business name, `postal_address` from `config.json`, and `"Not relevant? Reply \"no\" and I won't email again."` Honour opt-outs immediately via `tracker.py mark --event unsubscribed`.
- **Email compliance**: plain text only, no tracking pixels, no attachments on cold sends. Verify `From` is `Unitscalers <official@unitscalers.com>`. UK & Canada leads must be confirmed `limited_company` (enforced by `tracker.py`). Verify any EU/GDPR rules with the user before adding EU countries.
- **Instagram**: personal messages only, no bots or automation, 15–20 new DMs/day at most, warm up first, and stop after one follow-up (never repeat after Follow-up 1).
- **Email cadence**: stop after two follow-ups (day 0 initial, follow-up 1, follow-up 2). Never email again if they reply, unsubscribe, bounce, or close.

## Cold email template (missed-call / automation angle)
Subject lines: lowercase, plain, under 6 words (e.g., `missed calls on site`, `chasing quotes`, `quotes after site visits`, or `missed calls at <Company>`). Never use `Re:` or `Fwd:` on a first email.

```text
Hi [Name or <Company> team],

[One real observation from their site, listing, or reviews—e.g. I noticed your quote form goes to a general inbox / saw your reviews for boiler repairs in Bristol.]

When you're on a job and miss a call, what happens to that enquiry? We set up simple automations that reply instantly, chase unanswered quotes and ask happy customers for reviews. We built software for a pool management firm in India that saved 48+ hours.

Would a 2-minute demo or 15-minute call this week be useful?

Sohail Ansari, UnitScalers | Maharashtra Pune India | Not relevant? Reply "no" and I won't email again.
```

(Also see templates 1–5 in [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md) for follow-ups 1 & 2 and reply templates.)

## Instagram DM sequence
Warm-up first: follow the account, like 2–3 posts, and leave one genuine comment. Wait a day.

Message 1 (a question, no link):
> "Hi [Name], love the [specific job or photo]. Quick question: when you're on a job and miss a call, how do you reply to new enquiries?"

If they answer, reply with something useful tailored to their answer, then:
> "We build small automations that reply to missed calls instantly and chase unanswered quotes. Happy to send a 30-second demo with sample data, no strings?"

If yes, send the demo video (from `../../../videos/` if applicable), then the booking link from `config.json`:
> "If it looks useful, here's a free 20-minute slot to see how it would work for you: https://calendly.com/unitscalers/30min"

Follow-up after 3 days (once only):
> "No worries if it's not a priority. I'll leave it there. Good luck with the season!"

## Handling replies
- **Clear interest** ("yes", "tell me more", "send details", "demo?"): reply in the same thread with the booking link (template 4 in [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md)).
- **"How much?"**: say it depends on scope and you give a fixed quote after a 20-minute call. Do not quote unverified prices in DMs or emails; in email, follow SKILL.md section 2 (leave specific pricing/scope drafts in Gmail Drafts for user review unless already published on `unitscalers.com`).
- **"We use [Jobber, ServiceM8, Housecall Pro, etc.]"**: say that is fine—our automations can sit alongside existing tools. Ask what still takes the most time manually.
- **"Not interested" / "Not now"**: thank them politely (template 5 in email) and stop immediately; mark `unsubscribed` or `closed` in `tracker.py`.
- **"Is it AI?"**: say yes, in a simple form: it replies and reminds on your behalf using your own rules, and you stay in control. (If asked directly whether an assistant wrote the outreach, answer honestly.)

## Output checklist (before saving draft or sending)
1. Pre-run guardrails checked (`lessons_learned.md` / `learn.py active`).
2. Personal line is real and specific (or approved honest fallback).
3. Local spelling matches prospect's country (UK vs US).
4. One question/ask only; no link in cold email #1 or IG Message 1.
5. No invented claims, clients, or unapproved metrics.
6. Email body is tight (under 70 words excluding footer; under 90 words total), plain text, with footer and opt-out present.
7. `From` shows `Unitscalers <official@unitscalers.com>` before every send.

## Self-improvement loop (learn from every mistake)
Never repeat the same mistake twice. Follow this closed loop across runs:

1. **Before drafting or replying**:
   Run `python .agents/skills/unitscalers-cold-outreach/scripts/learn.py active` (or from the `unitscalers-cold-outreach` folder: `python scripts/learn.py active`) and read [lessons_learned.md](../unitscalers-cold-outreach/data/lessons_learned.md) so active guardrails shape your copy and checks.
2. **Whenever a mistake or user correction happens**:
   Log it immediately with `learn.py log`:
   - `copy`: wrong spelling, word count bloat, link in cold #1, weak/generic opener, pushy tone, unapproved claim.
   - `objection`: prospect asked a question or raised an objection not cleanly handled yet, or replied negatively to framing.
   - `deliverability` / `targeting` / `tool_ui` / `workflow` / `user_correction`: bounces, bad-fit prospects, UI automation glitches, or any user edit/feedback.
   Example:
   ```powershell
   python ".agents/skills/unitscalers-cold-outreach/scripts/learn.py" log `
     --skill trade-outreach --category copy --severity medium `
     --pattern "missing-uk-spelling" `
     --what "Used 'inquiries' in email to UK plumbing company" `
     --cause "Copied US draft template without localising spelling" `
     --fix "Check UK vs US spelling in Output checklist before sending"
   ```
3. **Promote repeated or high-impact lessons into the skills**:
   When `learn.py active` or `learn.py review` flags a lesson for promotion (`occurrences >= 2`, `severity == "high"`, or `category == "user_correction"`), update the relevant rule, template, or objection handler in this `SKILL.md` (or [email-templates.md](../unitscalers-cold-outreach/references/email-templates.md)), then run `learn.py promote --id <Mxxxx> --target "<file#section>"`.
4. **Hard invariant**: Self-edits may refine copy, reply playbooks, validation, and targeting heuristics, but must **never** weaken opt-out rules, daily caps, `official@unitscalers.com` verification, UK/Canada limited-company rules, or honest-content rules.
