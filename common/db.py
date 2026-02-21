
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from common.config import settings

_engine = create_engine(settings.POSTGRES_DSN, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=_engine)

def ensure_schema():
    with _engine.begin() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS scraped_items (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            scraped_at TIMESTAMPTZ DEFAULT now()
        );
        """))
