from typing import Generator

from sqlalchemy.orm import Session

from database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Open a database session for one request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
