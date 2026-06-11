"""Prior Auth Data Adapter - Interface and Mock Implementation."""

from abc import ABC, abstractmethod
from typing import Optional
from models.prior_auth_models import PriorAuthRequest, PriorAuthResponse
from data import mock_prior_auths


class PriorAuthDataAdapter(ABC):
    """Abstract adapter for prior authorization data sources."""

    @abstractmethod
    def get_prior_auth_status(self, request: PriorAuthRequest) -> PriorAuthResponse:
        """Get prior authorization status."""
        pass


class MockPriorAuthDataAdapter(PriorAuthDataAdapter):
    """Mock prior auth adapter using local prior auth data."""

    def get_prior_auth_status(self, request: PriorAuthRequest) -> PriorAuthResponse:
        """Get prior auth status using mock data."""
        prior_auth = mock_prior_auths.get_prior_auth(request.prior_auth_id)

        if not prior_auth:
            return PriorAuthResponse(
                prior_auth_id=request.prior_auth_id,
                status="NotFound",
                csr_summary=f"Prior auth {request.prior_auth_id} not found in system",
                source="Mock Prior Auth System",
            )

        status = prior_auth.get("status", "Unknown")
        csr_summary = f"Prior auth {request.prior_auth_id} is {status}"

        if status == "Approved":
            csr_summary += f" for {prior_auth.get('service', 'service')}"
            if prior_auth.get("expiration_date"):
                csr_summary += f". Expires {prior_auth.get('expiration_date')}"
        elif status == "Denied":
            csr_summary += f". Reason: {prior_auth.get('denial_reason', 'Unknown')}"
        elif status == "Pending":
            csr_summary += ". Awaiting approval decision."
        elif status == "NotRequired":
            csr_summary += f" for {prior_auth.get('service', 'this service')}"

        return PriorAuthResponse(
            prior_auth_id=request.prior_auth_id,
            status=status,
            member_id=prior_auth.get("member_id"),
            service=prior_auth.get("service"),
            service_date=prior_auth.get("service_date"),
            expiration_date=prior_auth.get("expiration_date"),
            denial_reason=prior_auth.get("denial_reason"),
            csr_summary=csr_summary,
            source="Mock Prior Auth System",
        )
