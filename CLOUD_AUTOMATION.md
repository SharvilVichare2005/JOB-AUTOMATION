# 24/7 Cloud Automation (Runs Anytime When PC Is Off)

A local Windows Task Scheduler job or local Antigravity sidecar stops whenever your PC is shut down or asleep. To notify you **at any time of day** (no 9–10 AM daily limit) whenever a new opening or a new HR / resume-shortlist email arrives, this repo provides two cloud options:

---

## Option 1 (Live & Active): Google Apps Script ([CloudJobs.gs](CloudJobs.gs))

Runs 24/7 on Google's cloud servers inside `sharvilvichare2704@gmail.com`:

- **No 9–10 AM limit:** Checks continuously on a **Minutes timer (Every 30 minutes)** and **only emails you when something new is found** (`newJobs.length > 0` or `newHrAlerts.length > 0`), so you get immediate alerts at any hour without spam when nothing changed.
- **Tracks both:**
  1. New **HR / Recruiter / Resume-Shortlist emails** in Gmail (`[HR/Resume Alert: N]`).
  2. New **AI/ML, CV, GenAI, Python** openings in **Onsite Pune, Mumbai, and Remote (India/Worldwide)** across Greenhouse, Lever, and official pages (`Acuron AI`, `S18LabX`), including extracted direct HR emails.

---

## Option 2 (Backup): GitHub Actions ([.github/workflows/job-alerts.yml](.github/workflows/job-alerts.yml) & [.github/workflows/daily-jobs.yml](.github/workflows/daily-jobs.yml))

Runs hourly (`30 * * * *`) and daily (`30 3 * * *`) on GitHub's cloud runners:

1. In GitHub → **Settings → Secrets and variables → Actions**, add:
   - `SMTP_USERNAME`: `sharvilvichare2704@gmail.com`
   - `SMTP_APP_PASSWORD`: a 16-character Google App Password (from `myaccount.google.com/apppasswords` with 2-Step Verification enabled)
   - `JOB_ALERT_RECIPIENT`: `sharvilvichare2704@gmail.com`
2. Each run scans public boards + Gmail IMAP (when configured) and emails `matches.html` + `daily_digest.txt` to `sharvilvichare2704@gmail.com`.
