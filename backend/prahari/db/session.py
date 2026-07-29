"""Engine, session factory, and schema bootstrap for the `prahari` database.

No Alembic in this build (see task 001 NOT-in-scope) — `init_db()` creates the schema
directly from the declarative models.
"""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from prahari import config
from prahari.db.models import Base

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def init_db() -> None:
    """Create the `artifacts/` directory (if missing) and all tables."""
    if config.DATABASE_URL.startswith("sqlite:///"):
        db_path = Path(config.DATABASE_URL.removeprefix("sqlite:///"))
        db_path.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
