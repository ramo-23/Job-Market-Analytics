"""Role-related routes.

Provides endpoints exposing role/job-title analytics.
"""
from __future__ import annotations

import logging
from typing import Dict, List

from fastapi import APIRouter, HTTPException, status

from app.services.analytics_service import vw_jobs_by_title, vw_recent_jobs

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/roles", tags=["Roles"])


def _handle_service_call(func, *args, **kwargs) -> List[Dict]:
    try:
        return func(*args, **kwargs)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error calling analytics service %s: %s", getattr(func, "__name__", str(func)), exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


@router.get("/by-title")
def by_title():
    """Return aggregated metrics by job title."""
    return _handle_service_call(vw_jobs_by_title)


@router.get("/recent")
def recent_jobs():
    """Return recently posted jobs from the analytics view."""
    return _handle_service_call(vw_recent_jobs)
