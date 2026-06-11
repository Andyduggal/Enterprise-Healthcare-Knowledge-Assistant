"""Evaluation Service - Runs test scenarios and collects metrics."""

from typing import Dict, List


class EvaluationService:
    """Service to run evaluation scenarios and track performance."""

    def __init__(self):
        self.test_scenarios = []
        self.evaluation_results = []

    def add_test_scenario(
        self, scenario_name: str, member_id: str, question: str, expected_intent: str
    ):
        """Add evaluation test scenario."""
        self.test_scenarios.append(
            {
                "name": scenario_name,
                "member_id": member_id,
                "question": question,
                "expected_intent": expected_intent,
            }
        )

    def run_evaluation(self, orchestrator) -> Dict:
        """Run all evaluation scenarios and collect results."""
        results = {
            "total_scenarios": len(self.test_scenarios),
            "passed": 0,
            "failed": 0,
            "details": [],
        }

        for scenario in self.test_scenarios:
            # This would call the orchestrator
            # For now, just track the scenario
            results["details"].append(
                {
                    "scenario": scenario["name"],
                    "expected": scenario["expected_intent"],
                    "status": "pending",
                }
            )

        return results
