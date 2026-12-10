import psycopg
from psycopg.rows import dict_row

from app.config import DATABASE_URL


def get_connection():
    """Open a connection that returns rows as dictionaries.

    Used as a FastAPI dependency: the connection is closed after each request.
    """
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=5)
    try:
        yield conn
    finally:
        conn.close()