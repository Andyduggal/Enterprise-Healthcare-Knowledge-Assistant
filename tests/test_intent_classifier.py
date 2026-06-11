"""Tests for Intent Classifier."""

import pytest
from orchestrator.intent_classifier import IntentClassifier


def test_eligibility_intent_classification():
    """Test eligibility intent classification."""
    classifier = IntentClassifier()
    intent = classifier.classify("Is the member eligible?")
    assert intent == "eligibility"


def test_benefits_intent_classification():
    """Test benefits intent classification."""
    classifier = IntentClassifier()
    intent = classifier.classify("Is MRI covered under the plan?")
    assert intent == "benefits"


def test_claims_intent_classification():
    """Test claims intent classification."""
    classifier = IntentClassifier()
    intent = classifier.classify("What is the status of claim CLM001?")
    assert intent == "claims"


def test_prior_auth_intent_classification():
    """Test prior auth intent classification."""
    classifier = IntentClassifier()
    intent = classifier.classify("Is prior auth PA001 approved?")
    assert intent == "prior_auth"


def test_cob_intent_classification():
    """Test COB intent classification."""
    classifier = IntentClassifier()
    intent = classifier.classify("Who is the primary payer?")
    assert intent == "cob"


def test_guardrail_classification():
    """Test guardrail classification for out-of-scope questions."""
    classifier = IntentClassifier()
    intent = classifier.classify("Can I get a sandwich?")
    assert intent == "guardrail"


def test_multiple_intents():
    """Test various intent patterns."""
    classifier = IntentClassifier()
    
    # Coverage and benefits
    intent = classifier.classify("What is my deductible?")
    assert intent == "benefits"
    
    # Eligibility
    intent = classifier.classify("Am I eligible for coverage?")
    assert intent == "eligibility"
    
    # Claims
    intent = classifier.classify("What is the status of CLM002?")
    assert intent == "claims"
