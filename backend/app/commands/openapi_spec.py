"""Saves the API spec, which the frontend's types are generated from.

Run from frontend/: npm run api
"""

import json
import sys
from pathlib import Path

from app.main import app


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python -m app.commands.openapi_spec <output file>")
    spec = json.dumps(app.openapi(), indent=2)
    Path(sys.argv[1]).write_text(spec + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
