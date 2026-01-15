"""Database connection utilities.

Provides a production-ready SQLAlchemy engine and session factory
configured for Microsoft SQL Server via pyodbc using Windows
Authentication (Trusted Connection). Configuration is read from
environment variables to avoid leaking secrets in code.

Environment variables (with sensible defaults):
- MSSQL_DRIVER (default: "ODBC Driver 18 for SQL Server")
- MSSQL_SERVER (default: "localhost")
- MSSQL_DATABASE (default: "JobMarketAnalytics")
- MSSQL_TRUSTED_CONNECTION (default: "yes")
- SQLALCHEMY_ECHO, SQLALCHEMY_POOL_SIZE, SQLALCHEMY_MAX_OVERFLOW,
  SQLALCHEMY_POOL_TIMEOUT for tuning in production.

Usage:
    from db.connection import get_db
    def endpoint(db: Session = Depends(get_db)):
        ...
"""
from __future__ import annotations

import logging
import os
import urllib.parse
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger(__name__)

# Attempt to load a .env file from the `backend/api` folder when available.
# This keeps development configuration in one place without forcing a
# dependency on python-dotenv for production deployments.
try:
    from dotenv import load_dotenv

    _env_path = Path(__file__).resolve().parents[2] / ".env"
    if _env_path.exists():
        load_dotenv(_env_path)
        logger.info("Loaded environment variables from %s", _env_path)
    else:
        # fallback to default search behaviour
        load_dotenv()
except Exception:
    # dotenv not installed or loading failed — continue using actual env variables
    logger.debug("python-dotenv not available or .env not found; skipping .env load")

# --- Configuration (env-driven) -------------------------------------------------
# Default to a commonly-installed driver on Windows; allow override via env
MSSQL_DRIVER = os.getenv("MSSQL_DRIVER", "ODBC Driver 17 for SQL Server")
MSSQL_SERVER = os.getenv("MSSQL_SERVER", "localhost")
MSSQL_DATABASE = os.getenv("MSSQL_DATABASE", "JobMarketAnalytics")
MSSQL_TRUSTED = os.getenv("MSSQL_TRUSTED_CONNECTION", "yes").lower() in ("1", "true", "yes")

SQLALCHEMY_ECHO = os.getenv("SQLALCHEMY_ECHO", "false").lower() in ("1", "true", "yes")
SQLALCHEMY_POOL_SIZE = int(os.getenv("SQLALCHEMY_POOL_SIZE", "10"))
SQLALCHEMY_MAX_OVERFLOW = int(os.getenv("SQLALCHEMY_MAX_OVERFLOW", "20"))
SQLALCHEMY_POOL_TIMEOUT = int(os.getenv("SQLALCHEMY_POOL_TIMEOUT", "30"))

# --- Build ODBC connection string -----------------------------------------------
if MSSQL_TRUSTED:
    # Windows Authentication (Trusted Connection)
    odbc_raw = (
        f"DRIVER={{{MSSQL_DRIVER}}};"
        f"SERVER={MSSQL_SERVER};"
        f"DATABASE={MSSQL_DATABASE};"
        "Trusted_Connection=Yes;"
    )
else:
    # Fall back to SQL auth only if explicitly provided
    MSSQL_USER = os.getenv("MSSQL_USER")
    MSSQL_PASSWORD = os.getenv("MSSQL_PASSWORD")
    if not MSSQL_USER or not MSSQL_PASSWORD:
        raise RuntimeError(
            "MSSQL_USER and MSSQL_PASSWORD must be set when not using Trusted Connection"
        )
    odbc_raw = (
        f"DRIVER={{{MSSQL_DRIVER}}};"
        f"SERVER={MSSQL_SERVER};"
        f"DATABASE={MSSQL_DATABASE};"
        f"UID={MSSQL_USER};PWD={MSSQL_PASSWORD};"
    )

# Percent-encode for use in the SQLAlchemy URL
odbc_query = urllib.parse.quote_plus(odbc_raw)
DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={odbc_query}"

logger.debug("Constructed database URL for server=%s db=%s driver=%s", MSSQL_SERVER, MSSQL_DATABASE, MSSQL_DRIVER)

# Log a friendly message at import time to help diagnose missing driver issues
try:
    logger.info("Database driver configured: %s", MSSQL_DRIVER)
except Exception:
    pass

# --- SQLAlchemy Engine & SessionFactory ----------------------------------------
# Use connection pool tuning suitable for production; tune via env vars.
engine = create_engine(
    DATABASE_URL,
    echo=SQLALCHEMY_ECHO,
    pool_pre_ping=True,
    pool_size=SQLALCHEMY_POOL_SIZE,
    max_overflow=SQLALCHEMY_MAX_OVERFLOW,
    pool_timeout=SQLALCHEMY_POOL_TIMEOUT,
    connect_args={"fast_executemany": True},
)

# Session factory - explicit settings for predictable behavior
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

__all__ = ["engine", "SessionLocal", "get_db", "DATABASE_URL"]


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy `Session` and ensure it is closed after use.

    Use as a FastAPI dependency in endpoints::

        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
