"""Loads the CSV files into the database. The rules (R1, R2...) are in specs/01-import.md."""

import re
from collections import defaultdict
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.commands.importer.csv_files import CsvFile, Row, read_files
from app.commands.importer.report import Report
from app.database.models import (
    BillOfMaterials,
    Factory,
    Finisher,
    Flag,
    Part,
    PartSource,
    Supplier,
    Toy,
    User,
)

# A row is discarded when one of these is empty (R8).
# The supplier_id in parts.csv is not here: R4 takes the supplier from the factory.
ID_COLUMNS = {
    "finishers.csv": ["finisher_id"],
    "suppliers.csv": ["supplier_id"],
    "factories.csv": ["factory_id", "supplier_id"],
    "parts.csv": ["part_id", "factory_id"],
    "toys.csv": ["toy_id", "finisher_id"],
    "bill_of_materials.csv": ["toy_id", "part_id"],
}

# Columns that point to a row in another file, where the column has the same name (R6).
REFERENCES = {
    "factories.csv": {"supplier_id": "suppliers.csv"},
    "parts.csv": {"factory_id": "factories.csv"},
    "toys.csv": {"finisher_id": "finishers.csv"},
    "bill_of_materials.csv": {"toy_id": "toys.csv", "part_id": "parts.csv"},
}

# Two rows of a file can't have the same values in these columns (R7).
UNIQUE_COLUMNS = {
    "finishers.csv": ["finisher_id"],
    "suppliers.csv": ["supplier_id"],
    "factories.csv": ["factory_id"],
    "parts.csv": ["part_id", "factory_id"],
    "toys.csv": ["toy_id", "finisher_id"],
    "bill_of_materials.csv": ["toy_id", "part_id"],
}


def run_import(session: Session, folder: Path) -> Report:
    """Replaces all imported data. The caller commits, or rolls back on an error."""
    files = read_files(folder)  # may stop the import, so it runs before any change
    report = Report(columns={name: file.columns for name, file in files.items()})

    # The files are in order: each one comes after the files it points to.
    rows: dict[str, list[Row]] = {}
    for name, file in files.items():
        usable = usable_rows(file, report)
        linked = linked_rows(name, usable, files, rows, report)
        rows[name] = unique_rows(name, linked, report)

    delete_existing(session)

    # Flushing after each file saves it before the next one points to it.
    finishers = load_finishers(rows["finishers.csv"], report)
    session.add_all(finishers)
    session.add_all(load_suppliers(rows["suppliers.csv"], report))
    session.flush()
    session.add_all(seed_users(finishers))
    factories = load_factories(rows["factories.csv"], report)
    session.add_all(factories)
    session.add_all(load_parts(rows["parts.csv"], report))
    session.flush()
    session.add_all(load_part_sources(rows["parts.csv"], factories, report))
    toys = load_toys(rows["toys.csv"], report)
    session.add_all(toys)
    session.flush()  # gives each toy its ID
    session.add_all(load_bill_of_materials(rows["bill_of_materials.csv"], toys, report))
    session.flush()

    return report


def delete_existing(session: Session) -> None:
    # A table must be emptied before the ones it points to.
    for model in (
        Flag, BillOfMaterials, PartSource, Toy, Part, Factory, Supplier, User, Finisher,
    ):
        session.execute(delete(model))


def usable_rows(file: CsvFile, report: Report) -> list[Row]:
    """Discards rows with missing or extra columns, or with an empty ID (R8)."""
    usable = []
    for row in file.rows:
        found, expected = len(row.original), len(file.columns)
        if found != expected:
            report.discarded(row, f"R8: row has {found} columns, expected {expected}")
            continue

        empty = [column for column in ID_COLUMNS[file.name] if not row.values[column]]
        if empty:
            report.discarded(row, f"R8: {', '.join(empty)} is empty")
            continue

        usable.append(row)
    return usable


def linked_rows(
    name: str,
    rows: list[Row],
    files: dict[str, CsvFile],
    accepted: dict[str, list[Row]],
    report: Report,
) -> list[Row]:
    """Discards rows pointing to an ID that was not imported (R6)."""
    references = REFERENCES.get(name, {})
    imported = {
        column: {row.values[column] for row in accepted[target]}
        for column, target in references.items()
    }
    listed = {
        column: {row.values.get(column) for row in files[target].rows}
        for column, target in references.items()
    }

    linked = []
    for row in rows:
        broken = []
        for column, target in references.items():
            value = row.values[column]
            if value not in imported[column]:
                problem = (
                    f"was discarded from {target}"
                    if value in listed[column]
                    else f"does not exist in {target}"
                )
                broken.append(f"{column} {value} {problem}")
        if broken:
            report.discarded(row, f"R6: {', '.join(broken)}")
        else:
            linked.append(row)
    return linked


def unique_rows(name: str, rows: list[Row], report: Report) -> list[Row]:
    """Keeps the first of several conflicting rows and discards the others (R7)."""
    columns = UNIQUE_COLUMNS[name]
    first_rows: dict[tuple[str, ...], Row] = {}
    for row in rows:
        key = tuple(row.values[column] for column in columns)
        first = first_rows.setdefault(key, row)
        if first is not row:
            same = " and ".join(f"{column} {row.values[column]}" for column in columns)
            report.discarded(row, f"R7: {same} already on line {first.line_number}")
    return list(first_rows.values())


