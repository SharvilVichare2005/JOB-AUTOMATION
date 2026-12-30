"""Send the latest scan report by email. No applications are submitted."""
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

def send_report(subject: str, body: str) -> None:
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    sender = os.environ["SMTP_USERNAME"]
    password = os.environ["SMTP_APP_PASSWORD"]
    recipient = os.environ.get("JOB_ALERT_RECIPIENT", sender)
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    resume = os.environ.get("RESUME_PATH")
    if resume and Path(resume).is_file():
        message.add_attachment(Path(resume).read_bytes(), maintype="application", subtype="pdf", filename=Path(resume).name)
    with smtplib.SMTP_SSL(host, port) as smtp:
        smtp.login(sender, password)
        smtp.send_message(message)

if __name__ == "__main__":
    report = Path(os.environ.get("REPORT_PATH", "matches.html"))
    send_report(os.environ.get("JOB_ALERT_SUBJECT", "New AI/ML job matches"), report.read_text(encoding="utf-8") if report.exists() else "No new matches.")
