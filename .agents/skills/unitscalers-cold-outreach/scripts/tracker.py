#!/usr/bin/env python3
"""UnitScalers outreach tracker. Standard library only.

The CSV in data/outreach_tracker.csv is the single source of truth.
Open it in Excel or import it into Google Sheets any time.

Commands:
  init                         create the tracker + suppression list
  add --file leads.json        add leads (dedupes, validates, applies suppression/compliance rules)
  due                          print today's send queue as JSON (respects the daily cap)
  mark --id L0001 --event E    record what happened (see EVENTS)
  suppress --email a@b.com     never email this address again
  stats                        pipeline counts + today's sends
"""
import argparse, csv, json, re, sys
from datetime import datetime, timedelta, date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TRACKER = DATA / "outreach_tracker.csv"
SUPPRESS = DATA / "suppression_list.txt"
CONFIG = ROOT / "config.json"

COLUMNS = [
    "lead_id", "date_added", "business_name", "trade", "country", "city", "website",
    "contact_name", "email", "email_source_url", "entity_type", "personalization_note",
    "status", "initial_sent_at", "fu1_due", "fu1_sent_at", "fu2_due", "fu2_sent_at",
    "last_reply_at", "reply_summary", "call_booked", "notes",
]
# status values: new, initial_sent, fu1_sent, fu2_sent, replied, booked, unsubscribed, bounced, closed
STOP_STATUSES = {"replied", "booked", "unsubscribed", "bounced", "closed"}
EVENTS = ["initial_sent", "fu1_sent", "fu2_sent", "replied", "booked", "unsubscribed", "bounced", "closed"]
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
# Consumer-mailbox domains are allowed only when published by the business itself.
ROLE_BLOCK = {"noreply", "no-reply", "donotreply", "do-not-reply", "abuse", "postmaster"}
STRICT_CONSENT_COUNTRIES = {"uk", "united kingdom", "gb", "canada", "ca"}
WEBMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "yahoo.co.uk", "hotmail.com", "hotmail.co.uk",
    "outlook.com", "live.com", "aol.com", "icloud.com", "protonmail.com", "proton.me",
}
COUNTRY_ALIASES = {
    "us": "us", "usa": "us", "united states": "us", "united states of america": "us",
    "uk": "uk", "gb": "uk", "united kingdom": "uk", "great britain": "uk",
    "ca": "canada", "canada": "canada",
    "in": "india", "india": "india",
}


def normalize_country(name):
    """Normalize common country names/codes for target filtering."""
    c = (name or "").strip().lower()
    return COUNTRY_ALIASES.get(c, c)


def check_lead_warnings(lead, email):
    """Return non-blocking quality/deliverability warnings for a candidate lead."""
    warnings = []
    email_domain = email.split("@", 1)[1].lower()
    website = (lead.get("website") or "").strip()
    if website and email_domain not in WEBMAIL_DOMAINS:
        parsed = urlparse(website if "://" in website else f"https://{website}")
        host = (parsed.hostname or "").lower().lstrip(".")
        if host.startswith("www."):
            host = host[4:]
        if host and email_domain != host and not email_domain.endswith("." + host) and not host.endswith("." + email_domain):
            warnings.append(
                f"email domain '{email_domain}' differs from website host '{host}' — verify it is published verbatim on the contact page to prevent bounces"
            )
    if not (lead.get("personalization_note") or "").strip():
        warnings.append("missing personalization_note — add a real site/review observation or approved fallback")
    return warnings


def load_config():
    return json.loads(CONFIG.read_text())


def now():
    return datetime.now().replace(microsecond=0)


def read_rows():
    if not TRACKER.exists():
        sys.exit("Tracker not found. Run: python scripts/tracker.py init")
    with TRACKER.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_rows(rows):
    tmp = TRACKER.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})
    tmp.replace(TRACKER)


def suppressed():
    if not SUPPRESS.exists():
        return set()
    return {l.strip().lower() for l in SUPPRESS.read_text().splitlines() if l.strip() and not l.startswith("#")}


