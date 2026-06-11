"""Command-line smoke runner for the Enterprise Healthcare CSR Assistant."""

from dataclasses import dataclass
from typing import Optional

from orchestrator.workflow_orchestrator import WorkflowOrchestrator


@dataclass(frozen=True)
class SmokeCase:
    """A representative CSR question used to validate workflow routing."""

    name: str
    question: str
    member_id: Optional[str] = None
    date_of_birth: Optional[str] = None


SMOKE_CASES = (
    SmokeCase(
        name="Eligibility",
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Is John Smith eligible for coverage?",
    ),
    SmokeCase(
        name="Benefits",
        member_id="MEM002",
        date_of_birth="1990-07-22",
        question="Is MRI imaging covered under the member's plan?",
    ),
    SmokeCase(name="Claims", question="What is the status of claim CLM001?"),
    SmokeCase(name="Prior Authorization", question="What is the status of prior auth PA001?"),
    SmokeCase(
        name="Coordination of Benefits",
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Who is the primary and secondary payer for this member?",
    ),
    SmokeCase(
        name="Guardrail",
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Can I get a sandwich for lunch?",
    ),
)


def main() -> None:
    """Run representative workflow checks from the command line."""
    orchestrator = WorkflowOrchestrator()

    print("Enterprise Healthcare CSR Assistant - smoke check")
    print("=" * 64)

    for index, case in enumerate(SMOKE_CASES, start=1):
        result = orchestrator.process_question(
            member_id=case.member_id,
            date_of_birth=case.date_of_birth,
            question=case.question,
        )
        print(f"\n{index}. {case.name}")
        print("-" * 64)
        print(f"Intent: {result['intent']}")
        print(f"Run ID: {result['run_id']}")
        print(f"Human review needed: {result['human_review_needed']}")
        print(f"CSR response: {result['csr_ready']}")

    print("\nSmoke check complete.")
    print("FastAPI docs: http://localhost:8000/docs")
    print("Streamlit UI: http://localhost:8503")


if __name__ == "__main__":
    main()
