from sqlalchemy import func, select

from app.database import Base, SessionLocal, engine
from app.importer.__main__ import DEFAULT_FOLDER
from app.importer.load import run_import


def test_importing_twice_gives_the_row_counts_in_the_spec():
    Base.metadata.create_all(engine)

    for _ in range(2):
        with SessionLocal.begin() as session:
            run_import(session, DEFAULT_FOLDER)

    with SessionLocal() as session:
        counts = {
            table.name: session.scalar(select(func.count()).select_from(table))
            for table in Base.metadata.sorted_tables
        }
    assert counts == {
        "finishers": 8,
        "suppliers": 50,
        "factories": 232,
        "parts": 400,
        "part_sources": 422,
        "toys": 305,
        "bill_of_materials": 10_648,
    }
