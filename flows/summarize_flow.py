
from prefect import flow, task
from common.config import settings
from sqlalchemy import text
from common.db import SessionLocal

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

@task
def fetch_latest(n=5):
    with SessionLocal() as s:
        rows = s.execute(text("SELECT title, url, scraped_at FROM scraped_items ORDER BY scraped_at DESC LIMIT :n"), {"n": n}).fetchall()
        return [dict(r._mapping) for r in rows]

@task
def llm_summary(items):
    if not settings.OPENAI_API_KEY or OpenAI is None:
        return "(LLM disabled) Set OPENAI_API_KEY to enable summaries."
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    content = "\n".join(f"- {i['title']} ({i['url']})" for i in items)
    resp = client.chat.completions.create(model="gpt-4o-mini", messages=[
        {"role":"system","content":"Summarize the list of recent items in 3 bullet points."},
        {"role":"user","content":content}
    ], temperature=0.2)
    return resp.choices[0].message.content

@flow(name="summarize_latest")
def run():
    items = fetch_latest()
    summary = llm_summary(items)
    print(summary)
    return {"summary": summary}

if __name__ == '__main__':
    print(run())
