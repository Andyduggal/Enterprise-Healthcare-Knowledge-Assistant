"""Mock member eligibility data."""

from typing import Dict, Optional

MOCK_MEMBERS = {
    "MEM001": {
        "name": "John Smith",
        "date_of_birth": "1985-03-15",
        "status": "Active",
        "plan_id": "PLAN001",
        "plan_name": "Blue Cross Blue Shield PPO",
        "effective_date": "2023-01-01",
        "termination_date": None,
    },
    "MEM002": {
        "name": "Jane Doe",
        "date_of_birth": "1990-07-22",
        "status": "Active",
        "plan_id": "PLAN002",
        "plan_name": "United Healthcare HMO",
        "effective_date": "2023-06-01",
        "termination_date": None,
    },
    "MEM003": {
        "name": "Robert Johnson",
        "date_of_birth": "1978-11-30",
        "status": "Terminated",
        "plan_id": "PLAN001",
        "plan_name": "Blue Cross Blue Shield PPO",
        "effective_date": "2022-01-01",
        "termination_date": "2024-06-30",
    },
    "MEM004": {
        "name": "Alice Williams",
        "date_of_birth": "1988-05-10",
        "status": "Active",
        "plan_id": "PLAN003",
        "plan_name": "Cigna Preferred Provider",
        "effective_date": "2023-09-01",
        "termination_date": None,
    },
    "MEM005": {
        "name": "Michael Chen",
        "date_of_birth": "1992-12-08",
        "status": "Active",
        "plan_id": "PLAN002",
        "plan_name": "United Healthcare HMO",
        "effective_date": "2024-01-15",
        "termination_date": None,
    },
    "MEM006": {
        "name": "Sarah Martinez",
        "date_of_birth": "1980-09-25",
        "status": "Active",
        "plan_id": "PLAN001",
        "plan_name": "Blue Cross Blue Shield PPO",
        "effective_date": "2023-03-01",
        "termination_date": None,
    },
    "MEM007": {
        "name": "David Thompson",
        "date_of_birth": "1975-06-14",
        "status": "Active",
        "plan_id": "PLAN003",
        "plan_name": "Cigna Preferred Provider",
        "effective_date": "2023-07-01",
        "termination_date": None,
    },
    "MEM008": {
        "name": "Lisa Anderson",
        "date_of_birth": "1995-01-30",
        "status": "Active",
        "plan_id": "PLAN001",
        "plan_name": "Blue Cross Blue Shield PPO",
        "effective_date": "2024-02-01",
        "termination_date": None,
    },
    "MEM009": {
        "name": "James Wilson",
        "date_of_birth": "1982-04-20",
        "status": "Active",
        "plan_id": "PLAN004",
        "plan_name": "Aetna Select Network",
        "effective_date": "2023-08-01",
        "termination_date": None,
    },
    "MEM010": {
        "name": "Monica Reed",
        "date_of_birth": "1982-06-22",
        "status": "Active",
        "plan_id": "PLAN003",
        "plan_name": "Cigna Preferred Provider",
        "effective_date": "2023-11-01",
        "termination_date": None,
    },
}


def get_member(member_id: str) -> Optional[Dict]:
    """Get member record by ID."""
    return MOCK_MEMBERS.get(member_id)


def verify_member_dob(member_id: str, date_of_birth: str) -> bool:
    """Verify member date of birth matches record."""
    member = get_member(member_id)
    if not member:
        return False
    return member.get("date_of_birth") == date_of_birth
