import email
import imaplib
import os
import re
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

from finder import DEFAULT_PROFILE, collect_matches, load_profile

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_RECIPIENT = "sharvilvichare2704@gmail.com"
HR_RESUME_RE = re.compile(
    r"\b(hr|recruiter|talent|hiring|shortlist\w*|resume|cv|ai/?ml|machine learning|computer vision|genai|intern\w*|interview|assessment|telephonic|phone screen|call)\b",
    re.I,
)
HIGH_PRIORITY_HR_RE = re.compile(
    r"\b(shortlist\w*|send\s+(?:your\s+)?(?:resume|cv)|share\s+(?:your\s+)?(?:resume|cv)|updated\s+(?:resume|cv)|(?:resume|cv)\s+for\s+shortlist\w*|aiml|ai/?ml|machine learning|computer vision|genai|interview|assessment|telephonic|schedule\s+(?:a\s+)?call)\b",
    re.I,
)
BULK_SENDER_RE = re.compile(r"no[-_.]?reply|newsletter|digest|marketing|notifications?@", re.I)


def fetch_recent_gmail_activity(user, app_password, days=21, limit=10):
    """Read recent HR, resume-request, and job-application emails from Gmail via IMAP."""
    if not user or not app_password:
        return [], [], set()
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%d-%b-%Y")
    hr_requests, activity, applied = [], [], set()
    try:
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(user, app_password)
            imap.select("INBOX", readonly=True)
            _, data = imap.search(None, f'(SINCE "{since}")')
            ids = (data[0] or b"").split()[-80:]
            for msg_id in reversed(ids):
                _, raw = imap.fetch(msg_id, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE)])")
                if not raw or not isinstance(raw[0], tuple):
                    continue
                hdr = email.message_from_bytes(raw[0][1])
                subj = str(email.header.make_header(email.header.decode_header(hdr.get("Subject", ""))))
                frm = hdr.get("From", "")
                combined = f"{subj} {frm}"
                if not HR_RESUME_RE.search(combined):
                    continue
                line = f"{hdr.get('Date', '')[:16]} | {subj} ({frm})"
                if HIGH_PRIORITY_HR_RE.search(combined) and not BULK_SENDER_RE.search(frm):
                    if len(hr_requests) < limit:
                        hr_requests.append(line)
                elif len(activity) < limit:
                    activity.append(line)
                for token in re.findall(r"[a-z0-9]{4,}", combined.lower()):
                    applied.add(token)
    except Exception as exc:
        activity.append(f"Gmail IMAP read failed: {type(exc).__name__}")
    return hr_requests, activity, applied


def build_digest_body(ordered, gmail_items, applied_tokens, hr_requests=None):
    hr_requests = hr_requests or []
    today = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    lines = [
        f"Daily AI/ML & Computer Vision Shortlist (Onsite Pune / Mumbai / Remote) — {today}",
        "Runs automatically in the cloud at 9:00 AM IST even when your PC is off.",
        "",
    ]
    if hr_requests:
        lines.append(f"PRIORITY — HR / Resume-Shortlist & AI/ML Outreach in Gmail ({len(hr_requests)}):")
        lines.extend(f"- {item}" for item in hr_requests)
        lines.append("")

    if gmail_items:
        lines.append("Other Recent Gmail Application / Portal Emails:")
        lines.extend(f"- {item}" for item in gmail_items)
        lines.append("")

    fresh = [r for r in ordered if r[7].split()[0].lower() not in applied_tokens]
    lines.append(f"Live Matches Found ({len(fresh)}):")
    for row in fresh[:15]:
        _, kind, title, loc, shared, _, url, board, dt_str, days, clues = row[:11]
        hr_emails = row[11] if len(row) > 11 else []
        tag = f" | {', '.join(clues)}" if clues else ""
        lines.append(f"- [{kind}] {title} ({board}) — {loc} | Updated {dt_str or 'n/a'} ({days}d){tag}")
        hr_note = f" | Direct HR Email: {', '.join(hr_emails)}" if hr_emails else ""
        lines.append(f"  Skills: {', '.join(shared) or 'Title match'}{hr_note} | {url}")

    lines.extend([
        "",
        "HR / Hiring Manager Posts Asking for AI/ML Intern Resumes (Past 7 Days):",
        "- LinkedIn Posts (Pune / Mumbai / Remote + Resume): https://www.linkedin.com/search/results/content/?keywords=%22AI%2FML%20intern%22%20OR%20%22Machine%20Learning%20intern%22%20%22resume%22%20%28%22Pune%22%20OR%20%22Mumbai%22%20OR%20%22Remote%22%29&datePosted=%22past-week%22",
        "- Internshala WFH AI/ML/CV: https://internshala.com/internships/work-from-home-artificial-intelligence-ai,computer-vision,machine-learning-internships/",
        "- Internshala Pune AI/ML/Python: https://internshala.com/internships/artificial-intelligence-ai,machine-learning,python-internship-in-pune/",
        "- insiderOne 10-min Assessments: https://www.insiderone.in/skills",
        "- Unstop Open ML/AI: https://unstop.com/internships?oppstatus=open&searchTerm=Machine%20Learning",
        "- Wellfound India Startups: https://wellfound.com/jobs",
        "",
        "Quick Reply / Cold Email to Send Resume for Shortlisting:",
        "Hi [Name], I'm Sharvil Vichare (B.Tech CSE AI & ML, 2027), available immediately for an AI/ML, Computer Vision, or GenAI internship. Built SceneAI (FastAPI + Next.js + YOLO26/SAM 2.1/ONNX) and Axiom AI (LangGraph + pgvector, 98.4% recall, 1.1% hallucination rate). Sharing my resume for shortlisting (GitHub: github.com/SharvilVichare2005 | +91-8263072405).",
    ])
    return "\n".join(lines)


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

    profile, _ = load_profile(r"D:\B.Tech\Sharvil_AIML.pdf")
    ordered, unavailable, total = collect_matches(profile or DEFAULT_PROFILE)
    hr_requests, gmail_items, applied = fetch_recent_gmail_activity(user, app_pw) if app_pw else ([], [], set())
    body = build_digest_body(ordered, gmail_items, applied, hr_requests=hr_requests)

    out_txt = Path("daily_digest.txt")
    out_txt.write_text(body, encoding="utf8")
    print(f"Checked {total - len(unavailable)}/{total} sources, {len(ordered)} matches -> {out_txt}")

    if app_pw:
        today = datetime.now(IST).strftime("%Y-%m-%d")
        prefix = f"[HR/Resume Alert: {len(hr_requests)}] " if hr_requests else ""
        send_gmail(
            user,
            app_pw,
            recipient,
            f"{prefix}AI/ML Digest (Pune/Mumbai/Remote) | {today} | {len(ordered)} matches",
            body,
            attachment_path="matches.html" if Path("matches.html").exists() else None,
        )
        print("Sent digest email to", recipient)
    else:
        print("GMAIL_APP_PASSWORD not set; skipped SMTP email send.")


if __name__ == "__main__":
    main()
