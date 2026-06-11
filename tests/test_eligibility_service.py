"""Tests for Eligibility Service."""

import pytest
from services.eligibility_service import EligibilityService


def test_eligibility_active_member():
    """Test checking eligibility for active member."""
    service = EligibilityService()

    response = service.check_eligibility(
        member_id="MEM001",
        date_of_birth="1985-03-15",
    )

    assert response.status == "Active"
    assert response.plan_name == "Blue Cross Blue Shield PPO"


def test_eligibility_member_not_found():
    """Test checking eligibility for non-existent member."""
    service = EligibilityService()

    response = service.check_eligibility(
        member_id="MEM999",
        date_of_birth="2000-01-01",
    )

    assert response.status == "NotFound"


def test_eligibility_dob_mismatch():
    """Test checking eligibility with wrong DOB."""
    service = EligibilityService()

    response = service.check_eligibility(
        member_id="MEM001",
        date_of_birth="2000-01-01",  # Wrong DOB
    )

    assert response.status == "DOBMismatch"


def test_eligibility_terminated_member():
    """Test checking eligibility for terminated member."""
    service = EligibilityService()

    response = service.check_eligibility(
        member_id="MEM003",
        date_of_birth="1978-11-30",
    )

    assert response.status == "Terminated"
    assert response.termination_date == "2024-06-30"
