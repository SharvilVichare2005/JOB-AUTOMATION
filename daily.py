from autofill import *
from html import escape
from finder import contains

def daily():
    skills,data=profile()
    data["email"]="sharvilvichare2704@gmail.com"
    pending=[]
    with ThreadPoolExecutor(8) as pool:
        for board,jobs in zip(boards,pool.map(fetch,boards)):
            for job in jobs or []:
                row=match(job,skills)
                if not row:
                    continue
                score,kind,title,loc,shared,_,link=row
                if not contains(r"ai|ml|aiml|genai|machine learning|artificial intelligence|deep learning|computer vision",title):
                    continue
                if kind!="Internship" and not contains("engineer",title):
                    continue
                url=form_url(board,job["id"])
                strong=len(shared)>=2 and kind!="Check experience" and not contains("sales|marketing|product manager|recruiting|operations|writer",title)
                print("DRAFT" if strong else "REVIEW",board,title,loc,shared,link,flush=True)
                if strong:
                    pending.append((url,board,job["id"],title))

    for url,board,jid,title in pending:
        folder=Path("drafts")
        folder.mkdir(exist_ok=True)
        draft=folder/f"{board}-{jid}.html"
        if draft.exists():
            continue
        fields="".join(f'<p><label>{escape(k)}<br><input size="46" value="{escape(v)}"></label>' for k,v in data.items())
        draft.write_text(f'<!doctype html><meta charset=utf-8><style>body{{max-width:600px;margin:4em auto;font:17px Segoe UI}}input{{padding:8px}}</style><h2>{escape(title)} at {escape(board)}</h2>Local preview only. Changes are temporary.{fields}<p><a href="{escape(url)}" rel="noreferrer">Review employer form</a>',encoding="utf8")

if __name__=="__main__":
    daily()

