# Independent email alerts

The repository now includes a GitHub Actions workflow that scans hourly and runs the daily India-time report at 9:00 AM IST. It does not submit applications.

Add these repository secrets before enabling the workflow:

- `SMTP_USERNAME` — the Gmail address that sends alerts
- `SMTP_APP_PASSWORD` — a Gmail app password, never the account password
- `JOB_ALERT_RECIPIENT` — `sharvilvichare2704@gmail.com`
- `RESUME_B64` — base64 of the résumé PDF, if the scan needs résumé matching

GitHub Actions can pause scheduled workflows in inactive repositories and quotas or provider outages can delay messages. Google Apps Script remains the separate daily fallback. An internship by January 15 cannot be guaranteed, so verify each opening and apply promptly.
