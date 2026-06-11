"""Mock insurance plans data for Coordination of Benefits."""

from typing import Dict, List, Optional

MOCK_PLANS = {
    "MEM001": [
        {
            "plan_id": "PLAN001",
            "plan_name": "Blue Cross Blue Shield PPO",
            "payer": "Blue Cross",
            "plan_type": "Commercial",
            "effective_date": "2023-01-01",
            "termination_date": None,
            "coverage_type": "Employee",
        },
        {
            "plan_id": "PLAN005",
            "plan_name": "Aetna Spouse Coverage",
            "payer": "Aetna",
            "plan_type": "Commercial",
            "effective_date": "2023-01-01",
            "termination_date": None,
            "coverage_type": "Spouse",
        },
    ],
    "MEM002": [
        {
            "plan_id": "PLAN002",
            "plan_name": "United Healthcare HMO",
            "payer": "United Healthcare",
            "plan_type": "Commercial",
            "effective_date": "2023-06-01",
            "termination_date": None,
            "coverage_type": "Employee",
        },
    ],
    "MEM004": [
        {
            "plan_id": "PLAN003",
            "plan_name": "Cigna Preferred Provider",
            "payer": "Cigna",
            "plan_type": "Commercial",
            "effective_date": "2023-09-01",
            "termination_date": None,
            "coverage_type": "Employee",
        },
        {
            "plan_id": "PLAN006",
            "plan_name": "Medicaid",
            "payer": "State Medicaid",
            "plan_type": "Medicaid",
            "effective_date": "2023-09-01",
            "termination_date": None,
            "coverage_type": "Employee",
        },
    ],
}


def get_plans_for_member(member_id: str) -> List[Dict]:
    """Get all plans for a member."""
    return MOCK_PLANS.get(member_id, [])


def determine_payer_order(member_id: str, date_of_service: str) -> List[Dict]:
    """Determine payer order based on COB rules."""
    plans = get_plans_for_member(member_id)
    
    # Filter active plans on date of service
    active_plans = []
    for plan in plans:
        effective = plan.get("effective_date", "")
        termination = plan.get("termination_date")
        
        if effective <= date_of_service:
            if termination is None or termination >= date_of_service:
                active_plans.append(plan)
    
    # Sort by COB rules: Employee > Spouse > Medicaid last
    def sort_key(plan):
        coverage_type = plan.get("coverage_type", "")
        plan_type = plan.get("plan_type", "")
        
        if plan_type == "Medicaid":
            return (3, 0)  # Medicaid last
        elif coverage_type == "Employee":
            return (0, 0)  # Employee first
        elif coverage_type == "Spouse":
            return (1, 0)  # Spouse second
        else:
            return (2, 0)
    
    active_plans.sort(key=sort_key)
    return active_plans
