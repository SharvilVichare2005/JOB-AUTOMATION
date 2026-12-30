import os, sys, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent / ".packages"))
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
from finder import DEFAULT_PROFILE, boards, fetch, match, extract, pymupdf, ThreadPoolExecutor

resume = Path(os.environ.get("RESUME_PATH", r"D:\B.Tech\Sharvil_AIML.pdf"))
DEFAULT_DATA = {
    "first_name": "Sharvil",
    "last_name": "Vichare",
    "email": "sharvilvichare2704@gmail.com",
    "phone": "8263072405",
    "linkedin": "https://linkedin.com/in/sharvil-vichare-1bb7a0314",
    "github": "https://github.com/SharvilVichare2005",
}

def profile():
    if pymupdf is not None:
        try:
            with pymupdf.open(resume) as pdf:
                text = "\n".join(p.get_text() for p in pdf)
            first, last = text.splitlines()[0].title().split()
            return extract(text), {
                "first_name": first, "last_name": last,
                "email": re.search(r"[\w.+-]+@[\w.-]+", text)[0],
                "phone": re.search(r"\+91-(\d{10})", text)[1],
                "linkedin": "https://" + re.search(r"linkedin.com/in/[\w-]+", text)[0],
                "github": "https://" + re.search(r"github.com/[\w-]+", text)[0],
            }
        except Exception:
            pass
    return set(DEFAULT_PROFILE), dict(DEFAULT_DATA)

def form_url(board,job_id):
    return f"https://job-boards.greenhouse.io/embed/job_app?for={board}&token={int(job_id)}"

def candidates(skills):
    with ThreadPoolExecutor(8) as pool:
        for board, jobs in zip(boards,pool.map(fetch,boards)):
            for job in jobs or []:
                row = match(job,skills)
                if not row or row[1]=="Check experience":
                    continue
                score,kind,title,loc,shared = row[:5]
                if len(shared)>=3 or (kind=="Early career" and shared and re.search("software engineer|machine learning|python",title,re.I)):
                    yield score,board,job["id"],title,loc,kind,shared

def fill(page,data):
    page.set_default_timeout(4000)
    for key in ("first_name","last_name","email","phone"):
        field = page.locator("input#"+key)
        if field.count()==1 and field.is_visible() and not field.input_value():
            field.fill(("+91" if key=="phone" else "")+data[key])
            print("Filled",key)
    for key in ("linkedin","github"):
        field = page.get_by_label(re.compile("^"+key+r"(?: profile)?(?: url| link)?[ *:]*$",re.I))
        if field.count()==1 and field.is_visible() and not field.input_value():
            field.fill(data[key])
            print("Filled",key)
    for pattern,value in [(r"^Website[ *]*$",data["github"]), (r"^University[ *]*$","Kolhapur Institute of Technology"), (r"^End date year[ *]*$","2027")]:
        field=page.get_by_label(re.compile(pattern,re.I))
        if field.count()==1 and field.is_visible() and field.evaluate("el=>el.matches('input[type=text],input[type=url],input[type=number],textarea') && el.getAttribute('role') !== 'combobox'") and not field.input_value():
            field.fill(value)
    page.locator("#first_name").scroll_into_view_if_needed()

def main():
    skills,data=profile()
    print("Checking current listings...")
    choices=sorted(candidates(skills),reverse=True)
    for n,(_,board,job_id,title,loc,kind,shared) in enumerate(choices,1):
        print(n,board,title,loc,kind,", ".join(shared),sep=" | ")
    if not choices:
        print("No qualifying matches.")
        return
    if sync_playwright is None:
        sys.exit("Playwright is not installed. Run: pip install playwright && playwright install msedge")
    print("Opening a form enters contact details on the employer's site. Sites may save drafts.")
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",headless=False)
        context=browser.new_context(no_viewport=True)
        while browser.is_connected():
            choice=input("Enter a role number to autofill, or press Enter to close ALL review tabs: ").strip()
            if not choice:
                break
            if not choice.isdecimal() or not 1<=int(choice)<=len(choices):
                continue
            _,board,job_id,title,*_=choices[int(choice)-1]
            try:
                page=context.new_page()
                url=form_url(board,job_id)
                page.goto(url,wait_until="domcontentloaded")
                page.locator("#first_name").wait_for(timeout=12000)
                if page.url!=url or not any(job["id"]==job_id and job["title"]==title for job in fetch(board) or []):
                    print("Could not verify role. Skipped.")
                    continue
                fill(page,data)
                upload=page.locator('input#resume[type=file]')
                if upload.count()==1 and input("Upload your PDF to "+board+" for "+title+"? Type YES: ").strip()=="YES" and page.url==url:
                    upload.set_input_files(resume)
                print("Review the phone country code, PDF, eligibility and remaining questions in Edge. Submit manually.")
            except Exception as exc:
                print("Review manually:",type(exc).__name__)
        browser.close()

if __name__=="__main__":
    main()

