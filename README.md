# JOB-AUTOMATION

Automated AI/ML, Computer Vision, and Generative AI internship & early-career job discovery, verification, and application assistant built for **Sharvil Vichare** (B.Tech CSE AI & ML, 2027).

---

## Architecture

```mermaid
flowchart LR
    Sources["ATS & Feeds<br/>(Greenhouse, Lever, Ashby,<br/>Remotive, Himalayas, Official Sites)"] --> CloudGS["CloudJobs.gs<br/>(Google Apps Script, 30-min cloud trigger)"]
    Sources --> Finder["finder.py<br/>(Local + GitHub Actions scanner)"]
    Gmail["Gmail Inbox<br/>(Applied-company & HR dedup)"] --> CloudGS
    Gmail --> CloudEmail["cloud_email.py + notify_email.py"]
    Finder --> CloudEmail
    CloudGS -->|"Only when new jobs > 0"| AlertMail["Direct AI/ML CV match Email"]
    CloudEmail -->|"Only when new jobs > 0"| AlertMail
    Finder --> MatchesHTML["matches.html (Interactive Filter UI)"]
    Finder --> Autofill["autofill.py + daily.py<br/>(Playwright form pre-fill & review drafts)"]
```

---

## Key Components

| Component | Purpose |
| :--- | :--- |
| **[CloudJobs.gs](CloudJobs.gs)** | Runs 24/7 every 30 minutes in Google Cloud (PC off). Scans ATS + remote feeds + official pages, checks Gmail to avoid duplicate applications, stores compact `<9 KB` hashes, and sends `Direct AI/ML CV match` emails **only when new jobs are found**. |
| **[finder.py](finder.py)** | Multi-threaded Python scanner for **Pune (Onsite / All), Mumbai, and Remote (India / Worldwide)** roles. Extracts CV skills, recency, hiring-process clues (`ISO Certified`, `Assessment / Task`, `CV Shortlist`, `Direct HR / Phone`), and public HR emails into `matches.html`. |
| **[cloud_email.py](cloud_email.py) & [notify_email.py](notify_email.py)** | GitHub Actions email pipeline with `.alert_state.json` deduplication and matching `Direct AI/ML CV match` formatting. |
| **[autofill.py](autofill.py) & [daily.py](daily.py)** | Playwright Greenhouse embed pre-fill (contact info, LinkedIn, GitHub, university/2027) and local `drafts/` HTML previews for manual review/submit. |
| **[cloud-worker/](cloud-worker/)** | Cloudflare Worker + Durable Object ledger (`match.mjs`, `scan.mjs`, `suitability.mjs`, `application.mjs`, `ledger.mjs`, `vault.mjs`, `test.mjs`). |
| **[.github/workflows/](.github/workflows/)** | `job-alerts.yml` (hourly cached scan) & `daily-jobs.yml` (manual trigger). |

---

## Action & Setup Guides

- **[CLOUD_AUTOMATION.md](CLOUD_AUTOMATION.md)** — Google Apps Script & GitHub Actions 24/7 setup.
- **[SHORTLIST.md](SHORTLIST.md)** — Curated verified Pune, Mumbai, and Remote opportunities.
- **[URGENT_15JAN_PLAN.md](URGENT_15JAN_PLAN.md)** — Prioritized sprint plan for fast-turnaround internships.
- **[APPLY_KIT.md](APPLY_KIT.md)** — Ready-to-paste project pitches (`Axiom AI`, `SceneAI`) and HR outreach templates.

---

## Quick Run & Tests

```powershell
# Scan live boards and open interactive matches.html
python finder.py --open

# Run local Cloud Worker & filter tests
node cloud-worker/test.mjs
```
