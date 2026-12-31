"""Send the latest scan report by email only when new matches exist."""
import os
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path


def _env(*names: str, default: str = "") -> str:
    for name in names:
        val = os.environ.get(name, "").strip()
        if val:
            return val
    return default


def send_report(subject: str, body: str) -> bool:
    host = _env("SMTP_HOST", default="smtp.gmail.com")
    port = int(_env("SMTP_PORT", default="465"))
    sender = _env("SMTP_USERNAME", "GMAIL_USER")
    password = _env("SMTP_APP_PASSWORD", "GMAIL_APP_PASSWORD").replace(" ", "")
    recipient = _env("JOB_ALERT_RECIPIENT", "DIGEST_RECIPIENT", default=sender)

    if not sender or not password:
        print(
            "Skipping email: SMTP_USERNAME and SMTP_APP_PASSWORD GitHub Secrets are not set. "
            "Add a 16-character Google App Password in Repo Settings -> Secrets and variables -> Actions."
        )
        return False

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    for var_name, maintype, subtype in (
        ("REPORT_PATH", "text", "html"),
        ("RESUME_PATH", "application", "pdf"),
    ):
        fpath = os.environ.get(var_name, "").strip()
        if fpath and Path(fpath).is_file():
            p = Path(fpath)
            if var_name == "REPORT_PATH" and p.suffix.lower() != ".html":
                continue
            message.add_attachment(p.read_bytes(), maintype=maintype, subtype=subtype, filename=p.name)

    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=20) as smtp:
                smtp.login(sender, password)
                smtp.send_message(message)
        else:
            with smtplib.SMTP(host, port, timeout=20) as smtp:
                smtp.starttls()
                smtp.login(sender, password)
                smtp.send_message(message)
        print(f"Sent alert email to {recipient}")
        return True
    except smtplib.SMTPAuthenticationError as exc:
        print(f"SMTP authentication failed for {sender}: check your 16-char Google App Password ({exc.smtp_code}).", file=sys.stderr)
        raise
    except smtplib.SMTPServerDisconnected as exc:
        print(
            f"SMTP server closed connection during login ({host}:{port}, user={sender!r}). "
            "Verify SMTP_USERNAME is your full Gmail address and SMTP_APP_PASSWORD is a valid 16-character Google App Password.",
            file=sys.stderr,
        )
        raise


if __name__ == "__main__":
    summary_path = Path(os.environ.get("SUMMARY_PATH", "daily_digest.txt"))
    subject_path = Path(os.environ.get("SUBJECT_PATH", "daily_subject.txt"))
    only_new = os.environ.get("ONLY_NEW", "1") != "0"
    if only_new and not summary_path.is_file():
        print("No new opportunities or HR alerts; skipping email.")
        sys.exit(0)
    report = Path(os.environ.get("REPORT_PATH", "matches.html"))
    body = (
        summary_path.read_text(encoding="utf-8")
        if summary_path.is_file()
        else report.read_text(encoding="utf-8")
        if report.is_file()
        else ""
    )
    if not body.strip():
        print("Empty alert body; skipping email.")
        sys.exit(0)
    subject = (
        subject_path.read_text(encoding="utf-8").strip()
        if subject_path.is_file()
        else os.environ.get("JOB_ALERT_SUBJECT", "Direct AI/ML CV match")
    )
    send_report(subject, body)
