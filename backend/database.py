from sqlalchemy import create_engine, Column, String, Text, DateTime, Integer, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

DATABASE_URL = "sqlite:///./jobs.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
)


@event.listens_for(engine, "connect")
def _wal(dbapi_conn, _):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.close()


SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    source_id = Column(String, unique=True, index=True)   # e.g. "remoteok-12345"
    source = Column(String)                                # remoteok | wwr | hn
    title = Column(String)
    company = Column(String)
    location = Column(String)
    remote = Column(String)                                # remote | hybrid | onsite | unknown
    salary = Column(String, nullable=True)
    url = Column(String)
    description = Column(Text)
    posted_at = Column(DateTime, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    # AI-generated
    match_score = Column(Integer)                          # 1-10
    match_reason = Column(Text)
    cover_letter = Column(Text, nullable=True)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
