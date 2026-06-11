"""Eligibility Data Adapter - Interface and Mock Implementation."""

from abc import ABC, abstractmethod
from typing import Optional
from models.eligibility_models import EligibilityRequest, EligibilityResponse
from data import mock_members
from utils.date_utils import convert_to_iso_format


class EligibilityDataAdapter(ABC):
    """Abstract adapter for eligibility data sources."""

    @abstractmethod
    def check_eligibility(self, request: EligibilityRequest) -> EligibilityResponse:
        """Check member eligibility."""
        pass


class MockEligibilityDataAdapter(EligibilityDataAdapter):
    """Mock eligibility adapter using local member data."""

    def check_eligibility(self, request: EligibilityRequest) -> EligibilityResponse:
        """Check eligibility using mock data."""
        member = mock_members.get_member(request.member_id)

        if not member:
            return EligibilityResponse(
                member_id=request.member_id,
                status="NotFound",
                source="Mock Eligibility System",
            )

        # Convert DOB to ISO format for comparison
        normalized_dob = convert_to_iso_format(request.date_of_birth)
        if not normalized_dob or not mock_members.verify_member_dob(request.member_id, normalized_dob):
            return EligibilityResponse(
                member_id=request.member_id,
                status="DOBMismatch",
                source="Mock Eligibility System",
            )

        status = member.get("status", "Unknown")
        plan_name = member.get("plan_name", "Unknown Plan")
        effective_date = member.get("effective_date")
        termination_date = member.get("termination_date")

        return EligibilityResponse(
            member_id=request.member_id,
            status=status,
            plan_name=plan_name,
            effective_date=effective_date,
            termination_date=termination_date,
            source="Mock Eligibility System",
        )
