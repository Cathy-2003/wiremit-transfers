import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:test@localhost:5433/wiremit",
)