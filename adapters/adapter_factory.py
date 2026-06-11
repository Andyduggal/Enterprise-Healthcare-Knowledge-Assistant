"""Adapter Factory - Creates and configures data adapters."""

from adapters.eligibility_adapter import (
    EligibilityDataAdapter,
    MockEligibilityDataAdapter,
)
from adapters.cob_adapter import COBDataAdapter, MockCOBDataAdapter
from adapters.benefits_adapter import BenefitsDataAdapter, MockBenefitsDataAdapter
from adapters.claims_adapter import ClaimsDataAdapter, MockClaimsDataAdapter
from adapters.prior_auth_adapter import PriorAuthDataAdapter, MockPriorAuthDataAdapter


class AdapterFactory:
    """Factory for creating data adapters."""

    _adapter_mode = "mock"  # Can be switched to "real" in future

    @classmethod
    def get_eligibility_adapter(cls) -> EligibilityDataAdapter:
        """Get eligibility adapter."""
        if cls._adapter_mode == "mock":
            return MockEligibilityDataAdapter()
        # Future: return real EDI/FHIR adapter
        return MockEligibilityDataAdapter()

    @classmethod
    def get_cob_adapter(cls) -> COBDataAdapter:
        """Get COB adapter."""
        if cls._adapter_mode == "mock":
            return MockCOBDataAdapter()
        # Future: return real payer API adapter
        return MockCOBDataAdapter()

    @classmethod
    def get_benefits_adapter(cls) -> BenefitsDataAdapter:
        """Get benefits adapter."""
        if cls._adapter_mode == "mock":
            return MockBenefitsDataAdapter()
        # Future: return real SBC/plan document adapter
        return MockBenefitsDataAdapter()

    @classmethod
    def get_claims_adapter(cls) -> ClaimsDataAdapter:
        """Get claims adapter."""
        if cls._adapter_mode == "mock":
            return MockClaimsDataAdapter()
        # Future: return real claims platform adapter
        return MockClaimsDataAdapter()

    @classmethod
    def get_prior_auth_adapter(cls) -> PriorAuthDataAdapter:
        """Get prior auth adapter."""
        if cls._adapter_mode == "mock":
            return MockPriorAuthDataAdapter()
        # Future: return real UM/PA platform adapter
        return MockPriorAuthDataAdapter()

    @classmethod
    def set_adapter_mode(cls, mode: str):
        """Set adapter mode (mock or real)."""
        cls._adapter_mode = mode
