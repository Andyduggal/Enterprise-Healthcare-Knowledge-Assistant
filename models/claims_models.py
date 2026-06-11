"""Claims service data models."""

from typing import Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ClaimsRequest:
    """Request to check claim status."""
    claim_id: str
    member_id: Optional[str] = None
    date_of_birth: Optional[str] = None


@dataclass
class ClaimsResponse:
    """Response with claim status and details."""
    claim_id: str
    status: str  # Paid, Denied, Pending, InReview, NotFound
    member_id: Optional[str] = None
    service_date: Optional[str] = None
    service_description: Optional[str] = None
    submitted_amount: Optional[float] = None
    approved_amount: Optional[float] = None
    paid_amount: Optional[float] = None
    denial_reason: Optional[str] = None
    csr_summary: str = ""
    source: Optional[str] = None