def next_id(rows):
    nums = [int(r["lead_id"][1:]) for r in rows if r.get("lead_id", "").startswith("L") and r["lead_id"][1:].isdigit()]
    return f"L{(max(nums) + 1 if nums else 1):04d}"


def cmd_init(_):
    DATA.mkdir(exist_ok=True)
    if not TRACKER.exists():
        write_rows([])
        print(f"Created {TRACKER}")
    else:
        print("Tracker already exists, left untouched.")
    if not SUPPRESS.exists():
        SUPPRESS.write_text("# One email or @domain per line. Anything listed here is never emailed.\n")
        print(f"Created {SUPPRESS}")


def cmd_add(a):
    rows = read_rows()
    sup = suppressed()
    leads = json.loads(Path(a.file).read_text())
    existing_emails = {r["email"].lower() for r in rows}
    added, skipped, warnings = [], [], []
    for lead in leads:
        email = (lead.get("email") or "").strip().lower()
        name = (lead.get("business_name") or "").strip()
        reason = None
        if not name:
            reason = "missing business_name"
        elif not EMAIL_RE.match(email):
            reason = "invalid or missing email"
        elif email.split("@")[0] in ROLE_BLOCK:
            reason = "no-reply style address"
        elif email in existing_emails:
            reason = "duplicate email"
        elif email in sup or "@" + email.split("@")[1] in sup:
            reason = "on suppression list"
        elif not lead.get("email_source_url"):
            reason = "no email_source_url (only use emails the business publishes itself)"
        else:
            etype = (lead.get("entity_type") or "unknown").lower()
            country = (lead.get("country") or "").strip().lower()
            if country in STRICT_CONSENT_COUNTRIES and etype != "limited_company":
                reason = "UK/Canada lead is not a confirmed limited company (consent rules) - skip"
        if reason:
            skipped.append({"business_name": name, "email": email, "reason": reason})
            continue
        row = {c: "" for c in COLUMNS}
        row.update({k: str(lead.get(k, "")).strip() for k in COLUMNS if k in lead})
        row["email"] = email
        row["lead_id"] = next_id(rows)
        row["date_added"] = date.today().isoformat()
        row["status"] = "new"
        row["entity_type"] = (lead.get("entity_type") or "unknown").lower()
        rows.append(row)
        existing_emails.add(email)
        added.append(row["lead_id"])
        for msg in check_lead_warnings(lead, email):
            warnings.append({"lead_id": row["lead_id"], "business_name": name, "warning": msg})
    write_rows(rows)
    print(json.dumps({"added": added, "skipped": skipped, "warnings": warnings}, indent=2))


def sent_today(rows):
    t = date.today().isoformat()
    n = 0
    for r in rows:
        for col in ("initial_sent_at", "fu1_sent_at", "fu2_sent_at"):
            if r.get(col, "").startswith(t):
                n += 1
    return n


