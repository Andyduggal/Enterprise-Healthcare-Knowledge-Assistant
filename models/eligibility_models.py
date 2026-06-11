"""Eligibility service data models."""

from typing import Optional
from dataclasses import dataclass
from datetime import date


@dataclass
class EligibilityRequest:
    """Request to check member eligibility."""
    member_id: str
    date_of_birth: str
    date_of_service: Optional[str] = None


@dataclass
class EligibilityResponse:
    """Response with eligibility status."""
    member_id: str
    status: str  # Active, Invalid, NotFound, DOBMismatch, FutureCoverage, TerminatedCoverage
    plan_name: Optional[str] = None
    effective_date: Optional[str] = None
    termination_date: Optional[str] = None
    source: Optional[str] = None
