from autofill import *
skills,_=profile()
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge")
    for _,board,j,title,*rest in sorted(candidates(skills),reverse=True):
        print(board,title)
        page=b.new_page()
        url=form_url(board,j)
        page.goto(url,wait_until="domcontentloaded")
        page.context.set_offline(True)
        assert page.url==url and any(job["id"]==j and job["title"]==title for job in fetch(board) or [])
        if page.locator("#first_name").count():
            fill(page,dict(first_name="Test",last_name="Example",email="test@example.com",phone="9000000000",linkedin="https://example.com",github="https://example.com"))
            assert page.locator("#email").input_value()=="test@example.com"
        page.close()
    b.close()

