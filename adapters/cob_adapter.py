"""COB Data Adapter - Interface and Mock Implementation."""

from abc import ABC, abstractmethod
from typing import Optional, List
from models.cob_models import COBRequest, COBResponse, Plan
from data import mock_plans, mock_members


class COBDataAdapter(ABC):
    """Abstract adapter for COB data sources."""

    @abstractmethod
    def determine_payer_order(self, request: COBRequest) -> COBResponse:
        """Determine payer order for member."""
        pass


class MockCOBDataAdapter(COBDataAdapter):
    """Mock COB adapter using local plan data."""

    def determine_payer_order(self, request: COBRequest) -> COBResponse:
        """Determine payer order using mock data."""
        # Verify member exists
        member = mock_members.get_member(request.member_id)
        if not member or not mock_members.verify_member_dob(
            request.member_id, request.date_of_birth
        ):
            return COBResponse(
                member_id=request.member_id,
                message="Member not found or DOB mismatch",
                source="Mock COB System",
            )

        # Get plans and determine order
        date_of_service = request.date_of_service or "2024-06-11"
        plans = mock_plans.determine_payer_order(request.member_id, date_of_service)

        primary = None
        secondary = None
        tertiary = None

        if len(plans) > 0:
            primary = Plan(
                plan_id=plans[0]["plan_id"],
                plan_name=plans[0]["plan_name"],
                payer=plans[0]["payer"],
                effective_date=plans[0]["effective_date"],
                termination_date=plans[0].get("termination_date"),
                plan_type=plans[0].get("plan_type", "Commercial"),
            )

        if len(plans) > 1:
            secondary = Plan(
                plan_id=plans[1]["plan_id"],
                plan_name=plans[1]["plan_name"],
                payer=plans[1]["payer"],
                effective_date=plans[1]["effective_date"],
                termination_date=plans[1].get("termination_date"),
                plan_type=plans[1].get("plan_type", "Commercial"),
            )

        if len(plans) > 2:
            tertiary = Plan(
                plan_id=plans[2]["plan_id"],
                plan_name=plans[2]["plan_name"],
                payer=plans[2]["payer"],
                effective_date=plans[2]["effective_date"],
                termination_date=plans[2].get("termination_date"),
                plan_type=plans[2].get("plan_type", "Commercial"),
            )

        # Build message
        message_parts = []
        if primary:
            message_parts.append(f"Bill {primary.payer} first")
        if secondary:
            message_parts.append(f"{secondary.payer} second")
        if tertiary:
            message_parts.append(f"{tertiary.payer} third")

        message = ". ".join(message_parts) + "." if message_parts else "No active plans found."

        return COBResponse(
            member_id=request.member_id,
            primary_plan=primary,
            secondary_plan=secondary,
            tertiary_plan=tertiary,
            message=message,
            source="Mock COB System",
        )
