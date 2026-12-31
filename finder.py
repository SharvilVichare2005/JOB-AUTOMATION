import json, re, sys, html, webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import quote_plus
try:
    import pymupdf
except ImportError:
    pymupdf = None

OFFICIAL_PAGES = [
    {
        "board": "acuronai",
        "title": "AI/ML Intern — Computer Vision & Agentic AI",
        "location": "Pune (Onsite, Nashik Phata)",
        "url": "https://www.acuronai.com/careers/ai-ml-intern",
    },
    {
        "board": "s18labx",
        "title": "AI / Computer Vision Intern",
        "location": "Pune (Onsite/Hybrid) or Remote",
        "url": "https://s18labx.com/careers/ai-cv-intern/",
    },
]

boards = (
    "enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio "
    "canonical fractal phonepe cred razorpay meesho coinbase coursera gitlab "
    "airbnb scaleai togetherai anthropic datadog mongodb elastic newrelic "
    "hackerrank alphasense cloudsek dunnhumby freshprints instawork truecaller zenoti"
).split()

lever_boards = (
    "sarvam ai4bharat krutrim wadhwaniai qure.ai parallelldots uniphore yellowai "
    "haptik observeai browserstack postman meesho cred razorpay groww quizizz "
    "zerodha paytm upstox sprinto freshworks"
).split()

ashby_boards = "supabase elevenlabs modal perplexity".split()

skills = (
    "Python|TensorFlow|Keras|Scikit-learn|OpenCV|Deep Learning|Computer Vision|"
    "Object Detection|YOLO|SAM 2.1|RT-DETR|ONNX|LLM|LangGraph|RAG|FastAPI|SQL|"
    "PostgreSQL|Supabase|MongoDB|Docker|React|Next.js|TypeScript|Machine Learning|"
    "Generative AI|JavaScript|C++|PyTorch|Kubernetes|AWS|Spark|Java|WebLLM|WebGPU"
).split("|")

DEFAULT_PROFILE = {
    "Python", "TensorFlow", "Keras", "Scikit-learn", "OpenCV", "Deep Learning",
    "Computer Vision", "Object Detection", "YOLO", "SAM 2.1", "RT-DETR", "ONNX",
    "LLM", "LangGraph", "RAG", "FastAPI", "SQL", "PostgreSQL", "Supabase",
    "MongoDB", "Docker", "React", "Next.js", "TypeScript", "Machine Learning",
    "Generative AI", "JavaScript", "C++", "WebLLM", "WebGPU",
}

FOREIGN_REMOTE_RE = re.compile(
    r"\b(us|usa|united states|u\.s\.|uk|united kingdom|canada|ontario|toronto|"
    r"calgary|montreal|brazil|poland|israel|austria|germany|france|emea|europe|"
    r"latam|austin|seattle|san francisco|sf bay|nyc|new york|chicago|dallas|"
    r"houston|washington|dc|taipei|taiwan|singapore|japan|australia)\b",
    re.I,
)
PROCESS_PATTERNS = {
    "ISO Certified": r"iso[\s-]?(?:9001|27001|certified)",
    "Assessment / Task": r"assessment|assignment|take[- ]home|coding test|online test|hackerrank|codility|testgorilla|work sample",
    "CV Shortlist": r"cv shortlist|resume shortlist|shortlist(?:ed|ing)?\s+(?:from|via|based on|for)?\s*(?:your\s+)?(?:cv|resume)|(?:send|share|email|drop)\s+(?:your\s+)?(?:cv|resume)|(?:cv|resume)\s+(?:for|to)\s+shortlist\w*",
    "Direct HR / Phone": r"telephonic|phone call|phone screen|hr call|direct hr|no interview",
}
IGNORE_EMAIL_RE = re.compile(r"^(?:no[-_.]?reply|donotreply|privacy|legal|support|security|abuse|gdpr|dpo|compliance|billing|info@example)@", re.I)
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")


def contains(pattern, text):
    return re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I)


def extract(text):
    return {
        s for s in skills
        if contains(re.escape(s) + ("s?|large language models?" if s == "LLM" else ""), text)
    }


