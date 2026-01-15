"""Company routes.

Provides endpoints exposing company-related analytics views.
"""
from __future__ import annotations

import logging
from typing import Dict, List

from fastapi import APIRouter, HTTPException, status

from app.services.company_service import vw_top_companies, vw_company_details

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/companies", tags=["Companies"])


def _handle_service_call(func, *args, **kwargs) -> List[Dict]:
    try:
        return func(*args, **kwargs)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error calling company service %s: %s", getattr(func, "__name__", str(func)), exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


@router.get("/top")
def top_companies():
    """Return top companies from the analytics view."""
    return _handle_service_call(vw_top_companies)


@router.get("/details")
def company_details():
    """Return detailed company information from the analytics view."""
    return _handle_service_call(vw_company_details)
