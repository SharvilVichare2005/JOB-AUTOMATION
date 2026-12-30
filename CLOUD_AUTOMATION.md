# Daily 9:00 AM IST Cloud Automation (Works When PC Is Off)

A local Windows Task Scheduler job or local Antigravity sidecar stops whenever your PC is shut down or asleep. To guarantee your **9:00 AM IST** check + Gmail read/send runs **even when your PC is off**, this repo provides two cloud options:

---

## Option 1 (Recommended — Zero Secrets): Google Apps Script ([CloudJobs.gs](CloudJobs.gs))

Runs directly on Google's cloud servers inside your Google account with native Gmail access:

1. Open [script.google.com](https://script.google.com) signed in as `sharvilvichare2704@gmail.com` → **New project**.
2. Paste the full contents of [CloudJobs.gs](CloudJobs.gs) and save.
3. In the toolbar, select `testNow` and click **Run** once.
4. Google will prompt **Authorization required** → **Review permissions** → choose your account → **Allow** (grants `GmailApp` read access for recent application/HR receipts + `MailApp` permission to email your digest + `ScriptApp` daily trigger).
5. Next, select `install` and click **Run** once.
   - This creates a daily cloud trigger at **9:00 AM IST (`Asia/Kolkata`)** that runs every morning even when your PC is off.
   - Each run checks your last 21 days of Gmail application/HR emails, skips companies you already applied to, scans Greenhouse + Lever + official Pune/Remote pages (`Acuron AI`, `S18LabX`, `Canonical`), and emails your digest to `sharvilvichare2704@gmail.com`.

---

## Option 2 (Backup): GitHub Actions ([.github/workflows/daily-jobs.yml](.github/workflows/daily-jobs.yml))

Runs on GitHub's cloud runners every day at **03:30 UTC (9:00 AM IST)**:

1. Push the updated repo to `SharvilVichare2005/JOB-AUTOMATION`.
2. In GitHub → **Settings → Secrets and variables → Actions**, add:
   - `GMAIL_USER`: `sharvilvichare2704@gmail.com`
   - `GMAIL_APP_PASSWORD`: a 16-character Google App Password (from Google Account → Security → 2-Step Verification → App passwords).
3. On each 9:00 AM IST run (or manual **Run workflow** trigger), [cloud_email.py](cloud_email.py) reads recent Gmail application/HR emails via IMAP, runs [finder.py](finder.py), and emails the digest + `matches.html` to `sharvilvichare2704@gmail.com`.
