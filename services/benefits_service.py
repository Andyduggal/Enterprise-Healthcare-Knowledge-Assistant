"""Benefits Service - Checks service coverage and copays."""

from adapters.adapter_factory import AdapterFactory
from models.benefits_models import BenefitsRequest, BenefitsResponse
from services.eligibility_service import EligibilityService


class BenefitsService:
    """Service to check benefit coverage for requested services."""

    def __init__(self):
        self.adapter = AdapterFactory.get_benefits_adapter()
        self.eligibility_service = EligibilityService()

    def check_benefit_coverage(
        self,
        member_id: str,
        date_of_birth: str,
        service_category: str,
        date_of_service: str = None,
    ) -> BenefitsResponse:
        """
        Check if a service is covered under the member's plan.

        Eligibility is verified first because benefit interpretation depends on
        active coverage for the requested service date.
        """
        eligibility = self.eligibility_service.check_eligibility(
            member_id, date_of_birth, date_of_service
        )

        if eligibility.status != "Active":
            return BenefitsResponse(
                member_id=member_id,
                service_category=service_category,
                covered=False,
                csr_summary=(
                    f"Cannot check benefits. Member status: {eligibility.status}"
                ),
                source="Benefits Service - Eligibility Check Failed",
            )

        request = BenefitsRequest(
            member_id=member_id,
            date_of_birth=date_of_birth,
            service_category=service_category,
            date_of_service=date_of_service or "2024-06-11",
        )
        return self.adapter.check_benefit_coverage(request)
