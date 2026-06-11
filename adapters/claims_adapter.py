"""Claims Data Adapter - Interface and Mock Implementation."""

from abc import ABC, abstractmethod
from typing import Optional
from models.claims_models import ClaimsRequest, ClaimsResponse
from data import mock_claims


class ClaimsDataAdapter(ABC):
    """Abstract adapter for claims data sources."""

    @abstractmethod
    def get_claim_status(self, request: ClaimsRequest) -> ClaimsResponse:
        """Get claim status and details."""
        pass


class MockClaimsDataAdapter(ClaimsDataAdapter):
    """Mock claims adapter using local claims data."""

    def get_claim_status(self, request: ClaimsRequest) -> ClaimsResponse:
        """Get claim status using mock data."""
        claim = mock_claims.get_claim(request.claim_id)

        if not claim:
            return ClaimsResponse(
                claim_id=request.claim_id,
                status="NotFound",
                csr_summary=f"Claim {request.claim_id} not found in system",
                source="Mock Claims System",
            )

        status = claim.get("status", "Unknown")
        csr_summary = f"Claim {request.claim_id} is {status}"

        if status == "Paid":
            csr_summary += f". Amount paid: ${claim.get('paid_amount', 'N/A')}"
        elif status == "Denied":
            csr_summary += f". Reason: {claim.get('denial_reason', 'Unknown')}"
        elif status == "Pending":
            csr_summary += ". Awaiting processing."
        elif status == "InReview":
            csr_summary += ". Under review by medical team."

        return ClaimsResponse(
            claim_id=request.claim_id,
            status=status,
            member_id=claim.get("member_id"),
            service_date=claim.get("service_date"),
            service_description=claim.get("service_description"),
            submitted_amount=claim.get("submitted_amount"),
            approved_amount=claim.get("approved_amount"),
            paid_amount=claim.get("paid_amount"),
            denial_reason=claim.get("denial_reason"),
            csr_summary=csr_summary,
            source="Mock Claims System",
        )
