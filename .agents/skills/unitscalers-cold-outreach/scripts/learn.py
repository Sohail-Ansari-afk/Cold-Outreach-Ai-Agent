#!/usr/bin/env python3
"""UnitScalers self-improvement ledger & outreach review CLI (stdlib only).

Tracks mistakes, bounces, UI friction, copy slips, reply objections, and user
corrections in data/mistakes_log.jsonl, renders data/lessons_learned.md for
preflight reading, and computes empirical performance metrics from
data/outreach_tracker.csv.

Commands:
  init                                     create mistakes_log.jsonl + lessons_learned.md
  log --skill S --category C --what ...    log or increment a mistake pattern
  active                                   show active guardrails & promotion alerts
  promote --id M0001 --target "..."        mark a lesson promoted into a skill/script
  retire --id M0001 [--reason "..."]       retire an obsolete lesson
  review                                   compute tracker metrics + pending promotions
"""
import argparse, csv, json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TRACKER = DATA / "outreach_tracker.csv"
LOG_PATH = DATA / "mistakes_log.jsonl"
LESSONS_PATH = DATA / "lessons_learned.md"

CATEGORIES = [
    "deliverability",
    "targeting",
    "copy",
    "tool_ui",
    "workflow",
    "objection",
    "user_correction",
]
SEVERITIES = ["low", "medium", "high"]
SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3}
SKILLS = ["unitscalers-cold-outreach", "trade-outreach"]


def now_str():
    """Return current local timestamp formatted cleanly."""
    return datetime.now().replace(microsecond=0).isoformat(sep=" ")


def slugify_pattern(category, text):
    """Derive a stable pattern slug from category and summary text."""
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    stop = {"a", "an", "the", "in", "on", "to", "for", "of", "and", "or", "with", "is", "was"}
    sig = [w for w in words if w not in stop][:6]
    return f"{category}-{'-'.join(sig)}" if sig else category


def read_entries():
    """Load all mistake entries from mistakes_log.jsonl."""
    if not LOG_PATH.exists():
        return []
    entries = []
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            entries.append(json.loads(line))
    return entries


def write_entries(entries):
    """Atomically write entries to mistakes_log.jsonl and refresh lessons_learned.md."""
    DATA.mkdir(exist_ok=True)
    tmp = LOG_PATH.with_suffix(".tmp")
    content = "\n".join(json.dumps(e, ensure_ascii=False) for e in entries)
    tmp.write_text((content + "\n") if content else "", encoding="utf-8")
    tmp.replace(LOG_PATH)
    render_lessons(entries)


def needs_promotion(entry):
    """Return True if an active entry meets recurrence, severity, or user-correction criteria."""
    if entry.get("status") != "active":
        return False
    return (
        entry.get("occurrences", 1) >= 2
        or entry.get("severity") == "high"
        or entry.get("category") == "user_correction"
    )


def promotion_reason(entry):
    """Explain why an active entry needs promotion, or return empty string."""
    if not needs_promotion(entry):
        return ""
    reasons = []
    if entry.get("reopened_from_promoted"):
        reasons.append("previously promoted rule recurred")
    if entry.get("occurrences", 1) >= 2:
        reasons.append(f"occurred {entry['occurrences']} times")
    if entry.get("severity") == "high":
        reasons.append("high severity")
    if entry.get("category") == "user_correction":
        reasons.append("user correction")
    return ", ".join(reasons)


def next_lesson_id(entries):
    """Return the next sequential M#### identifier."""
    nums = [
        int(e["lesson_id"][1:])
        for e in entries
        if e.get("lesson_id", "").startswith("M") and e["lesson_id"][1:].isdigit()
    ]
    return f"M{(max(nums) + 1 if nums else 1):04d}"


def format_entry_md(entry):
    """Render one lesson entry as a concise Markdown block."""
    leads = f" | Leads: {', '.join(entry['lead_ids'])}" if entry.get("lead_ids") else ""
    reason = promotion_reason(entry)
    alert = f" | **PROMOTE NOW ({reason})**" if reason else ""
    promoted = f" | Target: `{entry['promoted_to']}`" if entry.get("promoted_to") else ""
    return (
        f"- **{entry['lesson_id']}** [`{entry['skill']}` / `{entry['category']}` / "
        f"`{entry['severity']}` / x{entry.get('occurrences', 1)}{leads}{alert}{promoted}]\n"
        f"  - Pattern: `{entry['pattern']}`\n"
        f"  - What happened: {entry['what_happened']}\n"
        f"  - Root cause: {entry['root_cause']}\n"
        f"  - Preventive rule: {entry['preventive_rule']}"
    )