# Loading each table


def load_finishers(rows: list[Row], report: Report) -> list[Finisher]:
    return [
        Finisher(
            id=row.values["finisher_id"],
            name=text(row, "finisher_name", report),
            hq_country=text(row, "hq_country", report),
        )
        for row in rows
    ]


def seed_users(finishers: list[Finisher]) -> list[User]:
    """One user per finisher, not read from a file (R14)."""
    return [
        User(finisher_id=finisher.id, name=f"{finisher.name or finisher.id} user")
        for finisher in finishers
    ]


def load_suppliers(rows: list[Row], report: Report) -> list[Supplier]:
    return [
        Supplier(
            id=row.values["supplier_id"],
            name=text(row, "supplier_name", report),
            hq_country=text(row, "hq_country", report),
        )
        for row in rows
    ]


def load_factories(rows: list[Row], report: Report) -> list[Factory]:
    return [
        Factory(
            id=row.values["factory_id"],
            supplier_id=row.values["supplier_id"],
            name=text(row, "factory_name", report),
            # A missing address is expected, so it isn't reported or guessed (R9).
            address_line=row.values["address_line"] or None,
            city=row.values["city"] or None,
            country=text(row, "country", report),
        )
        for row in rows
    ]


def load_parts(rows: list[Row], report: Report) -> list[Part]:
    """A part has one row per source, so its ID can repeat. The first name is kept."""
    parts: dict[str, Part] = {}
    for row in rows:
        part_id = row.values["part_id"]
        name = text(row, "part_name", report)
        part = parts.setdefault(part_id, Part(id=part_id, name=name))
        part.name = part.name or name
        if name and name != part.name:
            reason = f"R7: {part_id} is already named '{part.name}'"
            report.kept(row, f"{reason}, so part_name '{name}' is ignored")
    return list(parts.values())


def load_part_sources(
    rows: list[Row], factories: list[Factory], report: Report
) -> list[PartSource]:
    """The supplier isn't stored: it is the one that owns the factory (R4)."""
    owners = {factory.id: factory.supplier_id for factory in factories}
    for row in rows:
        supplier_id, factory_id = row.values["supplier_id"], row.values["factory_id"]
        owner = owners[factory_id]
        if supplier_id != owner:
            reason = f"R4: supplier_id '{supplier_id}' does not own {factory_id}"
            report.fixed(row, f"{reason}, used {owner}")

    return [
        PartSource(
            part_id=row.values["part_id"],
            factory_id=row.values["factory_id"],
            unit_cost_cents=cents(row, "unit_cost_usd", report),
        )
        for row in rows
    ]


def load_toys(rows: list[Row], report: Report) -> list[Toy]:
    """One toy per row, so a code listed under two finishers becomes two toys (R5)."""
    return [
        Toy(
            finisher_id=row.values["finisher_id"],
            toy_code=row.values["toy_id"],
            name=text(row, "toy_name", report),
            retail_price_cents=cents(row, "retail_price_usd", report),
            units_per_year=whole_number(row, "units_per_year", report),
        )
        for row in rows
    ]


def load_bill_of_materials(
    rows: list[Row], toys: list[Toy], report: Report
) -> list[BillOfMaterials]:
    """The file doesn't say which finisher's toy it means, so each gets a copy (R5)."""
    toys_by_code: dict[str, list[Toy]] = defaultdict(list)
    for toy in toys:
        toys_by_code[toy.toy_code].append(toy)

    bill_of_materials = []
    for row in rows:
        # Read once per row, so a bad value isn't reported for every copy.
        quantity = whole_number(row, "quantity", report)
        for toy in toys_by_code[row.values["toy_id"]]:
            bill_of_materials.append(
                BillOfMaterials(
                    toy_id=toy.id, part_id=row.values["part_id"], quantity=quantity
                )
            )
    return bill_of_materials


# Reading values. A bad one is reported and stored as empty, and its row is kept (R8).


def text(row: Row, column: str, report: Report) -> str | None:
    value = row.values[column]
    if not value:
        report.kept(row, f"R8: {column} is empty")
        return None
    return value


def cents(row: Row, column: str, report: Report) -> int | None:
    """Converts "4.4" to 440 without using floats (R12)."""
    value = row.values[column]
    match = re.fullmatch(r"([0-9]{1,9})(?:\.([0-9]{1,2}))?", value)
    amount = int(match[1]) * 100 + int((match[2] or "").ljust(2, "0")) if match else 0
    if amount == 0:
        expected = "a number above zero with up to two decimals"
        report.kept(row, f"R8: {column} '{value}' is not {expected}")
        return None
    return amount


def whole_number(row: Row, column: str, report: Report) -> int | None:
    value = row.values[column]
    number = int(value) if re.fullmatch(r"[0-9]{1,12}", value) else 0
    if number == 0:
        report.kept(row, f"R8: {column} '{value}' is not a whole number above zero")
        return None
    return number