def cmd_due(a):
    cfg = load_config()
    rows = read_rows()
    today = date.today()
    if cfg.get("send_weekdays_only") and today.weekday() >= 5:
        print(json.dumps({"queue": [], "note": "Weekend - no sends scheduled."}))
        return
    remaining = max(0, int(cfg["daily_cap"]) - sent_today(rows))
    queue = []
    # Follow-ups first (oldest due first), then brand-new initials matching target config.
    fu = []
    for r in rows:
        if r["status"] in STOP_STATUSES:
            continue
        if r["status"] == "initial_sent" and r["fu1_due"] and date.fromisoformat(r["fu1_due"]) <= today:
            fu.append((r["fu1_due"], "followup1", r))
        elif r["status"] == "fu1_sent" and r["fu2_due"] and date.fromisoformat(r["fu2_due"]) <= today:
            fu.append((r["fu2_due"], "followup2", r))
    fu.sort(key=lambda x: x[0])

    target = cfg.get("target", {})
    allowed_countries = {normalize_country(c) for c in target.get("countries", []) if str(c).strip()}
    focus_trade = (target.get("focus_trade_this_month") or "").strip().lower()
    all_new = [r for r in rows if r["status"] == "new"]
    if allowed_countries and not getattr(a, "all_countries", False):
        matching_new = [r for r in all_new if normalize_country(r.get("country")) in allowed_countries]
        deferred_out_of_target = len(all_new) - len(matching_new)
    else:
        matching_new = all_new
        deferred_out_of_target = 0
    if focus_trade:
        matching_new.sort(key=lambda r: 0 if (r.get("trade") or "").strip().lower() == focus_trade else 1)
    new = [("", "initial", r) for r in matching_new]

    for _, action, r in fu + new:
        if len(queue) >= remaining:
            break
        queue.append({"lead_id": r["lead_id"], "action": action, "business_name": r["business_name"],
                      "contact_name": r["contact_name"], "email": r["email"], "trade": r["trade"],
                      "city": r["city"], "country": r["country"], "website": r["website"],
                      "personalization_note": r["personalization_note"]})
    print(json.dumps({"daily_cap": cfg["daily_cap"], "already_sent_today": sent_today(rows),
                      "slots_left": remaining, "deferred_out_of_target_new": deferred_out_of_target,
                      "queue": queue}, indent=2))


def cmd_mark(a):
    cfg = load_config()
    rows = read_rows()
    row = next((r for r in rows if r["lead_id"] == a.id), None)
    if not row:
        sys.exit(f"No lead {a.id}")
    ts = now()
    e = a.event
    if e == "initial_sent":
        row["status"] = "initial_sent"
        row["initial_sent_at"] = ts.isoformat(sep=" ")
        row["fu1_due"] = (ts.date() + timedelta(days=int(cfg["followup1_after_days"]))).isoformat()
    elif e == "fu1_sent":
        row["status"] = "fu1_sent"
        row["fu1_sent_at"] = ts.isoformat(sep=" ")
        row["fu2_due"] = (ts.date() + timedelta(days=int(cfg["followup2_after_days"]))).isoformat()
    elif e == "fu2_sent":
        row["status"] = "fu2_sent"
        row["fu2_sent_at"] = ts.isoformat(sep=" ")
    elif e == "replied":
        row["status"] = "replied"
        row["last_reply_at"] = ts.isoformat(sep=" ")
    elif e == "booked":
        row["status"] = "booked"
        row["call_booked"] = "yes"
    elif e in ("unsubscribed", "bounced"):
        row["status"] = e
        with SUPPRESS.open("a") as f:
            f.write(row["email"].lower() + "\n")
    elif e == "closed":
        row["status"] = "closed"
    if a.note:
        key = "reply_summary" if e in ("replied", "booked", "unsubscribed") else "notes"
        row[key] = (row.get(key, "") + (" | " if row.get(key) else "") + a.note).strip()
    write_rows(rows)
    print(f"{a.id} -> {row['status']}")


def cmd_suppress(a):
    with SUPPRESS.open("a") as f:
        f.write(a.email.lower() + "\n")
    print(f"Suppressed {a.email}")


def cmd_stats(_):
    rows = read_rows()
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(json.dumps({"total_leads": len(rows), "by_status": counts, "sent_today": sent_today(rows),
                      "calls_booked": counts.get("booked", 0)}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)
    s = sub.add_parser("add"); s.add_argument("--file", required=True); s.set_defaults(fn=cmd_add)
    s = sub.add_parser("due"); s.add_argument("--all-countries", action="store_true"); s.set_defaults(fn=cmd_due)
    s = sub.add_parser("mark"); s.add_argument("--id", required=True)
    s.add_argument("--event", required=True, choices=EVENTS); s.add_argument("--note", default="")
    s.set_defaults(fn=cmd_mark)
    s = sub.add_parser("suppress"); s.add_argument("--email", required=True); s.set_defaults(fn=cmd_suppress)
    sub.add_parser("stats").set_defaults(fn=cmd_stats)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
