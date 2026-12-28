# Lead sources and how to collect

Target: owner-run trade and field-service firms (plumbing, HVAC, electrical, cleaning, landscaping), roughly 3-20 staff.
Pick ONE trade and ONE country per week (see `config.json` target.focus_trade_this_month). Quality over volume: the cap is 10-20 sends a day.

## Directories (browse manually, at human pace)
- India: Justdial, Sulekha, IndiaMART, Google Maps listings
- UK: Yell, Checkatrade, TrustATrader, Google Maps. Confirm "Ltd" status on Companies House (search the company name).
- USA: Yelp, Angi, BBB, Google Maps
- Canada: HomeStars, Yellow Pages Canada, Google Maps (CASL consent rules apply, so limited companies only)
- Also: the firm's own website contact page, Facebook business page "About" section

## Collection rules
1. Browse like a person: open one listing at a time, scroll normally, no bulk-extraction scripts, no hammering a site. Respect each site's terms and robots.txt. If a site blocks you, shows a CAPTCHA or asks you to log in, STOP using that source and pick another.
2. Only record an email that the business itself publishes (their website, their listing). NEVER guess or pattern-generate addresses (info@, firstname@) and never buy or scrape lists. Verify that any custom-domain email matches the website domain (or appears verbatim on the contact page—different domains like `midloplumbing.com` vs `midlothianplumbing.com` risk timeouts/bounces; `tracker.py add` emits a warning when they differ).
3. Record where you found it in `email_source_url`. The tracker refuses leads without it.
4. Check `/contact`, `/contact-us`, footer text, and `mailto:` links first; skip form-only / reCAPTCHA-only sites or Cloudflare/403-blocked sites immediately rather than guessing an email. Skip: government bodies, large chains/franchises, firms with >20 staff, firms whose site already shows a full booking/quote app, personal consumer mailboxes you cannot tie to a business, and anyone on the suppression list.
5. Set `entity_type` honestly: `limited_company` (confirmed, e.g. Ltd/LLC/Pvt Ltd), `sole_trader`, or `unknown`. UK and Canada leads must be confirmed `limited_company` or they are skipped.
6. Write a `personalization_note`: one true observation (no website booking, quote form to general inbox, reviews mentioning slow replies, outdated site). Prefer leads where you found a real observation.

## Lead JSON format (one object per lead; pass to `tracker.py add --file`)
```json
{
  "business_name": "Example HVAC Pvt Ltd",
  "trade": "HVAC",
  "country": "India",
  "city": "Pune",
  "website": "https://example.in",
  "contact_name": "Rohit",
  "email": "info@example.in",
  "email_source_url": "https://example.in/contact",
  "entity_type": "limited_company",
  "personalization_note": "Quote request is a phone number only, no online form"
}
```
