"""KPIs routes.

Provides endpoints that return analytics views as JSON lists of dictionaries.
Endpoints are lightweight wrappers around `app.services.analytics_service`.
"""
from __future__ import annotations

import logging
from typing import Dict, List

from fastapi import APIRouter, HTTPException, status

from app.services.analytics_service import (
    vw_jobs_by_city_state,
    vw_seniority_level_summary,
    vw_jobs_by_industry_sector,
    vw_jobs_by_company_size,
    vw_jobs_by_ownership_type,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/kpis", tags=["KPIs"])


def _handle_service_call(func, *args, **kwargs) -> List[Dict]:
    try:
        return func(*args, **kwargs)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error calling analytics service %s: %s", getattr(func, "__name__", str(func)), exc)
        # Do not leak internal details in production responses
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


@router.get("/jobs-by-location")
def jobs_by_location():
    """Return job counts and metrics by city/state."""
    return _handle_service_call(vw_jobs_by_city_state)


@router.get("/by-seniority")
def by_seniority():
    """Return summary metrics by seniority level."""
    return _handle_service_call(vw_seniority_level_summary)


@router.get("/by-industry-sector")
def by_industry_sector():
    """Return job metrics grouped by industry and sector."""
    return _handle_service_call(vw_jobs_by_industry_sector)


@router.get("/by-company-size")
def by_company_size():
    """Return job metrics grouped by company size."""
    return _handle_service_call(vw_jobs_by_company_size)


@router.get("/by-ownership-type")
def by_ownership_type():
    """Return job metrics grouped by company ownership type."""
    return _handle_service_call(vw_jobs_by_ownership_type)
