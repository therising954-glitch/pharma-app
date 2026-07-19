from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from .config import cfg

engine = create_engine(cfg.db_url, connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def db():
    s = Session()
    try:
        yield s
    finally:
        s.close()
