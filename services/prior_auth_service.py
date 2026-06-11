"""Prior Authorization Service - Returns PA status."""

from models.prior_auth_models import PriorAuthRequest, PriorAuthResponse
from adapters.adapter_factory import AdapterFactory


class PriorAuthService:
    """Service to retrieve prior authorization status."""

    def __init__(self):
        self.adapter = AdapterFactory.get_prior_auth_adapter()

    def get_prior_auth_status(
        self,
        prior_auth_id: str,
        member_id: str = None,
        date_of_birth: str = None,
    ) -> PriorAuthResponse:
        """
        Get prior authorization status and CSR-ready summary.

        Args:
            prior_auth_id: Prior authorization ID
            member_id: Optional member ID for verification
            date_of_birth: Optional DOB for verification

        Returns:
            PriorAuthResponse with status and details
        """
        request = PriorAuthRequest(
            prior_auth_id=prior_auth_id,
            member_id=member_id,
            date_of_birth=date_of_birth,
        )

        response = self.adapter.get_prior_auth_status(request)
        return response
