# Email templates

Rules for every email: plain text, no images, no attachments, no tracking pixels, max ~70 words in the body (under 90 words total with footer),
one question or one ask, no link in a first cold email, no hype, no fake urgency, no claim you cannot back up. Match local spelling (UK spelling like "enquiries" for UK prospects; US spelling for US prospects).
Subject lines: lowercase, plain, under 6 words, honest. Never use "Re:" or "Fwd:" on a first email.

Fill `{{personalization}}` with ONE true, specific observation from the lead's website, listing or reviews
(e.g. "your quote request form sends to a general inbox", "reviews mention slow callbacks").
If you cannot find one true observation in ~3 minutes, use the fallback line instead. Never invent one.
Fallback: "Most {{trade}} firms I speak to lose jobs to missed calls and slow quotes."

Footer (every email, one line, from config.json):
`{{sender_name}}, {{business_name}} | {{postal_address}} | Not relevant? Reply "no" and I won't email again.`
(Postal address is required for US recipients. Skip it only for India-only sends if the user confirms.)

---
## 0. Updated services & how to write the cold email
Services we offer (lead with **one** service that fits them, never all six):
1. **Instant missed-call replies**, with the customer's details collected for you
2. **Quote-form alerts:** an instant text or WhatsApp when someone fills in your website form
3. **Automatic quote follow-ups** for unanswered quotes
4. **Review requests** after each job
5. **Google profile and local SEO** to help nearby customers find you, with no ranking promises
6. **Custom apps:** web and mobile apps for quotes, scheduling and invoicing (intro offer under consideration: 1,499 build + 59/month — do not quote unconfirmed pricing in cold emails)

How to write the cold email:
- **Subject:** short and specific, such as `Missed calls at [Company]?`
- **First line:** something real about them, such as their trade, city or reviews.
- **Problem:** one sentence about what they lose, like calls missed on site or quotes left unchased.
- **Offer:** lead with one service, not all six. Pick the one that fits them.
- **Proof:** `"We've built software for clients in India."` Make no other claims you can't back up.
- **Ask:** one question, offering a 15-minute call.
- **Footer:** your business address and a `reply no and I'll stop` / `Not relevant? Reply "no" and I won't email again.` line.
- **Length:** under 90 words, plain text, no links or images.
- **UK compliance:** UK limited companies only, not sole traders, unless they've consented.

---
## 1. Initial (day 0)

### Angle A: Missed calls and enquiries (primary template)
Subject: `Missed calls at [Company]?`

```text
Hi [Name],

[Personal line, e.g. I saw your boiler repair reviews in [city].]

When you're on a job and miss a call or a website enquiry, what happens to it? We set up simple automations that reply to missed calls instantly and alert you when someone fills in your form. We've built software for clients in India and are now working with UK trades.

Would a 15-minute call this week be useful?

Sohail, UnitScalers
official@unitscalers.com
[Business address]

Not relevant? Reply "no" and I won't email again.
```

### Angle B: Quotes and reviews (alternate)
Subject: quotes after site visits   (alternatives: missed calls on site / chasing quotes)

Hi {{contact_name_or_team}},

{{personalization}}

We build simple web and mobile apps for {{trade}} firms that capture enquiries, send quotes from the phone and follow up automatically. We built one for a pool management business in India that saved them 48+ hours.

Worth a quick look? I can show a 2-minute demo.

{{footer}}

---
## 2. Follow-up 1 (day +4, same thread, reply to the initial)

Hi {{contact_name_or_team}},

Quick follow-up in case this got buried. Do quotes or missed enquiries cost you jobs at the moment? If so, a 20-minute call is enough to show how we'd fix it: {{booking_link}}

{{footer}}

---
## 3. Follow-up 2 (day +9, same thread, last one)

Hi {{contact_name_or_team}},

Last note from me. If scheduling or invoicing eats more of your week than quotes do, we'd start with that one instead; you don't need the whole app. The call link is here if useful: {{booking_link}}

If it's not a fit, no worries at all.

{{footer}}

---
## 4. Reply to a positive response (send, same thread)

Use only when the lead clearly shows interest ("yes", "tell me more", "send details", "how much?" is NOT auto-send, see SKILL.md).

Hi {{contact_name}},

Thanks for replying. The easiest way is a 20-minute call where you tell me how your week runs and I show you what we'd build: {{booking_link}}

If none of those times work, send me two that do and I'll fit around you.

{{sender_name}}

---
## 5. Reply to "not now / later"

Thanks for letting me know, {{contact_name}}. I'll leave it there. If things change, you know where I am.

(Mark status `closed` with a note. Do not email again.)

---
## 6. Automation-first variant & common reply objections
For missed-call / quote-followup / review-request framing (plus Instagram DM sequences and handling `"We use Jobber/ServiceM8"`, `"How much?"`, and `"Is it AI?"`), see [trade-outreach](../../trade-outreach/SKILL.md). Keep `"demo with sample data"` wording honest and never quote prices not published on `unitscalers.com`.
