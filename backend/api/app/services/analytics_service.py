"""Analytics service: query SQL Server views and return lists of dicts.

Each function runs a simple `SELECT * FROM dbo.<view>` using SQLAlchemy
text queries and returns a `List[Dict]`. Functions accept an optional
SQLAlchemy `Session` (imported from `db.connection`) and will open/close
their own session when one is not provided.

Error handling: exceptions are logged and re-raised as `RuntimeError`
with context to make failures explicit to callers.
"""
from __future__ import annotations

import logging
import os
from typing import Dict, List, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

# Use package-level import so module runs with `-m app.services...`
from app.db.connection import SessionLocal

logger = logging.getLogger(__name__)

# Default schema for views (can be overridden via env var if needed)
SCHEMA = os.getenv("MSSQL_SCHEMA", "dbo")


def _fetch_view(view_name: str, db: Optional[Session] = None) -> List[Dict]:
    """Generic helper to fetch all rows from a view and return list of dicts.

    If `db` is not provided, a session is created from `SessionLocal` and
    closed when done.
    """
    created_session = False
    if db is None:
        db = SessionLocal()
        created_session = True

    try:
        q = text(f"SELECT * FROM [{SCHEMA}].[{view_name}]")
        result = db.execute(q)
        # .mappings() returns RowMapping objects convertible to dicts
        rows = [dict(r) for r in result.mappings().all()]
        return rows
    except Exception as exc:
        logger.exception("Failed to fetch view %s: %s", view_name, exc)
        raise RuntimeError(f"Database error fetching view {view_name}") from exc
    finally:
        if created_session:
            try:
                db.close()
            except Exception:
                logger.exception("Failed to close DB session after fetching %s", view_name)


# Public functions for each view -------------------------------------------------
def vw_jobs_by_city_state(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_jobs_by_city_state", db)


def vw_salary_summary(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_salary_summary", db)


def vw_salary_by_state(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_salary_by_state", db)


def vw_salary_by_city(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_salary_by_city", db)


def vw_salary_by_seniority_and_title(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_salary_by_seniority_and_title", db)


def vw_jobs_by_industry_sector(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_jobs_by_industry_sector", db)


def vw_seniority_level_summary(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_seniority_level_summary", db)


def vw_jobs_by_company_size(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_jobs_by_company_size", db)


def vw_jobs_by_ownership_type(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_jobs_by_ownership_type", db)


def vw_jobs_by_title(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_jobs_by_title", db)


def vw_recent_jobs(db: Optional[Session] = None) -> List[Dict]:
    return _fetch_view("vw_recent_jobs", db)


__all__ = [
    "vw_jobs_by_city_state",
    "vw_salary_summary",
    "vw_salary_by_state",
    "vw_salary_by_city",
    "vw_salary_by_seniority_and_title",
    "vw_jobs_by_industry_sector",
    "vw_seniority_level_summary",
    "vw_jobs_by_company_size",
    "vw_jobs_by_ownership_type",
    "vw_jobs_by_title",
    "vw_recent_jobs",
]