def is_target_location(loc, all_india=False):
    if not loc:
        return False
    if contains("pune|mumbai|navi mumbai|thane|worldwide|anywhere|work from home|wfh", loc):
        return True
    if contains("remote", loc):
        if contains("india|apac|global|worldwide|anywhere", loc):
            return True
        return not FOREIGN_REMOTE_RE.search(loc)
    if all_india:
        return bool(contains("india|bengaluru|bangalore|hyderabad|delhi|gurugram|gurgaon|noida|chennai|kolkata", loc))
    return False


def process_clues(text):
    return [label for label, pat in PROCESS_PATTERNS.items() if contains(pat, text)]


def extract_hr_emails(text):
    found = []
    for addr in EMAIL_RE.findall(text or ""):
        low = addr.lower()
        if IGNORE_EMAIL_RE.search(low) or low.endswith((".png", ".jpg", ".svg", ".webp", ".example")):
            continue
        if low not in found:
            found.append(low)
    return found[:5]


def job_date(job):
    raw = job.get("first_published") or job.get("updated_at") or ""
    if not raw:
        return "", 9999
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        days = max(0, (datetime.now(timezone.utc) - dt).days)
        return dt.strftime("%Y-%m-%d"), days
    except ValueError:
        return raw[:10], 9999


def match(job, profile, all_india=False):
    if str(job.get("id")) == "7723230003":  # Enterpret receipt confirmed in Gmail
        return
    title, loc = job["title"], (job.get("location") or {}).get("name", "")
    if not is_target_location(loc, all_india=all_india):
        return
    if contains("senior|sr|staff|lead|manager|principal|director|head|architect|vp|ii|iii|iv|sales|recruiter|marketing|support|legal|finance|operations", title):
        return
    ai = contains("ai|ml|aiml|genai|generative ai|machine learning|deep learning|computer vision|data scien(?:ce|tist)|llms?|artificial intelligence|nlp|applied scientist", title)
    if not ai and not contains("software|sde|backend|back.end|full.stack|python|data analyst|data engineer|frontend|developer", title):
        return
    desc = re.sub("<[^>]+>", " ", html.unescape(job.get("content") or ""))
    intern = contains("interns?|internships?", title)
    junior = contains("junior|graduate|new grad|fresher|trainee|associate|i|1|entry.level|early career", title)
    if not intern and contains(r"(?:[2-9]|\d{2})\+?\s*years?\b.{0,30}\bexperience", desc):
        return
    if contains(r"phd required|must hold a phd|doctorate required|must have graduated|training fee|registration fee|security deposit|pay to intern|unpaid internship", desc):
        return
    found = extract(title + " " + desc)
    shared = sorted(found & profile)
    if not (intern or junior) and not (ai and len(shared) >= 2):
        return
    if not ai and not shared:
        return
    kind = "Internship" if intern else "Early career" if junior else "Check experience"
    _, days = job_date(job)
    recency_bonus = 8 if days <= 3 else 5 if days <= 7 else 2 if days <= 21 else 0
    clue_bonus = 2 if process_clues(desc) else 0
    city_bonus = 2 if contains("pune|mumbai|remote|worldwide", loc) else 0
    score = 5 * bool(ai) + 7 * bool(intern) + 4 * bool(junior) + min(6, len(shared)) + recency_bonus + clue_bonus + city_bonus
    return score, kind, title, loc, shared, sorted(found - profile), job["absolute_url"]


