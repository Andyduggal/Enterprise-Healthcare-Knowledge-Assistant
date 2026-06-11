"""Coordination of Benefits (COB) Service."""

from adapters.adapter_factory import AdapterFactory
from models.cob_models import COBRequest, COBResponse
from services.eligibility_service import EligibilityService


class COBService:
    """Determine payer order for members with multiple coverages."""

    def __init__(self):
        self.adapter = AdapterFactory.get_cob_adapter()
        self.eligibility_service = EligibilityService()

    def determine_payer_order(
        self, member_id: str, date_of_birth: str, date_of_service: str = None
    ) -> COBResponse:
        """
        Determine primary, secondary, and tertiary payers.

        COB runs eligibility first, then applies adapter-backed payer ordering
        rules to active plans for the requested date of service.
        """
        eligibility = self.eligibility_service.check_eligibility(
            member_id, date_of_birth, date_of_service
        )

        if eligibility.status != "Active":
            return COBResponse(
                member_id=member_id,
                message=f"Cannot determine COB. Member status: {eligibility.status}",
                source="COB Service - Eligibility Check Failed",
            )

        request = COBRequest(
            member_id=member_id,
            date_of_birth=date_of_birth,
            date_of_service=date_of_service or "2024-06-11",
        )
        return self.adapter.determine_payer_order(request)