def render_lessons(entries):
    """Regenerate data/lessons_learned.md from the structured JSONL ledger."""
    promo = [e for e in entries if needs_promotion(e)]
    active = [e for e in entries if e.get("status") == "active"]
    promoted = [e for e in entries if e.get("status") == "promoted"]
    retired = [e for e in entries if e.get("status") == "retired"]

    lines = [
        "# Lessons Learned & Active Guardrails",
        "",
        "Auto-generated by `scripts/learn.py`. Read during preflight before drafting, prospecting, or sending.",
        "Never edit `mistakes_log.jsonl` by hand; use `python scripts/learn.py ...`.",
        "",
        "## 1. Promotion Alerts (Action Required — Update Skill/Script)",
    ]
    if promo:
        lines.extend(format_entry_md(e) for e in promo)
    else:
        lines.append("- None pending.")

    lines.extend(["", "## 2. Active Guardrails (Apply Every Run)"])
    if active:
        lines.extend(format_entry_md(e) for e in active)
    else:
        lines.append("- No unpromoted active guardrails.")

    lines.extend(["", "## 3. Promoted Rules (Baked Into Skills / Scripts)"])
    if promoted:
        lines.extend(format_entry_md(e) for e in promoted)
    else:
        lines.append("- None promoted yet.")

    if retired:
        lines.extend(["", "## 4. Retired Lessons"])
        for e in retired:
            reason = f" ({e['retired_reason']})" if e.get("retired_reason") else ""
            lines.append(f"- **{e['lesson_id']}** `{e['pattern']}`{reason}")

    tmp = LESSONS_PATH.with_suffix(".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp.replace(LESSONS_PATH)


def cmd_init(_):
    """Initialize mistakes_log.jsonl and lessons_learned.md if absent."""
    DATA.mkdir(exist_ok=True)
    if not LOG_PATH.exists():
        LOG_PATH.write_text("", encoding="utf-8")
        print(f"Created {LOG_PATH}")
    else:
        print("Mistakes log already exists, left untouched.")
    if not LESSONS_PATH.exists():
        render_lessons(read_entries())
        print(f"Created {LESSONS_PATH}")
    else:
        print("Lessons file already exists, left untouched.")


def cmd_log(a):
    """Log a mistake or increment an existing matching pattern."""
    entries = read_entries()
    ts = now_str()
    pattern = (a.pattern or "").strip().lower() or slugify_pattern(a.category, a.what)
    match = next(
        (
            e
            for e in entries
            if e.get("status") != "retired"
            and e.get("pattern") == pattern
            and e.get("skill") == a.skill
            and e.get("category") == a.category
        ),
        None,
    )
    if match:
        match["occurrences"] = match.get("occurrences", 1) + 1
        match["last_seen_at"] = ts
        if SEVERITY_RANK[a.severity] > SEVERITY_RANK.get(match.get("severity", "low"), 1):
            match["severity"] = a.severity
        if a.lead_id and a.lead_id not in match.setdefault("lead_ids", []):
            match["lead_ids"].append(a.lead_id)
        if a.what and a.what not in match.get("what_happened", ""):
            match["what_happened"] = f"{match['what_happened']} | {a.what}".strip(" |")
        if a.cause:
            match["root_cause"] = a.cause.strip()
        if a.fix:
            match["preventive_rule"] = a.fix.strip()
        if match.get("status") == "promoted":
            match["status"] = "active"
            match["reopened_from_promoted"] = True
        entry = match
        action = "updated"
    else:
        entry = {
            "lesson_id": next_lesson_id(entries),
            "created_at": ts,
            "last_seen_at": ts,
            "skill": a.skill,
            "category": a.category,
            "pattern": pattern,
            "severity": a.severity,
            "occurrences": 1,
            "lead_ids": [a.lead_id] if a.lead_id else [],
            "what_happened": a.what.strip(),
            "root_cause": a.cause.strip(),
            "preventive_rule": a.fix.strip(),
            "status": "active",
            "promoted_to": "",
            "promoted_at": "",
        }
        entries.append(entry)
        action = "created"

    write_entries(entries)
    print(
        json.dumps(
            {
                "action": action,
                "lesson_id": entry["lesson_id"],
                "pattern": entry["pattern"],
                "occurrences": entry["occurrences"],
                "status": entry["status"],
                "needs_promotion": needs_promotion(entry),
                "promotion_reason": promotion_reason(entry),
            },
            indent=2,
        )
    )


def cmd_active(a):
    """Print active guardrails and lessons awaiting promotion."""
    entries = read_entries()
    active = [e for e in entries if e.get("status") == "active"]
    promo = [e for e in active if needs_promotion(e)]
    if a.text:
        if not active:
            print("No active unpromoted guardrails.")
            return
        for e in active:
            tag = f" [PROMOTE: {promotion_reason(e)}]" if needs_promotion(e) else ""
            print(f"{e['lesson_id']} ({e['skill']}/{e['category']}/{e['severity']} x{e['occurrences']}){tag}: {e['preventive_rule']}")
        return
    print(
        json.dumps(
            {
                "total_lessons": len(entries),
                "active_count": len(active),
                "promotion_candidates_count": len(promo),
                "promotion_candidates": promo,
                "active_guardrails": active,
            },
            indent=2,
        )
    )


def cmd_promote(a):
    """Mark a lesson as promoted into a skill, reference, or script."""
    entries = read_entries()
    entry = next((e for e in entries if e.get("lesson_id") == a.id), None)
    if not entry:
        sys.exit(f"No lesson {a.id}")
    entry["status"] = "promoted"
    entry["promoted_to"] = a.target.strip()
    entry["promoted_at"] = now_str()
    entry.pop("reopened_from_promoted", None)
    if a.note:
        entry["promotion_note"] = a.note.strip()
    write_entries(entries)
    print(f"{a.id} -> promoted ({entry['promoted_to']})")


def cmd_retire(a):
    """Retire a lesson that is no longer relevant."""
    entries = read_entries()
    entry = next((e for e in entries if e.get("lesson_id") == a.id), None)
    if not entry:
        sys.exit(f"No lesson {a.id}")
    entry["status"] = "retired"
    entry["retired_at"] = now_str()
    if a.reason:
        entry["retired_reason"] = a.reason.strip()
    write_entries(entries)
    print(f"{a.id} -> retired")


def bucket_metrics(rows, key):
    """Aggregate outreach performance counts grouped by a row column."""
    buckets = {}
    for r in rows:
        label = (r.get(key) or "unknown").strip() or "unknown"
        b = buckets.setdefault(
            label,
            {"total": 0, "contacted": 0, "replied": 0, "booked": 0, "bounced": 0, "unsubscribed": 0},
        )
        b["total"] += 1
        if (r.get("initial_sent_at") or "").strip():
            b["contacted"] += 1
        status = (r.get("status") or "").strip().lower()
        if status in ("replied", "booked") or (r.get("last_reply_at") or "").strip():
            b["replied"] += 1
        if status == "booked" or (r.get("call_booked") or "").strip().lower() == "yes":
            b["booked"] += 1
        if status == "bounced":
            b["bounced"] += 1
        if status == "unsubscribed":
            b["unsubscribed"] += 1
    return buckets


def pct(num, den):
    """Return percentage rounded to 2 decimal places."""
    return round((num / den) * 100.0, 2) if den else 0.0


def cmd_review(_):
    """Compute outreach metrics from tracker CSV and combine with mistake ledger."""
    rows = []
    if TRACKER.exists():
        with TRACKER.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

    contacted = sum(1 for r in rows if (r.get("initial_sent_at") or "").strip())
    replied = sum(
        1
        for r in rows
        if (r.get("status") or "").strip().lower() in ("replied", "booked")
        or (r.get("last_reply_at") or "").strip()
    )
    booked = sum(
        1
        for r in rows
        if (r.get("status") or "").strip().lower() == "booked"
        or (r.get("call_booked") or "").strip().lower() == "yes"
    )
    bounced = sum(1 for r in rows if (r.get("status") or "").strip().lower() == "bounced")
    unsub = sum(1 for r in rows if (r.get("status") or "").strip().lower() == "unsubscribed")
    bounce_rate = pct(bounced, contacted)

    entries = read_entries()
    promo = [
        {
            "lesson_id": e["lesson_id"],
            "skill": e["skill"],
            "category": e["category"],
            "pattern": e["pattern"],
            "reason": promotion_reason(e),
            "preventive_rule": e["preventive_rule"],
        }
        for e in entries
        if needs_promotion(e)
    ]

    out = {
        "tracker_metrics": {
            "total_leads": len(rows),
            "contacted": contacted,
            "replied": replied,
            "booked": booked,
            "bounced": bounced,
            "unsubscribed": unsub,
            "reply_rate_pct": pct(replied, contacted),
            "booked_rate_pct": pct(booked, contacted),
            "bounce_rate_pct": bounce_rate,
            "pause_recommended": contacted > 0 and bounce_rate > 2.0,
            "by_country": bucket_metrics(rows, "country"),
            "by_trade": bucket_metrics(rows, "trade"),
        },
        "lessons_summary": {
            "total": len(entries),
            "active": sum(1 for e in entries if e.get("status") == "active"),
            "promoted": sum(1 for e in entries if e.get("status") == "promoted"),
            "retired": sum(1 for e in entries if e.get("status") == "retired"),
            "promotion_candidates": promo,
        },
    }
    print(json.dumps(out, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)

    s = sub.add_parser("log")
    s.add_argument("--skill", required=True, choices=SKILLS)
    s.add_argument("--category", required=True, choices=CATEGORIES)
    s.add_argument("--severity", default="medium", choices=SEVERITIES)
    s.add_argument("--pattern", default="")
    s.add_argument("--lead-id", default="")
    s.add_argument("--what", required=True)
    s.add_argument("--cause", required=True)
    s.add_argument("--fix", required=True)
    s.set_defaults(fn=cmd_log)

    s = sub.add_parser("active")
    s.add_argument("--text", action="store_true")
    s.set_defaults(fn=cmd_active)

    s = sub.add_parser("promote")
    s.add_argument("--id", required=True)
    s.add_argument("--target", required=True)
    s.add_argument("--note", default="")
    s.set_defaults(fn=cmd_promote)

    s = sub.add_parser("retire")
    s.add_argument("--id", required=True)
    s.add_argument("--reason", default="")
    s.set_defaults(fn=cmd_retire)

    sub.add_parser("review").set_defaults(fn=cmd_review)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
