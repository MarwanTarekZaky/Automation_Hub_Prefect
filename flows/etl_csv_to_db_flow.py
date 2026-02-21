
from prefect import flow, task
import pandas as pd
import io
from common.storage import list_objects, download_object
from common.db import SessionLocal, ensure_schema
from sqlalchemy import text

@task
def list_latest(prefix='scrapes/'):
    keys = list_objects(prefix)
    return sorted(keys)[-5:]

@task
def load_csv_from_s3(key: str):
    tmp = f"/tmp/{key.replace('/', '_')}"
    download_object(key, tmp)
    return pd.read_csv(tmp)

@task
def upsert_df(df: pd.DataFrame):
    ensure_schema()
    with SessionLocal() as s, s.begin():
        for _, r in df.iterrows():
            s.execute(text("INSERT INTO scraped_items (title, url) VALUES (:title, :url)"), {"title": r['title'], "url": r['url']})

@flow(name="etl_csv_to_db")
def run():
    keys = list_latest()
    for k in keys:
        df = load_csv_from_s3(k)
        upsert_df(df)
    return {"processed": len(keys)}

if __name__ == '__main__':
    print(run())
