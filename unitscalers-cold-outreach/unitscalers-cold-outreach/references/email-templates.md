# Email templates

Rules for every email: plain text, no images, no attachments, no tracking pixels, max ~70 words,
one question or one ask, no hype, no fake urgency, no claim you cannot back up.
Subject lines: lowercase, plain, under 6 words, honest. Never use "Re:" or "Fwd:" on a first email.

Fill `{{personalization}}` with ONE true, specific observation from the lead's website, listing or reviews
(e.g. "your quote request form sends to a general inbox", "reviews mention slow callbacks").
If you cannot find one true observation in ~3 minutes, use the fallback line instead. Never invent one.
Fallback: "Most {{trade}} firms I speak to lose jobs to missed calls and slow quotes."

Footer (every email, one line, from config.json):
`{{sender_name}}, {{business_name}} | {{postal_address}} | Not relevant? Reply "no" and I won't email again.`
(Postal address is required for US recipients. Skip it only for India-only sends if the user confirms.)

---
## 1. Initial (day 0)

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
