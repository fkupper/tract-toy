"""Collects the problems found during an import (R1)."""

import csv
from dataclasses import dataclass, field
from pathlib import Path

from app.importer.csv_files import Row

KEPT, FIXED, DISCARDED = "kept", "fixed", "discarded"


@dataclass
class Problem:
    row: Row
    reason: str  # starts with the rule, like "R8: quantity is empty"
    action: str


@dataclass
class Report:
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
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "report.csv"
        # utf-8-sig so Excel shows accents correctly.
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["file", "line_number", "reason", "action"])
            for problem in self.problems:
                row = problem.row
                writer.writerow(
                    [row.file, row.line_number, problem.reason, problem.action]
                )
        return path
