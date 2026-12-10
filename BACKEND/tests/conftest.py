import os
from pathlib import Path

import psycopg
import pytest

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://postgres:test@localhost:5433/wiremit_test",
)

# Safety guard: this file drops every table, so refuse to run on a non-test database
_dbname = psycopg.conninfo.conninfo_to_dict(TEST_DATABASE_URL)["dbname"]
assert "test" in _dbname, f"Refusing to run tests on database '{_dbname}'"

# The app reads DATABASE_URL when it is imported, so set it BEFORE importing the app
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

DATABASE_DIR = Path(__file__).resolve().parents[2] / "DATABASE"


@pytest.fixture
def client():
    """A test client on a database rebuilt from schema.sql and seed.sql."""
    schema = (DATABASE_DIR / "schema.sql").read_text(encoding="utf-8")
    seed = (DATABASE_DIR / "seed.sql").read_text(encoding="utf-8")
    with psycopg.connect(TEST_DATABASE_URL, autocommit=True) as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        conn.execute(schema)
        conn.execute(seed)
    return TestClient(app)