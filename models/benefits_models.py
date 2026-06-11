"""Benefits service data models."""

from typing import Optional, List
from dataclasses import dataclass, field


@dataclass
class BenefitDetail:
    """Benefit coverage detail."""
    covered: bool
    copay: Optional[str] = None
    coinsurance: Optional[str] = None
    deductible_applies: bool = False
    requires_prior_auth: bool = False
    limitations: Optional[str] = None


@dataclass
class PolicyEvidence:
    """Policy document citation."""
    source_file: str
    section_title: str
    retrieval_mode: str  # Direct lookup, RAG search, etc.
    score: Optional[float] = None
    citation_text: str = ""


@dataclass
class BenefitsRequest:
    """Request to check benefit coverage."""
    member_id: str
    date_of_birth: str
    service_category: str
    date_of_service: Optional[str] = None


@dataclass
class BenefitsResponse:
    """Response with benefit coverage details."""
    member_id: str
    service_category: str
    covered: bool
    copay: Optional[str] = None
    coinsurance: Optional[str] = None
    deductible_applies: bool = False
    requires_prior_auth: bool = False
    limitations: Optional[str] = None
    csr_summary: str = ""
    evidence: List[PolicyEvidence] = field(default_factory=list)
    source: Optional[str] = None
