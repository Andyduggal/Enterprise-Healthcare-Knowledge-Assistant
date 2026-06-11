"""Eligibility service for member coverage checks."""

from adapters.adapter_factory import AdapterFactory
from models.eligibility_models import EligibilityRequest, EligibilityResponse


DEFAULT_SERVICE_DATE = "2024-06-11"


class EligibilityService:
    """Check member eligibility through the configured adapter."""

    def __init__(self):
        self.adapter = AdapterFactory.get_eligibility_adapter()

    def check_eligibility(
        self,
        member_id: str,
        date_of_birth: str,
        date_of_service: str | None = None,
    ) -> EligibilityResponse:
        """Return eligibility status and plan details for a member."""
        request = EligibilityRequest(
            member_id=member_id,
            date_of_birth=date_of_birth,
            date_of_service=date_of_service or DEFAULT_SERVICE_DATE,
        )
        response = self.adapter.check_eligibility(request)

        if response.status == "Active":
            response.source = "Eligibility verified via mock system"
        elif response.status == "Terminated":
            response.source = f"Coverage terminated on {response.termination_date}"

        return response
