"""Mock benefits data."""

from typing import Dict, List, Optional

MOCK_BENEFITS = {
    "PLAN001": {  # Blue Cross Blue Shield PPO
        "primary_care": {
            "covered": True,
            "copay": "$30",
            "coinsurance": "20%",
            "deductible_applies": True,
            "requires_prior_auth": False,
            "limitations": "Limited to in-network providers",
        },
        "specialist_visits": {
            "covered": True,
            "copay": "$50",
            "coinsurance": "20%",
            "deductible_applies": True,
            "requires_prior_auth": False,
            "limitations": "Requires referral",
        },
        "physical_therapy": {
            "covered": True,
            "copay": "$40",
            "coinsurance": "20%",
            "deductible_applies": False,
            "requires_prior_auth": True,
            "limitations": "Limited to 30 visits per year",
        },
        "imaging": {
            "covered": True,
            "copay": "$150",
            "coinsurance": "20%",
            "deductible_applies": True,
            "requires_prior_auth": True,
            "limitations": "MRI and CT require prior authorization",
        },
        "lab_work": {
            "covered": True,
            "copay": "$0",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "In-network only",
        },
        "emergency_room": {
            "covered": True,
            "copay": "$250",
            "coinsurance": "20%",
            "deductible_applies": True,
            "requires_prior_auth": False,
            "limitations": "Waived if admitted",
        },
        "preventive_care": {
            "covered": True,
            "copay": "$0",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Per ACA preventive care guidelines",
        },
        "urgent_care": {
            "covered": True,
            "copay": "$75",
            "coinsurance": "20%",
            "deductible_applies": True,
            "requires_prior_auth": False,
            "limitations": "In-network preferred",
        },
        "prescription_services": {
            "covered": True,
            "copay": "$15 - $75 depending on tier",
            "coinsurance": None,
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "3-tier formulary",
        },
    },
    "PLAN002": {  # United Healthcare HMO
        "primary_care": {
            "covered": True,
            "copay": "$25",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Must use assigned PCP",
        },
        "specialist_visits": {
            "covered": True,
            "copay": "$40",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Referral required",
        },
        "physical_therapy": {
            "covered": True,
            "copay": "$35",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": True,
            "limitations": "Limited to 25 visits per year",
        },
        "imaging": {
            "covered": True,
            "copay": "$100",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": True,
            "limitations": "Referral and prior auth required",
        },
        "lab_work": {
            "covered": True,
            "copay": "$0",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "In-network only",
        },
        "emergency_room": {
            "covered": True,
            "copay": "$300",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Any facility",
        },
        "preventive_care": {
            "covered": True,
            "copay": "$0",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Per preventive care guidelines",
        },
        "urgent_care": {
            "covered": True,
            "copay": "$50",
            "coinsurance": "0%",
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "In-network preferred",
        },
        "prescription_services": {
            "covered": True,
            "copay": "$10 - $50 depending on tier",
            "coinsurance": None,
            "deductible_applies": False,
            "requires_prior_auth": False,
            "limitations": "Mail order available",
        },
    },
}


def get_benefit(plan_id: str, service_category: str) -> Optional[Dict]:
    """Get benefit details for a plan and service category."""
    plan_benefits = MOCK_BENEFITS.get(plan_id, {})
    return plan_benefits.get(service_category.lower().replace(" ", "_"))
