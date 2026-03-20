# LeveledLife Chronicle — Database Connection Setup
# Version: v0.2.0
#
# Creates the SQLAlchemy engine and session factory.
# All request handlers use get_db() to get a database session.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.core.config import settings

# Create the database engine using the connection string from settings.
# pool_pre_ping=True ensures stale connections are detected and recycled.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.debug,  # Log SQL statements in debug mode
)

# SessionLocal is a factory that produces new database sessions.
# autocommit=False means we control when commits happen.
# autoflush=False means we control when data is flushed to the DB.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a database session to FastAPI route handlers.

    Usage in a route:
        @app.get("/example")
        def example(db: Session = Depends(get_db)):
            ...

    The session is automatically closed when the request is done,
    even if an error occurs (finally block ensures cleanup).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
