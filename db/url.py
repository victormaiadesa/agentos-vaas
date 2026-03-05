"""
Database URL
------------

Build database connection URL from environment variables.
"""

from os import getenv
from urllib.parse import quote


def build_db_url() -> str:
    """Build MongoDB URL from environment variables."""
    direct_url = getenv("MONGO_DB_URL") or getenv("DB_URL")
    if direct_url:
        return direct_url

    user = quote(getenv("DB_USER", ""), safe="")
    password = quote(getenv("DB_PASS", ""), safe="")
    host = getenv("DB_HOST", "localhost")
    port = getenv("DB_PORT", "27017")
    database = getenv("DB_DATABASE", "ai")

    auth_part = ""
    if user:
        auth_part = f"{user}:{password}@" if password else f"{user}@"

    return f"mongodb://{auth_part}{host}:{port}/{database}"


db_url = build_db_url()
