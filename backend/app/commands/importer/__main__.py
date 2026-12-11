"""Run from backend/: uv run python -m app.commands.importer [folder with the CSV files]"""

import sys
from pathlib import Path

from sqlalchemy import func, select

from app.database.connection import BACKEND_DIR, Base, SessionLocal
from app.commands.importer.csv_files import ImportStopped
from app.commands.importer.load import run_import
from app.commands.importer.report import DISCARDED, FIXED, KEPT

DEFAULT_FOLDER = BACKEND_DIR.parent / "assignment_data" / "toy_data"
OUTPUT_FOLDER = BACKEND_DIR.parent / "import_output"


def main() -> None:
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FOLDER

    try:
        # One transaction: commits at the end, or rolls everything back on an error.
        with SessionLocal.begin() as session:
            report = run_import(session, folder)
            report_path = report.write(OUTPUT_FOLDER)
    except ImportStopped as error:
        sys.exit(f"Import stopped, existing data is unchanged: {error}")

    with SessionLocal() as session:
        for table in Base.metadata.sorted_tables:
            count = session.scalar(select(func.count()).select_from(table))
            print(f"{table.name:20}{count:>7,}")

    actions = ", ".join(f"{report.count(a)} {a}" for a in (KEPT, FIXED, DISCARDED))
    print(f"\nProblems: {len(report.problems)} ({actions})\nReport: {report_path}")


if __name__ == "__main__":
    main()
