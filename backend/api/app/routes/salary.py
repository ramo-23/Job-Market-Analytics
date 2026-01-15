"""Salary routes.

Lightweight API layer exposing salary-related analytics views as JSON.
"""
from __future__ import annotations

import logging
from typing import Dict, List

from fastapi import APIRouter, HTTPException, status

from app.services.analytics_service import (
    vw_salary_summary,
    vw_salary_by_state,
    vw_salary_by_city,
    vw_salary_by_seniority_and_title,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/salary", tags=["Salary"])


def _handle_service_call(func, *args, **kwargs) -> List[Dict]:
    try:
        return func(*args, **kwargs)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error calling analytics service %s: %s", getattr(func, "__name__", str(func)), exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


@router.get("/summary")
def salary_summary():
    """Return overall salary summary statistics."""
    return _handle_service_call(vw_salary_summary)


@router.get("/by-state")
def salary_by_state():
    """Return salary metrics aggregated by state."""
    return _handle_service_call(vw_salary_by_state)


@router.get("/by-city")
def salary_by_city():
    """Return salary metrics aggregated by city."""
    return _handle_service_call(vw_salary_by_city)


@router.get("/by-seniority-and-title")
def salary_by_seniority_and_title():
    """Return salary metrics by seniority level and job title."""
    return _handle_service_call(vw_salary_by_seniority_and_title)
