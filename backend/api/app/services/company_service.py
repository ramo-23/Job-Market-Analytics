"""Company-related analytics service.

Provides simple functions to query read-only SQL views and return
lists of dictionaries. Functions accept an optional SQLAlchemy `Session`.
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

SCHEMA = os.getenv("MSSQL_SCHEMA", "dbo")


def _fetch_view(view_name: str, db: Optional[Session] = None) -> List[Dict]:
    created_session = False
    if db is None:
        db = SessionLocal()
        created_session = True

    try:
        stmt = text(f"SELECT * FROM [{SCHEMA}].[{view_name}]")
        result = db.execute(stmt)
        rows = [dict(r) for r in result.mappings().all()]
        return rows
    except Exception as exc:
        logger.exception("Error querying view %s: %s", view_name, exc)
        raise RuntimeError(f"Failed to fetch view {view_name}") from exc
    finally:
        if created_session:
            try:
                db.close()
            except Exception:
                logger.exception("Failed to close DB session after fetching %s", view_name)


def vw_top_companies(db: Optional[Session] = None) -> List[Dict]:
    """Return rows from view `vw_top_companies` as list of dicts."""
    return _fetch_view("vw_top_companies", db)


def vw_company_details(db: Optional[Session] = None) -> List[Dict]:
    """Return rows from view `vw_company_details` as list of dicts."""
    return _fetch_view("vw_company_details", db)


__all__ = ["vw_top_companies", "vw_company_details"]
