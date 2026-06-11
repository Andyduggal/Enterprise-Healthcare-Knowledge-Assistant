"""Small HTTP client for the CSR Assistant API."""

from typing import Any, Dict, Optional

import requests
from requests import RequestException


DEFAULT_TIMEOUT_SECONDS = 10


class APIClient:
    """Convenience wrapper around the FastAPI backend."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def health_check(self) -> Dict[str, Any]:
        """Check API health."""
        return self._get("/health", timeout=5, error_key="message")

    def process_question(
        self,
        question: str,
        member_id: Optional[str] = None,
        date_of_birth: Optional[str] = None,
        date_of_service: Optional[str] = None,
        csr_id: Optional[str] = None,
        supervisor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Process a CSR question."""
        payload = {
            "question": question,
            "member_id": member_id,
            "date_of_birth": date_of_birth,
            "date_of_service": date_of_service,
            "csr_id": csr_id,
            "supervisor_id": supervisor_id,
        }
        return self._post("/question", payload, timeout=DEFAULT_TIMEOUT_SECONDS)

    def classify_intent(self, question: str) -> Dict[str, Any]:
        """Classify intent for a question."""
        return self._get(f"/intent-classifier/{question}", timeout=5)

    def get_human_review_queue(self) -> Dict[str, Any]:
        """Get pending human review cases."""
        return self._get("/human-review-queue", timeout=5)

    def _get(
        self,
        path: str,
        timeout: int,
        error_key: str = "error",
    ) -> Dict[str, Any]:
        try:
            response = requests.get(f"{self.base_url}{path}", timeout=timeout)
            response.raise_for_status()
            return response.json()
        except RequestException as exc:
            return {error_key: str(exc), "status": "error"}

    def _post(
        self,
        path: str,
        payload: Dict[str, Any],
        timeout: int,
    ) -> Dict[str, Any]:
        try:
            response = requests.post(
                f"{self.base_url}{path}",
                json=payload,
                timeout=timeout,
            )
            response.raise_for_status()
            return response.json()
        except RequestException as exc:
            return {"error": str(exc), "status": "error"}
