"""Policy evidence and documentation models."""

from typing import Optional, List
from dataclasses import dataclass


@dataclass
class PolicyDocument:
    """Policy document or plan document."""
    document_id: str
    plan_name: str
    document_type: str  # SBC, Plan Document, Coverage Guide, etc.
    file_path: str
    content_summary: Optional[str] = None


@dataclass
class EvidenceItem:
    """Evidence citation from policy documents."""
    document_id: str
    section_title: str
    page_number: Optional[int] = None
    citation_text: str = ""
    relevance_score: float = 1.0
    retrieval_mode: str = "direct_lookup"  # direct_lookup, rag_search, keyword_search
