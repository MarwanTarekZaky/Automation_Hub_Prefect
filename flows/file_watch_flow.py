
from prefect import flow, task
import time, os
import pandas as pd
from sqlalchemy import text
from common.db import SessionLocal, ensure_schema

INBOX = os.path.abspath('data/inbox')
os.makedirs(INBOX, exist_ok=True)

@task
def process_csv(path: str):
    df = pd.read_csv(path)
    ensure_schema()
    with SessionLocal() as s, s.begin():
        for _, r in df.iterrows():
            s.execute(text("INSERT INTO scraped_items (title, url) VALUES (:title, :url)"), {"title": r['title'], "url": r['url']})

@flow(name="file_watch_flow")
def run(poll_seconds: int = 5):
    seen = set()
    print(f"Watching {INBOX} for new CSV files...")
    while True:
        for f in os.listdir(INBOX):
            if not f.endswith('.csv'): continue
            p = os.path.join(INBOX, f)
            if p in seen: continue
            seen.add(p)
            process_csv(p)
            print(f"Loaded {p}")
        time.sleep(poll_seconds)

if __name__ == '__main__':
    run()
