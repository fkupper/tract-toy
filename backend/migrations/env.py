from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import app.database.models  # noqa: F401  Alembic only sees imported models
from app.database.connection import DATABASE_URL, Base

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

# render_as_batch: SQLite can't alter most columns, so Alembic rebuilds the table instead.
options = {"target_metadata": Base.metadata, "render_as_batch": True}

if context.is_offline_mode():  # `alembic upgrade head --sql`: print the SQL only
    context.configure(url=DATABASE_URL, literal_binds=True, **options)
    with context.begin_transaction():
        context.run_migrations()
else:
    # Not the app's engine on purpose: that one enforces foreign keys, and rebuilding
    # a table drops the old one, which would fail or delete the rows pointing to it.
    engine = create_engine(DATABASE_URL, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, **options)
        with context.begin_transaction():
            context.run_migrations()
