"""Workflow orchestration for healthcare CSR assistant requests."""

import re
from typing import Any, Dict, Optional

from orchestrator.intent_classifier import IntentClassifier
from services.benefits_service import BenefitsService
from services.claims_service import ClaimsService
from services.cob_service import COBService
from services.eligibility_service import EligibilityService
from services.persistence_service import PersistenceService
from services.prior_auth_service import PriorAuthService
from utils.date_utils import convert_to_iso_format


REVIEW_STATUSES = {"denied", "pending", "inreview", "notfound"}
SERVICE_KEYWORDS = {
    "primary care": "primary_care",
    "specialist": "specialist_visits",
    "physical therapy": "physical_therapy",
    "therapy": "physical_therapy",
    "mri": "imaging",
    "ct": "imaging",
    "imaging": "imaging",
    "lab": "lab_work",
    "blood test": "lab_work",
    "emergency": "emergency_room",
    "er": "emergency_room",
    "preventive": "preventive_care",
    "urgent care": "urgent_care",
    "prescription": "prescription_services",
    "drug": "prescription_services",
}


class WorkflowOrchestrator:
    """Classify a question, execute the matching workflow, and persist the run."""

    def __init__(self):
        self.classifier = IntentClassifier()
        self.eligibility_service = EligibilityService()
        self.cob_service = COBService()
        self.benefits_service = BenefitsService()
        self.claims_service = ClaimsService()
        self.prior_auth_service = PriorAuthService()
        self.persistence_service = PersistenceService()

    def process_question(
        self,
        member_id: Optional[str],
        date_of_birth: Optional[str],
        question: str,
        date_of_service: Optional[str] = None,
        csr_id: Optional[str] = None,
        supervisor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Process a CSR question end to end."""
        normalized_dob = convert_to_iso_format(date_of_birth) if date_of_birth else None
        normalized_dos = (
            convert_to_iso_format(date_of_service) if date_of_service else None
        )

        intent = self.classifier.classify(question)

        try:
            response = self._run_workflow(
                intent=intent,
                member_id=member_id,
                date_of_birth=normalized_dob,
                question=question,
                date_of_service=normalized_dos,
            )
            human_review_needed = self._needs_human_review(intent, response)
        except Exception as exc:
            response = {
                "error": str(exc),
                "message": "Error processing request",
                "workflow": intent,
            }
            human_review_needed = True

        run_id = self._persist_run(
            member_id=member_id,
            question=question,
            intent=intent,
            response=response,
            human_review_needed=human_review_needed,
        )

        return {
            "run_id": run_id,
            "intent": intent,
            "response": response,
            "human_review_needed": human_review_needed,
            "csr_ready": self._format_for_csr(intent, response),
        }

    def _run_workflow(
        self,
        intent: str,
        member_id: Optional[str],
        date_of_birth: Optional[str],
        question: str,
        date_of_service: Optional[str],
    ) -> Dict[str, Any]:
        handlers = {
            "eligibility": lambda: self._handle_eligibility(
                member_id, date_of_birth, date_of_service
            ),
            "cob": lambda: self._handle_cob(member_id, date_of_birth, date_of_service),
            "benefits": lambda: self._handle_benefits(
                member_id, date_of_birth, question, date_of_service
            ),
            "claims": lambda: self._handle_claims(question, member_id, date_of_birth),
            "prior_auth": lambda: self._handle_prior_auth(
                question, member_id, date_of_birth
            ),
        }
        return handlers.get(intent, lambda: self._handle_guardrail(question))()

    def _persist_run(
        self,
        member_id: Optional[str],
        question: str,
        intent: str,
        response: Dict[str, Any],
        human_review_needed: bool,
    ) -> int:
        persisted_member_id = self._resolve_member_id(member_id, response)
        run_id = self.persistence_service.save_assistant_run(
            member_id=persisted_member_id,
            question=question,
            intent=intent,
            response=response,
            human_review_needed=human_review_needed,
        )

        if human_review_needed:
            self.persistence_service.add_to_human_review_queue(
                run_id=run_id,
                member_id=persisted_member_id,
                question=question,
                intent=intent,
                reason=self._review_reason(intent, response),
            )

        return run_id

    @staticmethod
    def _resolve_member_id(
        member_id: Optional[str],
        response: Dict[str, Any],
    ) -> Optional[str]:
        return (
            member_id
            or response.get("member_id")
            or response.get("memberId")
            or response.get("claim_member_id")
        )

    def _handle_eligibility(
        self,
        member_id: Optional[str],
        date_of_birth: Optional[str],
        date_of_service: Optional[str],
    ) -> Dict[str, Any]:
        if not member_id or not date_of_birth:
            return {
                "error": "Member ID and DOB are required for eligibility checks",
                "workflow": "eligibility",
            }

        result = self.eligibility_service.check_eligibility(
            member_id, date_of_birth, date_of_service
        )
        return {
            "workflow": "Eligibility",
            "member_id": result.member_id,
            "status": result.status,
            "plan_name": result.plan_name,
            "effective_date": result.effective_date,
            "termination_date": result.termination_date,
            "source": result.source,
        }

    def _handle_cob(
        self,
        member_id: Optional[str],
        date_of_birth: Optional[str],
        date_of_service: Optional[str],
    ) -> Dict[str, Any]:
        if not member_id or not date_of_birth:
            return {
                "error": "Member ID and DOB are required for COB checks",
                "workflow": "Coordination of Benefits",
            }

        result = self.cob_service.determine_payer_order(
            member_id, date_of_birth, date_of_service
        )
        return {
            "workflow": "Coordination of Benefits",
            "member_id": result.member_id,
            "message": result.message,
            "primary": result.primary_plan.payer if result.primary_plan else None,
            "secondary": result.secondary_plan.payer if result.secondary_plan else None,
            "tertiary": result.tertiary_plan.payer if result.tertiary_plan else None,
            "source": result.source,
        }

    def _handle_benefits(
        self,
        member_id: Optional[str],
        date_of_birth: Optional[str],
        question: str,
        date_of_service: Optional[str],
    ) -> Dict[str, Any]:
        if not member_id or not date_of_birth:
            return {
                "error": "Member ID and DOB are required for benefit checks",
                "workflow": "Benefits",
            }

        service = self._extract_service_from_question(question)
        if not service:
            return {
                "error": "Could not identify the requested service category",
                "workflow": "Benefits",
            }

        result = self.benefits_service.check_benefit_coverage(
            member_id, date_of_birth, service, date_of_service
        )
        return {
            "workflow": "Benefits",
            "member_id": result.member_id,
            "service": service,
            "covered": result.covered,
            "copay": result.copay,
            "coinsurance": result.coinsurance,
            "deductible_applies": result.deductible_applies,
            "requires_prior_auth": result.requires_prior_auth,
            "limitations": result.limitations,
            "csr_summary": result.csr_summary,
            "evidence": [
                {
                    "source": item.source_file,
                    "section": item.section_title,
                    "retrieval_mode": item.retrieval_mode,
                    "score": item.score,
                    "citation": item.citation_text,
                }
                for item in result.evidence
            ],
            "source": result.source,
        }

    def _handle_claims(
        self,
        question: str,
        member_id: Optional[str],
        date_of_birth: Optional[str],
    ) -> Dict[str, Any]:
        claim_id = self._extract_claim_id(question)
        if not claim_id:
            return {
                "error": "Could not identify a claim ID from the question",
                "workflow": "Claims",
            }

        result = self.claims_service.get_claim_status(
            claim_id, member_id=member_id, date_of_birth=date_of_birth
        )
        return {
            "workflow": "Claims",
            "claim_id": result.claim_id,
            "member_id": result.member_id,
            "status": result.status,
            "service_date": result.service_date,
            "service_description": result.service_description,
            "submitted_amount": result.submitted_amount,
            "approved_amount": result.approved_amount,
            "paid_amount": result.paid_amount,
            "denial_reason": result.denial_reason,
            "csr_summary": result.csr_summary,
            "source": result.source,
        }

    def _handle_prior_auth(
        self,
        question: str,
        member_id: Optional[str],
        date_of_birth: Optional[str],
    ) -> Dict[str, Any]:
        prior_auth_id = self._extract_prior_auth_id(question)
        if not prior_auth_id:
            return {
                "error": "Could not identify a prior authorization ID",
                "workflow": "Prior Authorization",
            }

        result = self.prior_auth_service.get_prior_auth_status(
            prior_auth_id, member_id=member_id, date_of_birth=date_of_birth
        )
        return {
            "workflow": "Prior Authorization",
            "prior_auth_id": result.prior_auth_id,
            "member_id": result.member_id,
            "status": result.status,
            "service": result.service,
            "service_date": result.service_date,
            "expiration_date": result.expiration_date,
            "denial_reason": result.denial_reason,
            "csr_summary": result.csr_summary,
            "source": result.source,
        }

    def _handle_guardrail(self, question: str) -> Dict[str, Any]:
        return {
            "workflow": "Guardrail",
            "message": "Unable to confidently route this request",
            "question": question,
            "recommendation": "Ask for more detail or send this case to supervisor review.",
            "human_review_needed": True,
        }

    def _needs_human_review(self, intent: str, response: Dict[str, Any]) -> bool:
        if intent == "guardrail" or response.get("human_review_needed"):
            return True
        if response.get("error"):
            return True
        return str(response.get("status", "")).lower() in REVIEW_STATUSES

    def _review_reason(self, intent: str, response: Dict[str, Any]) -> str:
        if intent == "guardrail":
            return "Unsupported or unclear request"
        if response.get("error"):
            return response["error"]
        status = response.get("status")
        if status:
            return f"Workflow returned status: {status}"
        return "Manual review recommended"

    def _extract_service_from_question(self, question: str) -> Optional[str]:
        question_lower = question.lower()
        for keyword, service in SERVICE_KEYWORDS.items():
            if keyword in question_lower:
                return service
        return None

    def _extract_claim_id(self, question: str) -> Optional[str]:
        match = re.search(r"(CLM\d+)", question, re.IGNORECASE)
        return match.group(1).upper() if match else None

    def _extract_prior_auth_id(self, question: str) -> Optional[str]:
        match = re.search(r"(PA\d+)", question, re.IGNORECASE)
        return match.group(1).upper() if match else None

    def _format_for_csr(self, intent: str, response: Dict[str, Any]) -> str:
        if not response:
            return "No response available."

        if "error" in response:
            return response["error"]

        if intent == "eligibility":
            return (
                f"Member is {response.get('status', 'Unknown')}. "
                f"Plan: {response.get('plan_name') or 'N/A'}"
            )
        if intent == "cob":
            return response.get("message") or "Unable to determine payer order."
        if intent == "benefits":
            return response.get("csr_summary") or (
                "Service is covered."
                if response.get("covered")
                else "Service is not covered."
            )
        if intent == "claims":
            return response.get("csr_summary") or (
                f"Claim status: {response.get('status', 'Unknown')}"
            )
        if intent == "prior_auth":
            return response.get("csr_summary") or (
                f"Prior auth status: {response.get('status', 'Unknown')}"
            )
        if intent == "guardrail":
            return response.get("message", "Unable to route this request.")

        return str(response)
