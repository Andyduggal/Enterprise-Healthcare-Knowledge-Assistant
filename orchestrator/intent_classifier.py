"""Deterministic intent classification for CSR questions."""


class IntentClassifier:
    """Route user questions to one supported workflow.

    The classifier is intentionally deterministic for this demo: keyword
    priority is explicit, easy to audit, and covered by unit tests.
    """

    INTENTS = (
        "eligibility",
        "cob",
        "benefits",
        "claims",
        "prior_auth",
        "guardrail",
    )

    PRIOR_AUTH_KEYWORDS = ("prior auth", "authorization", "pa1", "pa2", "pa3", "pa4", "pa5")
    COB_KEYWORDS = ("primary", "secondary", "payer", "coordination of benefits", "cob")
    CLAIMS_KEYWORDS = ("claim", "clm1", "clm2", "clm3", "clm4", "status")
    BENEFITS_KEYWORDS = (
        "covered",
        "copay",
        "coinsurance",
        "deductible",
        "benefit",
        "mri",
        "ct",
        "therapy",
        "visit",
        "service",
    )
    ELIGIBILITY_KEYWORDS = ("eligible", "coverage", "active", "enrolled", "plan")
    IMAGING_KEYWORDS = ("imaging", "mri", "ct")

    def classify(self, question: str) -> str:
        """Classify a CSR question into a supported workflow intent."""
        question_lower = question.lower()

        if self._contains_any(question_lower, self.PRIOR_AUTH_KEYWORDS):
            return "prior_auth"

        if self._contains_any(question_lower, self.COB_KEYWORDS):
            return "cob"

        if self._is_claims_question(question_lower):
            return "claims"

        if self._contains_any(question_lower, self.BENEFITS_KEYWORDS):
            return "benefits"

        if self._is_eligibility_question(question_lower):
            return "eligibility"

        return "guardrail"

    @staticmethod
    def _contains_any(text: str, keywords: tuple[str, ...]) -> bool:
        return any(keyword in text for keyword in keywords)

    def _is_claims_question(self, question: str) -> bool:
        if not self._contains_any(question, self.CLAIMS_KEYWORDS):
            return False
        return not self._contains_any(question, self.IMAGING_KEYWORDS)

    def _is_eligibility_question(self, question: str) -> bool:
        if not self._contains_any(question, self.ELIGIBILITY_KEYWORDS):
            return False
        return not self._contains_any(question, ("primary", "secondary"))
