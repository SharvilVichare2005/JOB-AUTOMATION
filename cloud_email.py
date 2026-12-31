import email
import imaplib
import json
import os
import re
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

from finder import DEFAULT_PROFILE, collect_matches, load_profile

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_RECIPIENT = "sharvilvichare2704@gmail.com"
STATE_PATH = Path(".alert_state.json")
HR_RESUME_RE = re.compile(
    r"\b(hr|recruiter|talent|hiring|shortlist\w*|resume|cv|ai/?ml|machine learning|computer vision|genai|intern\w*|interview|assessment|telephonic|phone screen|call)\b",
    re.I,
)
HIGH_PRIORITY_HR_RE = re.compile(
    r"\b(shortlist\w*|send\s+(?:your\s+)?(?:resume|cv)|share\s+(?:your\s+)?(?:resume|cv)|updated\s+(?:resume|cv)|(?:resume|cv)\s+for\s+shortlist\w*|aiml|ai/?ml|machine learning|computer vision|genai|interview|assessment|telephonic|schedule\s+(?:a\s+)?call|hiring\s+.*intern)\b",
    re.I,
)
BULK_SENDER_RE = re.compile(r"no[-_.]?reply|newsletter|digest|marketing|notifications?@", re.I)
SELF_ALERT_SUBJECT_RE = re.compile(r"(New AI/ML Opportunities|AI/ML Alert|AI/ML Digest|\[HR/Resume Alert)", re.I)


def norm_url(url: str) -> str:
    return (url or "").split("?")[0].rstrip("/").lower()


def load_state(path: Path = STATE_PATH) -> dict:
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf8"))
            return {
                "seen_urls": list(data.get("seen_urls", [])),
                "seen_hr_ids": list(data.get("seen_hr_ids", [])),
            }
        except Exception:
            pass
    return {"seen_urls": [], "seen_hr_ids": []}


def save_state(state: dict, path: Path = STATE_PATH) -> None:
    payload = {
        "seen_urls": state["seen_urls"][-500:],
        "seen_hr_ids": state["seen_hr_ids"][-300:],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf8")


def fetch_recent_gmail_activity(user, app_password, seen_hr_ids=None, days=21, limit=10):
    """Read recent unseen HR, resume-request, and job-application emails from Gmail via IMAP."""
    if not user or not app_password:
        return [], [], [], set()
    seen_hr_set = set(seen_hr_ids or [])
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%d-%b-%Y")
    hr_requests, new_hr_ids, activity, applied = [], [], [], set()
    try:
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(user, app_password)
            imap.select("INBOX", readonly=True)
            _, data = imap.search(None, f'(SINCE "{since}")')
            ids = (data[0] or b"").split()[-80:]
            for msg_id in reversed(ids):
                _, raw = imap.fetch(msg_id, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID SUBJECT FROM DATE)])")
                if not raw or not isinstance(raw[0], tuple):
                    continue
                hdr = email.message_from_bytes(raw[0][1])
                subj = str(email.header.make_header(email.header.decode_header(hdr.get("Subject", ""))))
                frm = hdr.get("From", "")
                if user.lower() in frm.lower() or SELF_ALERT_SUBJECT_RE.search(subj):
                    continue
                mid = (hdr.get("Message-ID") or f"{subj}|{frm}").strip()
                combined = f"{subj} {frm}"
                if not HR_RESUME_RE.search(combined):
                    continue
                line = f"{hdr.get('Date', '')[:16]} | {subj} ({frm})"
                if HIGH_PRIORITY_HR_RE.search(combined) and not BULK_SENDER_RE.search(frm):
                    if mid not in seen_hr_set and len(hr_requests) < limit:
                        hr_requests.append(line)
                        new_hr_ids.append(mid)
                elif len(activity) < limit:
                    activity.append(line)
                for token in re.findall(r"[a-z0-9]{4,}", combined.lower()):
                    applied.add(token)
    except Exception as exc:
        activity.append(f"Gmail IMAP read failed: {type(exc).__name__}")
    return hr_requests, new_hr_ids, activity, applied


