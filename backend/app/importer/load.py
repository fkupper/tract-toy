"""Loads the CSV files into the database. The rules (R1, R2...) are in specs/01-import.md."""

import re
from collections import defaultdict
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
    session.add_all(load_parts(files["parts.csv"]))
    session.flush()
    session.add_all(load_part_sources(files["parts.csv"]))
    toys = load_toys(files["toys.csv"])
    session.add_all(toys)
    session.flush()  # gives each toy its ID
    session.add_all(load_bill_of_materials(files["bill_of_materials.csv"], toys))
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


def load_parts(file: CsvFile) -> list[Part]:
    """A part has one row per source, so its ID can repeat. The first name is kept."""
    parts: dict[str, Part] = {}
    for row in file.rows:
        part_id = row.values["part_id"]
        if part_id not in parts:
            parts[part_id] = Part(id=part_id, name=text(row.values["part_name"]))
    return list(parts.values())


def load_part_sources(file: CsvFile) -> list[PartSource]:
    return [
        PartSource(
            part_id=row.values["part_id"],
            factory_id=row.values["factory_id"],
            unit_cost_cents=cents(row.values["unit_cost_usd"]),
        )
        for row in file.rows
    ]


def load_toys(file: CsvFile) -> list[Toy]:
    """One toy per row, so a code listed under two finishers becomes two toys (R5)."""
    return [
        Toy(
            finisher_id=row.values["finisher_id"],
            toy_code=row.values["toy_id"],
            name=text(row.values["toy_name"]),
            retail_price_cents=cents(row.values["retail_price_usd"]),
            units_per_year=whole_number(row.values["units_per_year"]),
        )
        for row in file.rows
    ]


def load_bill_of_materials(file: CsvFile, toys: list[Toy]) -> list[BillOfMaterials]:
    """The file doesn't say which finisher's toy it means, so each gets a copy (R5)."""
    toys_by_code: dict[str, list[Toy]] = defaultdict(list)
    for toy in toys:
        toys_by_code[toy.toy_code].append(toy)

    return [
        BillOfMaterials(
            toy_id=toy.id,
            part_id=row.values["part_id"],
            quantity=whole_number(row.values["quantity"]),
        )
        for row in file.rows
        for toy in toys_by_code[row.values["toy_id"]]
    ]


def text(value: str) -> str | None:
    """An empty value is stored as null, never guessed (R9)."""
    return value or None


def cents(value: str) -> int | None:
    """Converts "4.4" to 440 without using floats (R12). None if it is not valid."""
    match = re.fullmatch(r"([0-9]{1,9})(?:\.([0-9]{1,2}))?", value)
    if match is None:
        return None
    whole, decimals = match.groups(default="")
    amount = int(whole) * 100 + int(decimals.ljust(2, "0"))
    return amount or None  # must be above zero


def whole_number(value: str) -> int | None:
    """None if it is not a whole number above zero."""
    if re.fullmatch(r"[0-9]{1,12}", value) is None:
        return None
    return int(value) or None
