from logging.config import fileConfig

from alembic import context

from app import models  # noqa: F401  (registers the tables)
from app.core.database import Base, engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported")

with engine.connect() as connection:
    # Batch mode lets SQLite change existing columns.
    context.configure(
        connection=connection, target_metadata=Base.metadata, render_as_batch=True
    )
    with context.begin_transaction():
        context.run_migrations()
