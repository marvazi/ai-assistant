from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.config import settings

engine =create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)

def get_db()->Iterator[Session]:
    with SessionLocal() as db:
        yield db