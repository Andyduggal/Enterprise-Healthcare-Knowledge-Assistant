"""Claims Service - Returns claim status."""

from models.claims_models import ClaimsRequest, ClaimsResponse
from adapters.adapter_factory import AdapterFactory


class ClaimsService:
    """Service to retrieve claim status and details."""

    def __init__(self):
        self.adapter = AdapterFactory.get_claims_adapter()

    def get_claim_status(
        self, claim_id: str, member_id: str = None, date_of_birth: str = None
    ) -> ClaimsResponse:
        """
        Get claim status and CSR-ready summary.

        Args:
            claim_id: Claim ID
            member_id: Optional member ID for verification
            date_of_birth: Optional DOB for verification

        Returns:
            ClaimsResponse with status and details
        """
        request = ClaimsRequest(
            claim_id=claim_id, member_id=member_id, date_of_birth=date_of_birth
        )

        response = self.adapter.get_claim_status(request)
        return response
