
from prefect import flow, task
from tenacity import retry, stop_after_attempt, wait_random_exponential
from playwright.sync_api import sync_playwright
import pandas as pd
import io, time
from sqlalchemy import text
from common.db import SessionLocal, ensure_schema
from common.storage import upload_bytes

DEMO_URL = "https://example.com"  # replace with your target

@task(retries=3, retry_delay_seconds=5)
def fetch_items():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(DEMO_URL, timeout=30000, wait_until='domcontentloaded')
        title = page.title()
        h1 = page.locator('h1').inner_text() if page.locator('h1').count() else title
        items = [{"title": h1, "url": DEMO_URL}]
        browser.close()
        return items

@task
def to_csv_bytes(rows):
    df = pd.DataFrame(rows)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode('utf-8')

@task
def upload_csv(data: bytes):
    key = f"scrapes/scrape_{int(time.time())}.csv"
    upload_bytes(key, data, 'text/csv')
    return key

@task
def insert_db(rows):
    ensure_schema()
    with SessionLocal() as s, s.begin():
        for r in rows:
            s.execute(text("INSERT INTO scraped_items (title, url) VALUES (:title, :url)"), r)

@flow(name="web_scrape_flow")
def run():
    rows = fetch_items()
    csv_bytes = to_csv_bytes(rows)
    key = upload_csv(csv_bytes)
    insert_db(rows)
    return {"uploaded": key, "rows": len(rows)}

if __name__ == '__main__':
    print(run())
