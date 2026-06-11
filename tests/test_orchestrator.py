"""Tests for Workflow Orchestrator."""

import pytest
from orchestrator.workflow_orchestrator import WorkflowOrchestrator


def test_orchestrator_eligibility_workflow():
    """Test orchestrator eligibility workflow."""
    orchestrator = WorkflowOrchestrator()

    result = orchestrator.process_question(
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Is the member eligible?",
    )

    assert result["intent"] == "eligibility"
    assert result["human_review_needed"] is False
    assert result["response"]["status"] == "Active"


def test_orchestrator_benefits_workflow():
    """Test orchestrator benefits workflow."""
    orchestrator = WorkflowOrchestrator()

    result = orchestrator.process_question(
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Is MRI imaging covered?",
    )

    assert result["intent"] == "benefits"
    assert result["response"]["covered"] is True


def test_orchestrator_claims_workflow():
    """Test orchestrator claims workflow."""
    orchestrator = WorkflowOrchestrator()

    result = orchestrator.process_question(
        member_id=None,
        date_of_birth=None,
        question="What is the status of claim CLM001?",
    )

    assert result["intent"] == "claims"
    assert result["response"]["status"] == "Paid"


def test_orchestrator_guardrail_workflow():
    """Test orchestrator guardrail for out-of-scope questions."""
    orchestrator = WorkflowOrchestrator()

    result = orchestrator.process_question(
        member_id="MEM001",
        date_of_birth="1985-03-15",
        question="Can I get a sandwich?",
    )

    assert result["intent"] == "guardrail"
    assert result["human_review_needed"] is True
