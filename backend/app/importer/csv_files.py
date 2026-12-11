"""Reads the CSV files. Knows nothing about the database."""

import csv
from dataclasses import dataclass
from pathlib import Path

# Every file the import needs, with the columns it must have.
EXPECTED_COLUMNS = {
    "finishers.csv": ["finisher_id", "finisher_name", "hq_country"],
    "suppliers.csv": ["supplier_id", "supplier_name", "hq_country"],
    "factories.csv": [
        "factory_id", "supplier_id", "factory_name", "address_line", "city", "country",
    ],
    "parts.csv": ["part_id", "part_name", "supplier_id", "factory_id", "unit_cost_usd"],
    "toys.csv": ["toy_id", "toy_name", "finisher_id", "retail_price_usd", "units_per_year"],
    "bill_of_materials.csv": ["toy_id", "part_id", "quantity"],
}  # fmt: skip


class ImportStopped(Exception):
    """A file or column is missing, so nothing can be imported (R1)."""


@dataclass
class Row:
    file: str
    line_number: int
    original: list[str]  # exactly as in the file
    values: dict[str, str]  # by column name, without surrounding spaces


@dataclass
class CsvFile:
    name: str
    columns: list[str]
    rows: list[Row]


def read_files(folder: Path) -> dict[str, CsvFile]:
    return {name: read_file(folder / name) for name in EXPECTED_COLUMNS}


def read_file(path: Path) -> CsvFile:
    if not path.is_file():
        raise ImportStopped(f"{path.name} is missing from {path.parent}")

    # utf-8-sig also accepts the invisible marker Excel puts at the start of a CSV.
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = [column.strip() for column in next(reader, [])]

        missing = [c for c in EXPECTED_COLUMNS[path.name] if c not in columns]
        if missing:
            raise ImportStopped(f"{path.name} has no column {', '.join(missing)}")

        rows = []
        # A quoted value can span lines, so a row starts after the previous one ended.
        line_number = reader.line_num + 1
        for original in reader:
            stripped = [value.strip() for value in original]
            if any(stripped):  # skip blank lines
                values = dict(zip(columns, stripped))
                rows.append(Row(path.name, line_number, original, values))
            line_number = reader.line_num + 1

    return CsvFile(path.name, columns, rows)
