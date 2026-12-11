import os
import tempfile
from pathlib import Path

# Must run before anything imports the app: the engine is created at import time.
_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(_tmp.name) / 'test.db').as_posix()}"