def build_digest_body(new_jobs, gmail_items=None, hr_requests=None):
    hr_requests = hr_requests or []
    gmail_items = gmail_items or []
    now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    lines = [
        f"New AI/ML & HR Opportunities Alert — {now_ist}",
        "Sent only because new opportunities or new HR/resume emails were detected.",
        "",
    ]
    if hr_requests:
        lines.append(f"NEW — HR / Resume-Shortlist Outreach in Gmail ({len(hr_requests)}):")
        lines.extend(f"- {item}" for item in hr_requests)
        lines.append("")

    if new_jobs:
        lines.append(f"NEW — Opportunities Not Previously Emailed ({len(new_jobs)}):")
        for row in new_jobs[:15]:
            _, kind, title, loc, shared, _, url, board, dt_str, days, clues = row[:11]
            hr_emails = row[11] if len(row) > 11 else []
            tag = f" | {', '.join(clues)}" if clues else ""
            lines.append(f"- [{kind}] {title} ({board}) — {loc} | Updated {dt_str or 'n/a'} ({days}d){tag}")
            hr_note = f" | Direct HR Email: {', '.join(hr_emails)}" if hr_emails else ""
            lines.append(f"  Skills: {', '.join(shared) or 'Title match'}{hr_note} | {url}")
        lines.append("")

    if gmail_items:
        lines.append("Recent Portal / Application Emails:")
        lines.extend(f"- {item}" for item in gmail_items[:5])
        lines.append("")

    return "\n".join(lines).strip()


def send_gmail(user, app_password, recipient, subject, body, attachment_path=None):
    msg = EmailMessage()
    msg["From"] = user
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)
    if attachment_path and Path(attachment_path).exists():
        data = Path(attachment_path).read_bytes()
        msg.add_attachment(data, maintype="text", subtype="html", filename=Path(attachment_path).name)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(user, app_password)
        smtp.send_message(msg)


def main():
    user = (os.environ.get("GMAIL_USER") or os.environ.get("SMTP_USERNAME") or DEFAULT_RECIPIENT).strip()
    app_pw = (os.environ.get("GMAIL_APP_PASSWORD") or os.environ.get("SMTP_APP_PASSWORD") or "").replace(" ", "").strip()
    recipient = (os.environ.get("DIGEST_RECIPIENT") or os.environ.get("JOB_ALERT_RECIPIENT") or user or DEFAULT_RECIPIENT).strip()
    only_new = os.environ.get("ONLY_NEW", "1") != "0"

    state = load_state()
    seen_url_set = set(state["seen_urls"])

    profile, _ = load_profile(r"D:\B.Tech\Sharvil_AIML.pdf")
    ordered, unavailable, total = collect_matches(profile or DEFAULT_PROFILE)
    hr_requests, new_hr_ids, gmail_items, applied = fetch_recent_gmail_activity(
        user, app_pw, seen_hr_ids=state["seen_hr_ids"]
    ) if app_pw else ([], [], [], set())

    fresh = [
        r for r in ordered
        if r[7].split()[0].lower() not in applied and norm_url(r[6]) not in seen_url_set
    ]

    out_txt = Path("daily_digest.txt")
    if only_new and not fresh:
        if out_txt.exists():
            out_txt.unlink()
        print(f"Checked {total - len(unavailable)}/{total} sources: 0 new opportunities; skipping email.")
        return

    body = build_digest_body(fresh, gmail_items, hr_requests=hr_requests)
    out_txt.write_text(body, encoding="utf8")
    print(f"Checked {total - len(unavailable)}/{total} sources: {len(fresh)} new opportunities, {len(hr_requests)} new HR -> {out_txt}")

    state["seen_urls"].extend(norm_url(r[6]) for r in fresh if norm_url(r[6]) not in seen_url_set)
    state["seen_hr_ids"].extend(new_hr_ids)
    save_state(state)

    if app_pw and os.environ.get("SKIP_SMTP_SEND") != "1":
        today = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
        prefix = f"[HR/Resume Alert: {len(hr_requests)}] " if hr_requests else ""
        send_gmail(
            user,
            app_pw,
            recipient,
            f"{prefix}New AI/ML Opportunities ({len(fresh)} jobs, {len(hr_requests)} HR) | {today}",
            body,
            attachment_path="matches.html" if Path("matches.html").exists() else None,
        )
        print("Sent new-opportunities alert email to", recipient)
    elif not app_pw:
        print("GMAIL_APP_PASSWORD / SMTP_APP_PASSWORD not set; skipped SMTP email send.")


if __name__ == "__main__":
    main()
