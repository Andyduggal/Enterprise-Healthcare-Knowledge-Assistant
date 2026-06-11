"""Benefits Data Adapter - Interface and Mock Implementation."""

from abc import ABC, abstractmethod
from typing import Optional
from models.benefits_models import BenefitsRequest, BenefitsResponse, PolicyEvidence
from data import mock_members, mock_benefits


class BenefitsDataAdapter(ABC):
    """Abstract adapter for benefits data sources."""

    @abstractmethod
    def check_benefit_coverage(self, request: BenefitsRequest) -> BenefitsResponse:
        """Check benefit coverage for a service."""
        pass


class MockBenefitsDataAdapter(BenefitsDataAdapter):
    """Mock benefits adapter using local benefits data."""

    def check_benefit_coverage(self, request: BenefitsRequest) -> BenefitsResponse:
        """Check benefit coverage using mock data."""
        # Verify member
        member = mock_members.get_member(request.member_id)
        if not member or not mock_members.verify_member_dob(
            request.member_id, request.date_of_birth
        ):
            return BenefitsResponse(
                member_id=request.member_id,
                service_category=request.service_category,
                covered=False,
                csr_summary="Member not found or DOB mismatch",
                source="Mock Benefits System",
            )

        # Get plan benefits
        plan_id = member.get("plan_id")
        benefit = mock_benefits.get_benefit(plan_id, request.service_category)

        if not benefit:
            return BenefitsResponse(
                member_id=request.member_id,
                service_category=request.service_category,
                covered=False,
                csr_summary=f"Service {request.service_category} not found in plan documents",
                source="Mock Benefits System",
            )

        # Build response
        csr_summary = f"{request.service_category} is "
        if benefit["covered"]:
            csr_summary += f"covered with copay {benefit.get('copay', 'N/A')}"
            if benefit.get("requires_prior_auth"):
                csr_summary += " - Prior auth required"
        else:
            csr_summary += "not covered"

        evidence = []
        if benefit["covered"]:
            evidence.append(
                PolicyEvidence(
                    source_file=f"{plan_id}_benefits.pdf",
                    section_title=f"{request.service_category} Coverage",
                    retrieval_mode="direct_lookup",
                    score=1.0,
                    citation_text=f"Copay: {benefit.get('copay', 'N/A')}. "
                    f"Coinsurance: {benefit.get('coinsurance', 'N/A')}.",
                )
            )

        return BenefitsResponse(
            member_id=request.member_id,
            service_category=request.service_category,
            covered=benefit.get("covered", False),
            copay=benefit.get("copay"),
            coinsurance=benefit.get("coinsurance"),
            deductible_applies=benefit.get("deductible_applies", False),
            requires_prior_auth=benefit.get("requires_prior_auth", False),
            limitations=benefit.get("limitations"),
            csr_summary=csr_summary,
            evidence=evidence,
            source="Mock Benefits System",
        )
