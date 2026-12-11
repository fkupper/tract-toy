# Tech foundation

This part was build by comparing my knowledge and terminology in the PHP/Laravel ecosystem and resoning about Python ecosystem equivalents.
My point is to prove that the knowledge cna be transferable. 
The rest of the file is generated based on the implementation plan I ran with AI.

# Equivalents

| Laravel / PHP | Here | What's different |
| --- | --- | --- |
| Composer, `composer.json`, `composer.lock` | uv, `pyproject.toml`, `uv.lock` | uv also installs the Python version. `.venv/` is `vendor/` |
| Routes + controllers | FastAPI | The route is a decorator on the function: `@app.get("/health")` |
| Service container, middleware | `Depends()` | Declared per route, as a parameter type (see `DbSession`) |
| FormRequest + API Resource | Pydantic | One tool for input validation and output shape |
| Doctrine | SQLAlchemy 2 | `session.add(toy)`, `session.commit()` are `persist()`, `flush()` |
| Doctrine Migrations | Alembic | Compares the models with the database and writes the migration |
| PHPUnit / Pest | pytest | Plain functions and `assert` |

# Backend folders

The code in `backend/app/` is grouped by role, like in Laravel.

| Folder or file | Laravel / Doctrine | Contains |
| --- | --- | --- |
| `main.py` | `bootstrap/app.php` | Starts the API, registers the routes and decides which need a token |
| `routes/` | Routes + controllers | One file per topic. Reads the request, calls a service, and returns a schema or an error such as 404 |
| `schemas.py` | FormRequests + API Resources | The JSON the API receives and returns |
| `services/finisher_service.py` | Service class | Queries for the signed-in Finisher's data |
| `services/token_service.py` | Auth middleware | Creates and checks tokens |
| `database/` | `config/database.php` + entities | Connection and tables |
| `commands/` | Artisan commands | CSV import and API spec export |

```
request -> routes -> services -> database
response <- routes (as schemas)
```

Routes for a Finisher's data use `FinisherService`, never the database directly. The service already knows which Finisher is signed in, so its queries can filter by it (see [02-auth-isolation.md](02-auth-isolation.md)). Only the sign-in routes and `/health` use the database directly, because nobody is signed in there.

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
| `uv run python -m app.commands.importer` | `artisan db:seed` |
| `uv run pytest` | `artisan test` |

`uv run` uses the project's `.venv`, so there is no need to activate it.

# API spec

FastAPI generates an OpenAPI spec from the routes, and the React app gets its types from it:

```
FastAPI routes -> frontend/openapi.json -> frontend/src/api/schema.d.ts -> React
```

`npm run api` (from `frontend/`) regenerates both files. The backend doesn't need to be running. Both files are in git, so an API change shows up in the diff, and neither is edited by hand.

- Every route needs a Pydantic response model. Without one, the frontend gets no useful type.
- Types are checked by `npm run build`, not while the app runs. If nobody runs `npm run api` after an API change, the types are out of date.

# Decision log

1. SQLAlchemy as the ORM. Rejected: SQLModel, which merges database models and API schemas into one class. That is shorter, but makes it easier to expose a database field by accident.
2. SQLite, for a local setup with nothing to install. Two of its defaults are handled in code:
   - Foreign keys are off, so the app turns them on for every connection. Migrations leave them off, because changing a table rebuilds it.
   - Most columns can't be altered, so Alembic rebuilds the table instead (`render_as_batch`).
3. Money is stored as integer cents. Rejected: `DECIMAL`, which SQLite stores as floating point. No price or cost in the CSVs has more than two decimals.
4. Python 3.13. Rejected: 3.15, the newest installed, to be safer on library support.
5. React with Vite and TypeScript. 
6. `openapi-typescript` and `openapi-fetch` for the API client. 
7. Plain React for loading data. Rejected for now: TanStack Query, until the app needs caching or refetching.
8. Pico CSS, which styles plain HTML. It is simple enough
9. Vite forwards `/api` to FastAPI. Rejected: CORS in FastAPI. This only works in development, and deployment is out of scope for now, I may deploy it later.
