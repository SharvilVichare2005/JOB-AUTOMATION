from autofill import *
from html import escape
from finder import contains, job_date, process_clues

def daily():
    skills, data = profile()
    data["email"] = "sharvilvichare2704@gmail.com"
    pending = []
    with ThreadPoolExecutor(8) as pool:
        for board, jobs in zip(boards, pool.map(fetch, boards)):
            for job in jobs or []:
                row = match(job, skills)
                if not row:
                    continue
                score, kind, title, loc, shared, _, link = row
                if not contains(r"ai|ml|aiml|genai|machine learning|artificial intelligence|deep learning|computer vision|python|software", title):
                    continue
                if kind not in ("Internship", "Early career") and not contains("engineer", title):
                    continue
                url = form_url(board, job["id"])
                desc = job.get("content") or ""
                dt_str, days = job_date(job)
                clues = process_clues(desc)
                strong = (
                    len(shared) >= 2
                    and kind != "Check experience"
                    and not contains("sales|marketing|product manager|recruiting|operations|writer", title)
                )
                print(
                    "DRAFT" if strong else "REVIEW",
                    board, title, loc, dt_str or "n/a", f"{days}d", clues or ["standard"], shared, link,
                    flush=True,
                )
                if strong:
                    pending.append((url, board, job["id"], title, loc, dt_str, clues))

    for url, board, jid, title, loc, dt_str, clues in pending:
        folder = Path("drafts")
        folder.mkdir(exist_ok=True)
        draft = folder / f"{board}-{jid}.html"
        if draft.exists():
            continue
        fields = "".join(f'<p><label>{escape(k)}<br><input size="46" value="{escape(v)}"></label>' for k, v in data.items())
        meta = f"<p><small>Location: {escape(loc)} | Updated: {escape(dt_str or 'n/a')} | Process clues: {escape(', '.join(clues) or 'None stated')}</small></p>"
        draft.write_text(
            f'<!doctype html><meta charset=utf-8><style>body{{max-width:600px;margin:4em auto;font:17px Segoe UI}}input{{padding:8px}}</style>'
            f'<h2>{escape(title)} at {escape(board)}</h2>{meta}Local preview only. Changes are temporary.{fields}'
            f'<p><a href="{escape(url)}" rel="noreferrer">Review employer form</a>',
            encoding="utf8",
        )

if __name__ == "__main__":
    daily()
