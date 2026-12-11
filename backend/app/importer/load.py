"""Loads the CSV files into the database. The rules (R1, R2...) are in specs/01-import.md."""

from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.importer.csv_files import CsvFile, read_files
from app.models import (
    BillOfMaterials,
    Factory,
    Finisher,
    Part,
    PartSource,
    Supplier,
    Toy,
)


def run_import(session: Session, folder: Path) -> None:
    """Replaces all imported data. The caller commits, or rolls back on an error."""
    files = read_files(folder)  # may stop the import, so it runs before any change

    delete_existing(session)

    # Flushing after each file saves it before the next one points to it.
    session.add_all(load_finishers(files["finishers.csv"]))
    session.add_all(load_suppliers(files["suppliers.csv"]))
    session.flush()
    session.add_all(load_factories(files["factories.csv"]))
    session.flush()


def delete_existing(session: Session) -> None:
    # A table must be emptied before the ones it points to.
    for model in (BillOfMaterials, PartSource, Toy, Part, Factory, Supplier, Finisher):
        session.execute(delete(model))


def load_finishers(file: CsvFile) -> list[Finisher]:
    return [
        Finisher(
            id=row.values["finisher_id"],
            name=text(row.values["finisher_name"]),
            hq_country=text(row.values["hq_country"]),
        )
        for row in file.rows
    ]


def load_suppliers(file: CsvFile) -> list[Supplier]:
    return [
        Supplier(
            id=row.values["supplier_id"],
            name=text(row.values["supplier_name"]),
            hq_country=text(row.values["hq_country"]),
        )
        for row in file.rows
    ]


def load_factories(file: CsvFile) -> list[Factory]:
    return [
        Factory(
            id=row.values["factory_id"],
            supplier_id=row.values["supplier_id"],
            name=text(row.values["factory_name"]),
            address_line=text(row.values["address_line"]),
            city=text(row.values["city"]),
            country=text(row.values["country"]),
        )
        for row in file.rows
    ]


def text(value: str) -> str | None:
    """An empty value is stored as null, never guessed (R9)."""
    return value or None
