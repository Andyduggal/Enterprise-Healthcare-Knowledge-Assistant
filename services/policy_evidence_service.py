"""Policy Evidence Service - Retrieves policy citations."""

from typing import List
from models.policy_evidence_models import EvidenceItem


class PolicyEvidenceService:
    """Service to retrieve policy document evidence and citations."""

    def get_evidence_for_benefit(self, plan_id: str, service: str) -> List[EvidenceItem]:
        """
        Get policy evidence for a benefit.

        Future: This will integrate with RAG/vector search to find relevant policy text.

        Args:
            plan_id: Plan ID
            service: Service type

        Returns:
            List of evidence items with citations
        """
        # For now, return empty list. In future, search policy documents.
        return []
