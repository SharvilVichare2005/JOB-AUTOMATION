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
SELF_ALERT_SUBJECT_RE = re.compile(
    r"(Direct AI/ML CV match|New AI/ML Opportunities|AI/ML Alert|AI/ML Digest|\[HR/Resume Alert)",
    re.I,
)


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


def direct_apply_url(url: str, board_label: str) -> str:
    m = re.match(r"https://job-boards\.greenhouse\.io/([^/]+)/jobs/(\d+)", url or "")
    if m:
        return f"https://job-boards.greenhouse.io/embed/job_app?for={m.group(1)}&token={m.group(2)}"
    if "[lever]" in board_label and url:
        return url.rstrip("/") + "/apply"
    if "acuronai" in board_label:
        return "https://www.acuronai.com/careers/apply/ai-ml-intern"
    return url


def fetch_recent_gmail_activity(user, app_password, seen_hr_ids=None, days=21, limit=10):
    """Read recent unseen external HR/resume emails from Gmail via IMAP."""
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


def format_match_card(row, now_ist: str, hr_requests=None) -> tuple[str, str]:
    _, kind, title, loc, shared, _, url, board_label, dt_str, days, clues = row[:11]
    hr_emails = row[11] if len(row) > 11 else []
    company = board_label.split()[0].title()
    apply_url = direct_apply_url(url, board_label)
    loc_tag = "Pune onsite" if ("pune" in loc.lower() and "remote" not in loc.lower()) else ("Mumbai" if "mumbai" in loc.lower() else "remote")
    stage_tag = "intern" if kind == "Internship" else "early-career" if kind == "Early career" else "match"
    subject = f"Direct AI/ML CV match — {company} {title} ({loc_tag}, {stage_tag})"

    shared_text = ", ".join(shared) if shared else "Python, AI/ML"
    fit_bullets = [f"• Required/matched skills include {shared_text}."]
    lower_skills = shared_text.lower()
    if any(k in lower_skills for k in ("llm", "rag", "langgraph", "generative")):
        fit_bullets.append("• This directly matches your Axiom AI multi-agent/RAG and pgvector contract-review work (98.4% recall, 1.1% hallucination rate).")
    if any(k in lower_skills for k in ("vision", "opencv", "yolo", "sam", "onnx", "detection")):
        fit_bullets.append("• This directly aligns with your SceneAI computer vision workspace (YOLO26/YOLOv8/SAM 2.1, ONNX inference, dataset review).")
    fit_bullets.append("• Directly leverages your Python/FastAPI, PostgreSQL/Supabase, TypeScript/Next.js, and Docker experience.")

    signals = [
        f"• Role is {kind.lower()} in {loc} with {len(shared)} CV skill matches.",
        f"• Verified directly from {board_label}.",
    ]
    if clues:
        signals.append(f"• Detected process/company signals: {', '.join(clues)}.")
    if hr_emails:
        signals.append(f"• Direct HR / recruiting email(s): {', '.join(hr_emails)}.")
    if hr_requests:
        signals.append(f"• Related inbound Gmail HR activity: {hr_requests[0]}")

    quality = (
        f"This posting is within the preferred 72-hour window ({dt_str or 'today'}), newly discovered, and strongly aligned with your stack."
        if days <= 3
        else f"This posting is older than the 72-hour window ({dt_str or 'date unlisted'}), but it is newly discovered and strongly aligned with your priority stack."
    )

    lines = [
        "New verified AI/ML CV match",
        "",
        f"{company} — {title}",
        "",
        "Direct application form:",
        apply_url,
        f"Direct application page for {company} — {title}.",
        "",
        "Original listing:",
        url,
        "",
        f"Stage: {kind}",
        f"Location: {loc}",
        f"Posted / Updated: {dt_str or 'Not listed'}",
        f"Signals: {', '.join(clues) if clues else 'Standard ATS review'}",
        *( [f"Direct HR Email: {', '.join(hr_emails)}"] if hr_emails else [] ),
        f"Verified live: {now_ist}",
        "",
        "Eligibility:",
        "• Internship / early-career fit screened against 2027 BTech CSE AI/ML status.",
        "• No 2+ years experience blocker or PhD requirement detected.",
        "• Confirm immediate / January 2027 joining availability with the recruiter.",
        "",
        "Why this strongly fits:",
        *fit_bullets,
        "",
        "Concrete hiring signals:",
        *signals,
        "",
        "Fee policy:",
        "No registration, training, deposit, or application fee was detected on the listing. Do not pay if any fee is requested later.",
        "",
        "Verification:",
        "• The exact role URL responded live from the employer feed.",
        f"• Skill fit and location ({loc}) passed automated screening.",
        "• No data was entered and nothing was submitted automatically.",
        f"• Checked at {now_ist}.",
        "",
        "Quality note:",
        quality,
    ]
    return subject, "\n".join(lines)


def build_digest_body(new_jobs, gmail_items=None, hr_requests=None):
    now_ist = datetime.now(IST).strftime("%d %b %Y, %I:%M:%S %p IST")
    if not new_jobs:
        return ""
    blocks = []
    for row in new_jobs[:5]:
        _, card = format_match_card(row, now_ist, hr_requests=hr_requests)
        blocks.append(card)
    if len(new_jobs) > 5:
        extra = "\n".join(f"• {r[7].split()[0].title()} — {r[2]} ({r[3]}): {r[6]}" for r in new_jobs[5:15])
        blocks.append(f"Additional new matches ({len(new_jobs) - 5}):\n{extra}")
    return "\n\n------------------------------------------------------------\n\n".join(blocks)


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

    now_ist = datetime.now(IST).strftime("%d %b %Y, %I:%M:%S %p IST")
    body = build_digest_body(fresh, gmail_items, hr_requests=hr_requests)
    out_txt.write_text(body, encoding="utf8")

    top_sub, _ = format_match_card(fresh[0], now_ist, hr_requests=hr_requests)
    subject = top_sub if len(fresh) == 1 else f"Direct AI/ML CV match ({len(fresh)} new) — {fresh[0][7].split()[0].title()} {fresh[0][2]}"
    Path("daily_subject.txt").write_text(subject, encoding="utf8")
    print(f"Checked {total - len(unavailable)}/{total} sources: {len(fresh)} new opportunities -> {out_txt}")

    state["seen_urls"].extend(norm_url(r[6]) for r in fresh if norm_url(r[6]) not in seen_url_set)
    state["seen_hr_ids"].extend(new_hr_ids)
    save_state(state)

    if app_pw and os.environ.get("SKIP_SMTP_SEND") != "1":
        send_gmail(
            user,
            app_pw,
            recipient,
            subject,
            body,
            attachment_path="matches.html" if Path("matches.html").exists() else None,
        )
        print("Sent new-opportunities alert email to", recipient)
    elif not app_pw:
        print("GMAIL_APP_PASSWORD / SMTP_APP_PASSWORD not set; skipped SMTP email send.")


if __name__ == "__main__":
    main()
