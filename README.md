# Running the backend

Needs [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the right Python version.

```
cd backend
uv sync                                # install dependencies
uv run alembic upgrade head            # create or update the database
uv run python -m app.commands.importer  # load the CSV files, replacing existing data
uv run fastapi dev                     # start the API
```

The API runs at http://127.0.0.1:8000, with its docs at http://127.0.0.1:8000/docs. The import lists any problems in `import_output/report.csv`, and saves discarded rows in `import_output/discarded/`. Run the tests with `uv run pytest`, also from `backend/`.

# Running the frontend

Needs [Node.js](https://nodejs.org) 22.12 or newer. Start the backend first, then in another terminal:

```
cd frontend
npm install
npm run dev
```

The app runs at http://localhost:5173.

If another program uses port 8000, start the backend on another port with `uv run fastapi dev --port 8001`, and tell the frontend before starting it: `$env:BACKEND_URL = "http://127.0.0.1:8001"` in PowerShell, or `export BACKEND_URL=http://127.0.0.1:8001` in bash.

The frontend's API types are generated from the backend's OpenAPI spec. After changing the API, run `npm run api` from `frontend/` to update them, then `npm run build` to find any code that no longer matches.

# Folder structure

```
assignment_data/    the assignment and its CSV files
specs/              requirements and decisions
docs/               journal and data model
backend/
  app/
    main.py         starts the API and registers the routes
    schemas.py      the JSON the API receives and returns
    routes/         endpoints
    services/       queries for the signed-in finisher, and sign-in tokens
    database/       connection and tables
    commands/       scripts: CSV import and API spec export
  migrations/       database changes
  tests/
frontend/
  src/              React app
    screens/        one file per screen
    components/     pieces used inside a screen
    lib/            helpers: loading data, formatting, saved session
    api/            API client, with types generated from the backend
```

# What I'd do next

1. **Automated frontend tests.** The rules are tested in the API, but a mistake in the UI could still hide an affected toy.
2. **Resolving a flag.** A flag can't be removed yet, so a finisher can't correct a mistake or close a case after a recall. The table already has the columns for it.
3. **Confirmed vs possible exposure.** A part can have two sources, and any flagged one marks the toy as affected. I would tell apart the toys that certainly use a flagged supplier from those that might.
4. **Supplier page.** Show a supplier's factories and the toys that use it, so the finisher sees the risk before flagging.
5. **Pages, search and filters.** The lists are short with this data, but larger customers would need them.

The smaller items left out are listed in each file in [specs/](specs/).

# More

- [Data model](docs/data-model.md)
- [Journal](docs/journal.md): how I worked through the assignment
- [Specs](specs/00-overview.md): requirements and decisions

# Time spent

I clearly spent more than 3 hours, probably around 4, a bit more. 
The main reason is because I am not super fluent with python ecosystem and with creating UI from scratch. It took me a while to figure things out, and I did not wanted to blindly accept claude's suggestions. 