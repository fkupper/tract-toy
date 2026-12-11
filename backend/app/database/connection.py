"""Database connection, session and base model (Doctrine: connection config + EntityManager)."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends
from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[2]
DATABASE_URL = os.environ.get(
    "DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'fairtoy.db').as_posix()}"
)

engine = create_engine(DATABASE_URL)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    """SQLite ignores foreign keys unless each connection turns them on."""
    # The PRAGMA does nothing inside a transaction, so leave it for a moment.
    previous = dbapi_connection.autocommit
    dbapi_connection.autocommit = True
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
    dbapi_connection.autocommit = previous


class Base(DeclarativeBase):
    """Every model extends this. Alembic compares Base.metadata with the database."""

    # SQLite leaves constraints unnamed, and a migration can't drop what has no name.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


SessionLocal = sessionmaker(engine)


def get_db() -> Iterator[Session]:
    """One database session per request, closed when the request ends."""
    with SessionLocal() as session:
        yield session


# Use as a route parameter type and FastAPI injects the database session.
DbSession = Annotated[Session, Depends(get_db)]
