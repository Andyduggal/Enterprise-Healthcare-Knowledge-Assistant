"""Prior Authorization service data models."""

from typing import Optional
from dataclasses import dataclass


@dataclass
class PriorAuthRequest:
    """Request to check prior authorization status."""
    prior_auth_id: str
    member_id: Optional[str] = None
    date_of_birth: Optional[str] = None


@dataclass
class PriorAuthResponse:
    """Response with prior authorization status."""
    prior_auth_id: str
    status: str  # Approved, Denied, Pending, NotRequired, NotFound
    member_id: Optional[str] = None
    service: Optional[str] = None
    service_date: Optional[str] = None
    expiration_date: Optional[str] = None
    denial_reason: Optional[str] = None
    csr_summary: str = ""
    source: Optional[str] = None