def fetch(board):
    try:
        req = Request(
            f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urlopen(req, timeout=15) as response:
            return json.load(response)["jobs"]
    except Exception:
        return None


def fetch_lever(board):
    try:
        req = Request(
            f"https://api.lever.co/v0/postings/{board}?mode=json",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urlopen(req, timeout=15) as response:
            postings = json.load(response)
        jobs = []
        for p in postings:
            loc = ((p.get("categories") or {}).get("location") or "").strip()
            wp = (p.get("workplaceType") or "").strip()
            loc_name = f"{loc} ({wp})" if wp and wp.lower() not in loc.lower() else (loc or wp)
            desc = (p.get("descriptionPlain") or "") + " " + " ".join(
                f"{x.get('text', '')} {x.get('content', '')}" for x in (p.get("lists") or [])
            )
            ts = p.get("createdAt")
            iso = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat() if ts else ""
            jobs.append({
                "id": p.get("id"),
                "title": p.get("text", ""),
                "location": {"name": loc_name},
                "content": desc,
                "absolute_url": p.get("hostedUrl", ""),
                "updated_at": iso,
                "first_published": iso,
            })
        return jobs
    except Exception:
        return None


def fetch_ashby(board):
    try:
        req = Request(
            f"https://api.ashbyhq.com/posting-api/job-board/{board}",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urlopen(req, timeout=15) as response:
            postings = json.load(response).get("jobs", [])
        jobs = []
        for p in postings:
            loc = p.get("location") or ("Remote" if p.get("isRemote") else "")
            if p.get("isRemote") and "remote" not in loc.lower():
                loc = f"{loc} (Remote)".strip()
            iso = p.get("publishedAt") or ""
            jobs.append({
                "id": p.get("id") or p.get("jobUrl"),
                "title": p.get("title", ""),
                "location": {"name": loc},
                "content": p.get("descriptionPlain") or p.get("descriptionHtml") or "",
                "absolute_url": p.get("jobUrl", ""),
                "updated_at": iso,
                "first_published": iso,
            })
        return jobs
    except Exception:
        return None


def fetch_remote_feeds(feed_name):
    urls = {
        "remotive_dev": "https://remotive.com/api/remote-jobs?category=software-dev&limit=50",
        "remotive_data": "https://remotive.com/api/remote-jobs?category=data&limit=50",
        "himalayas": "https://himalayas.app/jobs/api?limit=50",
    }
    try:
        req = Request(urls[feed_name], headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=15) as response:
            postings = json.load(response).get("jobs", [])
        jobs = []
        for p in postings:
            if feed_name == "himalayas":
                locs = p.get("locationRestrictions") or []
                loc = ", ".join(locs) if locs else "Worldwide"
                iso_ts = p.get("pubDate")
                iso = datetime.fromtimestamp(iso_ts, tz=timezone.utc).isoformat() if isinstance(iso_ts, (int, float)) else ""
                url = p.get("applicationLink") or p.get("guid") or ""
            else:
                loc = p.get("candidate_required_location") or "Worldwide"
                iso = p.get("publication_date") or ""
                url = p.get("url") or ""
            jobs.append({
                "id": p.get("id") or p.get("guid") or url,
                "title": p.get("title", ""),
                "location": {"name": loc},
                "content": p.get("description") or "",
                "absolute_url": url,
                "updated_at": iso,
                "first_published": iso,
            })
        return jobs
    except Exception:
        return None


def fetch_official(cfg):
    """Fetch an official company career page and normalize to a job dict if open."""
    try:
        req = Request(cfg["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=15) as response:
            raw = response.read().decode("utf8", "ignore")
        text = re.sub(r"<[^>]+>", " ", html.unescape(raw))
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) < 200 or re.search(r"\b(position closed|no longer accepting|applications? closed|page not found)\b", text, re.I):
            return []
        return [{
            "id": cfg["board"],
            "title": cfg["title"],
            "location": {"name": cfg["location"]},
            "content": text,
            "absolute_url": cfg["url"],
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "first_published": "",
        }]
    except Exception:
        return None


def load_profile(resume_path):
    if pymupdf is None:
        return set(DEFAULT_PROFILE), False
    try:
        with pymupdf.open(resume_path) as pdf:
            profile = extract(" ".join(page.get_text() for page in pdf))
        return profile or set(DEFAULT_PROFILE), True
    except Exception:
        return set(DEFAULT_PROFILE), False


def collect_matches(profile, all_india=False):
    sources = (
        [("greenhouse", b) for b in boards]
        + [("lever", b) for b in lever_boards]
        + [("ashby", b) for b in ashby_boards]
        + [("feed", f) for f in ("remotive_dev", "remotive_data", "himalayas")]
        + [("official", cfg) for cfg in OFFICIAL_PAGES]
    )
    rows, unavailable = {}, []
    with ThreadPoolExecutor(12) as pool:
        futs = []
        for src, item in sources:
            fn = (
                fetch if src == "greenhouse"
                else fetch_lever if src == "lever"
                else fetch_ashby if src == "ashby"
                else fetch_remote_feeds if src == "feed"
                else fetch_official
            )
            futs.append(pool.submit(fn, item))
        for (src, item), jobs in zip(sources, [f.result() for f in futs]):
            board = item["board"] if src == "official" else item
            if jobs is None:
                unavailable.append(f"{board}({src[0]})")
            for job in jobs or []:
                row = match(job, profile, all_india=all_india)
                if row and row[-1].startswith("https://"):
                    desc = re.sub("<[^>]+>", " ", html.unescape(job.get("content") or ""))
                    dt_str, days = job_date(job)
                    clues = process_clues(desc)
                    hr_emails = extract_hr_emails(desc)
                    rows[row[-1]] = (*row, f"{board} [{src}]", dt_str, days, clues, hr_emails)
    ordered = sorted(rows.values(), key=lambda r: (r[0], -r[9]), reverse=True)
    return ordered, unavailable, len(sources)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    all_india = "--all-india" in sys.argv
    resume = args[0] if args else r"D:\B.Tech\Sharvil_AIML.pdf"
    profile, from_pdf = load_profile(resume)

    ordered, unavailable, total_sources = collect_matches(profile, all_india=all_india)
    if len(unavailable) == total_sources:
        sys.exit("All boards unavailable. Previous report preserved.")
    for row in ordered[:15]:
        print(row[1:4], row[7], row[8], row[10])
    print(len(ordered), "results")

    e = html.escape
    scope = "ALL INDIA + REMOTE" if all_india else "PUNE / MUMBAI / REMOTE"
    page = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Role finder</title>
    <style>body{background:#eff4f2;color:#143837;font:16px/1.55 Segoe UI,sans-serif;margin:5vh auto;width:min(92%,920px)}article{background:white;padding:22px;margin:14px 0;border-radius:15px}h1{font-size:38px;letter-spacing:-1px;margin:10px 0}h2{margin:6px 0;font-size:21px}a{color:#006852}small{color:#496361}input,select{font:inherit;border:1px solid #99b3ad;padding:8px 10px;border-radius:8px;max-width:90%;margin-right:6px;margin-bottom:6px}b{color:#006852}.tag{display:inline-block;background:#dff0ea;color:#0b5345;padding:2px 8px;border-radius:999px;font-size:12px;margin-right:6px}summary{cursor:pointer}</style>"""
    page += f"<b>{scope} &nbsp; / &nbsp; {datetime.now():%d %b %Y, %H:%M}</b><h1>{len(ordered)} potential matches</h1>"
    page += f"<details><summary>{len(profile)} skills ({'PDF' if from_pdf else 'CV fallback'}) &middot; {total_sources-len(unavailable)}/{total_sources} sources checked</summary>{', '.join(sorted(profile))}<p>Unavailable &mdash; {', '.join(unavailable) or 'None'}</details>"
    page += """<p>Ranked by AI/intern fit, shared skills, recency, and hiring-process clues. Always verify 2027 eligibility and location.</p>
    <div><input placeholder="Search skills, city or company" id=q>
    <select id=k><option value="">All stages</option><option>Internship</option><option>Early career</option><option>Check experience</option></select>
    <select id=loc><option value="">All target locations</option><option value="pune_onsite">Pune (Onsite / In-Office)</option><option value="pune">Pune (All)</option><option value="mumbai">Mumbai</option><option value="remote">Remote / Worldwide</option></select>
    <select id=proc><option value="">Any process</option><option value="Assessment / Task">Assessment / Task</option><option value="CV Shortlist">CV Shortlist</option><option value="Direct HR / Phone">Direct HR / Phone</option></select>
    <select id=rec><option value="">Any date</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option></select>
    <span id=count></span></div>"""
    for _, kind, title, loc, shared, missing, url, board, dt_str, days, clues, hr_emails in ordered:
        clue_html = "".join(f'<span class="tag">{e(c)}</span>' for c in clues)
        date_badge = f"Updated {e(dt_str)} ({days}d ago)" if dt_str else "Date unknown"
        hr_html = f'<br><small>HR / Recruiting contact &mdash; {", ".join(e(m) for m in hr_emails)}</small>' if hr_emails else ""
        page += f"""<article data-kind="{kind}" data-loc="{e(loc.lower())}" data-clues="{e('|'.join(clues))}" data-days="{days}"><b>{kind}</b> &middot; {e(board.title())} &middot; {e(loc)} &middot; <small>{date_badge}</small>
        <h2><a href="{e(url)}" target="_blank" rel="noopener">{e(title)} &#8599;</a></h2>
        {clue_html}Shared skills &mdash; {', '.join(shared) or 'Title match only'}<br>
        <small>Also mentioned &mdash; {', '.join(missing) or 'No additional tracked skills'}</small>{hr_html}</article>"""
    page += """<script>function filter(){let n=0;const maxD=rec.value?Number(rec.value):99999;for(const a of document.querySelectorAll('article')){
    const isRemote=a.dataset.loc.includes('remote')||a.dataset.loc.includes('worldwide')||a.dataset.loc.includes('anywhere');
    const locOk=!loc.value||(loc.value==='remote'?isRemote:loc.value==='pune_onsite'?(a.dataset.loc.includes('pune')&&!isRemote):a.dataset.loc.includes(loc.value));
    const procOk=!proc.value||a.dataset.clues.split('|').includes(proc.value);
    const hide=(k.value&&k.value!==a.dataset.kind)||!locOk||!procOk||(Number(a.dataset.days)>maxD)||!a.innerText.toLowerCase().includes(q.value.toLowerCase());
    a.hidden=!!hide;if(!a.hidden)n++}
    count.textContent=n+' shown'}q.oninput=k.onchange=loc.onchange=proc.onchange=rec.onchange=filter;filter()</script><h2>Search more listings</h2>"""
    portal_links = [
        ("Internshala — WFH AI/ML/CV", "https://internshala.com/internships/work-from-home-artificial-intelligence-ai,computer-vision,machine-learning-internships/"),
        ("Internshala — Pune AI/ML/Python", "https://internshala.com/internships/artificial-intelligence-ai,machine-learning,python-internship-in-pune/"),
        ("Internshala — Mumbai AI/ML/Python", "https://internshala.com/internships/artificial-intelligence-ai,machine-learning,python-internship-in-mumbai/"),
        ("insiderOne — 10-min Skill Assessments", "https://www.insiderone.in/skills"),
        ("Unstop — AI/ML Internships & Challenges", "https://unstop.com/internships?oppstatus=open&searchTerm=Machine%20Learning"),
        ("Wellfound — India AI/ML Startups", "https://wellfound.com/jobs"),
        ("LinkedIn Posts — HR Asking for AI/ML Intern Resumes (Past Week)", "https://www.linkedin.com/search/results/content/?keywords=%22AI%2FML%20intern%22%20OR%20%22Machine%20Learning%20intern%22%20%22resume%22%20%28%22Pune%22%20OR%20%22Mumbai%22%20OR%20%22Remote%22%29&datePosted=%22past-week%22"),
    ]
    for label, purl in portal_links:
        page += f'<p><a href="{e(purl)}" target="_blank" rel="noopener">{e(label)} &#8599;</a>'
    for role in ["Computer Vision Intern", "Generative AI Intern", "Machine Learning Engineer Intern", "Python FastAPI Intern"]:
        page += f'<p><a href="https://www.linkedin.com/jobs/search/?keywords={quote_plus(role)}&amp;location=Pune%2C%20Maharashtra%2C%20India&amp;f_TPR=r604800" target="_blank" rel="noopener">{e(role)} (Pune, past 7d) &#8599;</a>'
        page += f' &middot; <a href="https://www.linkedin.com/jobs/search/?keywords={quote_plus(role)}&amp;location=Mumbai%2C%20Maharashtra%2C%20India&amp;f_TPR=r604800" target="_blank" rel="noopener">Mumbai &#8599;</a>'
        page += f' &middot; <a href="https://www.linkedin.com/jobs/search/?keywords={quote_plus(role)}&amp;location=India&amp;f_WT=2&amp;f_TPR=r604800" target="_blank" rel="noopener">Remote India &#8599;</a>'
    report = Path(__file__).with_name("matches.html").resolve()
    report.write_text(page, encoding="utf8")
    if "--open" in sys.argv:
        webbrowser.open(report.as_uri())
