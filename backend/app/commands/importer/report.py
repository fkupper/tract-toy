"""Collects the problems found during an import (R1) and saves them as CSV files."""

import csv
from dataclasses import dataclass, field
from pathlib import Path

from app.commands.importer.csv_files import Row

KEPT, FIXED, DISCARDED = "kept", "fixed", "discarded"


@dataclass
class Problem:
    row: Row
    reason: str  # starts with the rule, like "R8: quantity is empty"
    action: str


@dataclass
class Report:
    columns: dict[str, list[str]]  # of each source file
    problems: list[Problem] = field(default_factory=list)

    def kept(self, row: Row, reason: str) -> None:
        self.problems.append(Problem(row, reason, KEPT))

    def fixed(self, row: Row, reason: str) -> None:
        self.problems.append(Problem(row, reason, FIXED))

    def discarded(self, row: Row, reason: str) -> None:
        self.problems.append(Problem(row, reason, DISCARDED))

    def count(self, action: str) -> int:
        return sum(problem.action == action for problem in self.problems)

    def write(self, folder: Path) -> Path:
        self.write_discarded(folder / "discarded")

        path = folder / "report.csv"
        lines = [["file", "line_number", "reason", "action"]]
        for problem in self.problems:
            row = problem.row
            lines.append([row.file, row.line_number, problem.reason, problem.action])
        write_csv(path, lines)
        return path

    def write_discarded(self, folder: Path) -> None:
        """One file per source file that had rows discarded (R13)."""
        folder.mkdir(parents=True, exist_ok=True)
        for old_file in folder.glob("*_discarded.csv"):
            old_file.unlink()

        for name, columns in self.columns.items():
            lines = [["line_number", "reason", *columns]]
            for problem in self.problems:
                row = problem.row
                if row.file == name and problem.action == DISCARDED:
                    lines.append([row.line_number, problem.reason, *row.original])
            if len(lines) > 1:
                write_csv(folder / f"{Path(name).stem}_discarded.csv", lines)


def write_csv(path: Path, lines: list[list]) -> None:
    # utf-8-sig so Excel shows accents correctly.
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        csv.writer(file).writerows(lines)
