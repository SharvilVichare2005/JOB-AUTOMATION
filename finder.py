import json, re, sys, html, webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime
from urllib.request import urlopen
from urllib.parse import quote_plus
import pymupdf
boards = "enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio".split()

skills = "Python|TensorFlow|Keras|Scikit-learn|OpenCV|Deep Learning|Computer Vision|Object Detection|YOLO|LLM|LangGraph|RAG|FastAPI|SQL|PostgreSQL|Docker|React|Next.js|TypeScript|Machine Learning|JavaScript|C++|PyTorch|Kubernetes|AWS|Spark|Java".split("|")
def contains(pattern, text):
    return re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I)

def extract(text):
    return {s for s in skills if contains(re.escape(s) + ("s?|large language models?" if s=="LLM" else ""), text)}

def match(job, profile):
    if str(job.get('id')) == '7723230003':  # Enterpret receipt confirmed in Gmail
        return
    title, loc = job["title"], job["location"]["name"]
    if not contains("india|bengaluru|bangalore|pune|mumbai|hyderabad|delhi|gurugram|gurgaon|noida|chennai|kolkata|worldwide",loc):
        return
    if contains("senior|sr|staff|lead|manager|principal|director|head|architect|ii|iii|iv|sales|recruiter|marketing|support",title):
        return
    ai = contains("ai|ml|aiml|genai|machine learning|deep learning|computer vision|data scien(?:ce|tist)|llms?|artificial intelligence|nlp|applied scientist",title)
    if not ai and not contains("software|sde|backend|back.end|full.stack|python|data analyst|data engineer|frontend",title):
        return
    desc = re.sub("<[^>]+>", " ", html.unescape(job["content"]))
    intern = contains("interns?|internships?",title)
    junior = contains("junior|graduate|new grad|fresher|trainee|associate|i|1|entry.level|early career",title)
    if not intern and contains(r"(?:[3-9]|\d{2})\+?\s*years? (?:of )?(?:relevant |professional |industry |work )?experience",desc):
        return
    found = extract(title+" "+desc)
    shared = sorted(found & profile)
    if not (intern or junior) and not (ai and len(shared)>=2):
        return
    if not ai and not shared:
        return
    kind = "Internship" if intern else "Early career" if junior else "Check experience"
    score = 5*bool(ai)+7*bool(intern)+4*bool(junior)+min(6,len(shared))
    return score,kind,title,loc,shared,sorted(found-profile),job["absolute_url"]

def fetch(board):
    try:
        with urlopen(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true",timeout=20) as response:
            return json.load(response)["jobs"]
    except Exception as error:
        print(board,error)
        return None

if __name__=="__main__":
    resume = sys.argv[1] if len(sys.argv)>1 else r"D:\B.Tech\Sharvil_AIML.pdf"
    with pymupdf.open(resume) as pdf:
        profile = extract(" ".join(page.get_text() for page in pdf))
    if not profile:
        sys.exit("No recognized skills. Use a searchable PDF.")
    rows, unavailable = {}, []
    with ThreadPoolExecutor(8) as pool:
        for board, jobs in zip(boards,pool.map(fetch,boards)):
            if jobs is None:
                unavailable.append(board)
            for job in jobs or []:
                row = match(job,profile)
                if row and row[-1].startswith("https://"):
                    rows[row[-1]] = (*row,board)
    if len(unavailable)==len(boards):
        sys.exit("All boards unavailable. Previous report preserved.")
    ordered = sorted(rows.values(),reverse=True)
    for row in ordered[:12]:
        print(row[1:4],row[-1])
    print(len(rows),"results")
    e = html.escape
    page = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Role finder</title>
    <style>body{background:#eff4f2;color:#143837;font:16px/1.55 Segoe UI,sans-serif;margin:5vh auto;width:min(92%,880px)}article{background:white;padding:22px;margin:14px 0;border-radius:15px}h1{font-size:40px;letter-spacing:-1px;margin:10px 0}h2{margin:6px 0;font-size:21px}a{color:#006852}small{color:#496361}input,select{font:inherit;border:1px solid #99b3ad;padding:9px;border-radius:8px;max-width:90%}b{color:#006852}summary{cursor:pointer}</style>"""
    page += f"<b>INDIA &nbsp; / &nbsp; {datetime.now():%d %b %Y, %H:%M}</b><h1>{len(rows)} potential matches</h1>"
    page += f"<details><summary>{len(profile)} resume skills &middot; {len(boards)-len(unavailable)} boards checked</summary>{', '.join(sorted(profile))}<p>Unavailable boards &mdash; {', '.join(unavailable) or 'None'}</details>"
    page += """<p>Ranked by career stage, AI relevance and shared keywords. Verify eligibility, dates and location before applying.</p>
    <input placeholder="Search skills, city or company" id=q><select id=k><option value="">All roles</option><option>Internship</option><option>Early career</option><option>Check experience</option></select> <span id=count></span>"""
    for _,kind,title,loc,shared,missing,url,board in ordered:
        page += f"""<article data-kind="{kind}"><b>{kind}</b> &middot; {e(board.title())} &middot; {e(loc)}
        <h2><a href="{e(url)}" target="_blank" rel="noopener">{e(title)} &#8599;</a></h2>
        Shared skills &mdash; {', '.join(shared) or 'Title match only'}<br>
        <small>Also mentioned in listing &mdash; {', '.join(missing) or 'No additional tracked skills'}</small></article>"""
    page += """<script>function filter(){let n=0;for(const a of document.querySelectorAll('article')){
    a.hidden=!!((k.value&&k.value!==a.dataset.kind)||!a.innerText.toLowerCase().includes(q.value.toLowerCase()));if(!a.hidden)n++}
    count.textContent=n+' shown'}q.oninput=k.onchange=filter;filter()</script><h2>Search more listings</h2>"""
    for role in ["Computer Vision Intern","Generative AI Intern","Machine Learning Engineer New Grad","Python Developer Fresher"]:
        page += f'<p><a href="https://www.linkedin.com/jobs/search/?keywords={quote_plus(role)}&amp;location=India">{role} on LinkedIn</a>'
    report = Path(__file__).with_name("matches.html").resolve()
    report.write_text(page,encoding="utf8")
    if "--open" in sys.argv:
        webbrowser.open(report.as_uri())


