"""Mock prior authorization data."""

from typing import Dict, Optional

MOCK_PRIOR_AUTHS = {
    "PA001": {
        "prior_auth_id": "PA001",
        "member_id": "MEM001",
        "status": "Approved",
        "service": "MRI - Brain imaging",
        "service_date": "2024-06-15",
        "expiration_date": "2024-09-15",
        "denial_reason": None,
    },
    "PA002": {
        "prior_auth_id": "PA002",
        "member_id": "MEM002",
        "status": "Pending",
        "service": "CT - Abdomen/Pelvis",
        "service_date": "2024-06-20",
        "expiration_date": None,
        "denial_reason": None,
    },
    "PA003": {
        "prior_auth_id": "PA003",
        "member_id": "MEM004",
        "status": "Approved",
        "service": "Physical therapy - 30 sessions",
        "service_date": "2024-06-01",
        "expiration_date": "2024-09-01",
        "denial_reason": None,
    },
    "PA004": {
        "prior_auth_id": "PA004",
        "member_id": "MEM001",
        "status": "Denied",
        "service": "Cosmetic surgery",
        "service_date": None,
        "expiration_date": None,
        "denial_reason": "Service not medically necessary",
    },
    "PA005": {
        "prior_auth_id": "PA005",
        "member_id": "MEM005",
        "status": "Approved",
        "service": "Joint replacement - Left knee",
        "service_date": "2024-07-10",
        "expiration_date": "2024-10-10",
        "denial_reason": None,
    },
    "PA006": {
        "prior_auth_id": "PA006",
        "member_id": "MEM006",
        "status": "Approved",
        "service": "Coronary angiography",
        "service_date": "2024-06-25",
        "expiration_date": "2024-08-25",
        "denial_reason": None,
    },
    "PA007": {
        "prior_auth_id": "PA007",
        "member_id": "MEM007",
        "status": "Pending",
        "service": "Bariatric surgery - Gastric bypass",
        "service_date": "2024-07-15",
        "expiration_date": None,
        "denial_reason": None,
    },
    "PA008": {
        "prior_auth_id": "PA008",
        "member_id": "MEM008",
        "status": "Approved",
        "service": "Inpatient rehabilitation",
        "service_date": "2024-06-10",
        "expiration_date": "2024-07-10",
        "denial_reason": None,
    },
    "PA009": {
        "prior_auth_id": "PA009",
        "member_id": "MEM009",
        "status": "Denied",
        "service": "Experimental gene therapy",
        "service_date": None,
        "expiration_date": None,
        "denial_reason": "Treatment not FDA approved",
    },
    "PA010": {
        "prior_auth_id": "PA010",
        "member_id": "MEM010",
        "status": "Approved",
        "service": "CPT code 70553 - MRI brain with and without contrast",
        "service_date": "2024-06-11",
        "expiration_date": "2024-09-11",
        "denial_reason": None,
    },
}


def get_prior_auth(prior_auth_id: str) -> Optional[Dict]:
    """Get prior authorization by ID."""
    return MOCK_PRIOR_AUTHS.get(prior_auth_id)
