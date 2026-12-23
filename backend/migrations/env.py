import os

from alembic import context
from sqlalchemy import create_engine

engine = create_engine(os.environ["DATABASE_URL"], hide_parameters=True)
with engine.begin() as connection:
    context.configure(connection=connection, version_table="nyc311_auth_version")
    context.run_migrations()
