# Tech foundation

This part was build by comparing my knowledge and terminology in the PHP/Laravel ecosystem and resoning about Python ecosystem equivalents.
My point is to prove that the knowledge cna be transferable. 
The rest of the file is generated based on the implementation plan I ran with AI.

# Equivalents

| Laravel / PHP | Here | What's different |
| --- | --- | --- |
| Composer, `composer.json`, `composer.lock` | uv, `pyproject.toml`, `uv.lock` | uv also installs the Python version. `.venv/` is `vendor/` |
| Routes + controllers | FastAPI | The route is a decorator on the function: `@app.get("/health")` |
| Service container, middleware | `Depends()` | Declared per route, as a parameter type (see `SessionDep`) |
| FormRequest + API Resource | Pydantic | One tool for input validation and output shape |
| Doctrine | SQLAlchemy 2 | `session.add(toy)`, `session.commit()` are `persist()`, `flush()` |
| Doctrine Migrations | Alembic | Compares the models with the database and writes the migration |
| PHPUnit / Pest | pytest | Plain functions and `assert` |

# Commands

Run from `backend/`.

| Command | Laravel / Doctrine |
| --- | --- |
| `uv sync` | `composer install` |
| `uv add <package>` | `composer require` |
| `uv run fastapi dev` | `artisan serve` |
| `uv run alembic revision --autogenerate -m "..."` | `doctrine:migrations:diff` |
| `uv run alembic upgrade head` | `artisan migrate` |
| `uv run alembic downgrade -1` | `artisan migrate:rollback --step=1` |
| `uv run python -m app.importer` | `artisan db:seed` |
| `uv run pytest` | `artisan test` |

`uv run` uses the project's `.venv`, so there is no need to activate it.

# Files

- `backend/app/main.py`: the API and its routes
- `backend/app/auth.py`: the user list and sign-in routes
- `backend/app/database.py`: connection, session, and the `Base` class models extend
- `backend/app/models.py`: the database tables
- `backend/app/importer/`: the CSV import
- `backend/migrations/`: Alembic setup; migrations go in `versions/`
- `backend/fairtoy.db`: the database, not in git. The `DATABASE_URL` environment variable points to another one

# Decision log

1. SQLAlchemy as the ORM. Rejected: SQLModel, which merges database models and API schemas into one class. That is shorter, but makes it easier to expose a database field by accident.
2. SQLite, for a local setup with nothing to install. Two of its defaults are handled in code:
   - Foreign keys are off, so the app turns them on for every connection. Migrations leave them off, because changing a table rebuilds it.
   - Most columns can't be altered, so Alembic rebuilds the table instead (`render_as_batch`).
3. Money is stored as integer cents. Rejected: `DECIMAL`, which SQLite stores as floating point. No price or cost in the CSVs has more than two decimals.
4. Python 3.13. Rejected: 3.15, the newest installed, to be safer on library support.
