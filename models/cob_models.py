"""Coordination of Benefits (COB) service data models."""

from typing import List, Optional
from dataclasses import dataclass


@dataclass
class Plan:
    """Insurance plan detail."""
    plan_id: str
    plan_name: str
    payer: str
    effective_date: str
    termination_date: Optional[str] = None
    plan_type: str = "Commercial"  # Commercial, Medicaid, Medicare


@dataclass
class COBRequest:
    """Request to determine payer order."""
    member_id: str
    date_of_birth: str
    date_of_service: Optional[str] = None


@dataclass
class COBResponse:
    """Response with payer sequencing."""
    member_id: str
    primary_plan: Optional[Plan] = None
    secondary_plan: Optional[Plan] = None
    tertiary_plan: Optional[Plan] = None
    message: str = ""
    source: Optional[str] = None
