"""QE requirement-analysis tools.

These are intentionally deterministic so you can learn agent mechanics without
needing an LLM key. A real agent can still call the same tools.
"""

from __future__ import annotations

import re
from typing import Any

from deepagents_qe_lab.models import QEAnalysis, TraceabilityRow
from deepagents_qe_lab.sample_data import SAMPLE_REQUIREMENT


def load_sample_requirement() -> str:
    """Return the sample express-checkout requirement."""

    return SAMPLE_REQUIREMENT


def _sentences(requirement: str) -> list[str]:
    cleaned = " ".join(line.strip() for line in requirement.splitlines() if line.strip())
    parts = re.split(r"(?<=[.!?])\s+|\s+\d+\.\s+", cleaned)
    return [part.strip(" -") for part in parts if part.strip(" -")]


def _contains_any(text: str, terms: list[str]) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in terms)


def extract_qe_signals(requirement: str) -> dict[str, list[str]]:
    """Extract requirement signals useful for QE analysis."""

    sentences = _sentences(requirement)
    business_rules = [
        sentence
        for sentence in sentences
        if _contains_any(
            sentence,
            ["when ", "if ", "must ", "should ", "shall ", "validates", "creates", "sends", "notify", "lock"],
        )
    ]

    integration_terms = {
        "payment gateway": ["payment", "saved card", "card"],
        "inventory service": ["inventory", "reserves", "available items"],
        "notification service": ["email", "confirmation", "notify", "notifies"],
        "identity provider": ["login", "users", "lock"],
        "promotion service": ["promo", "discount", "coupon"],
        "shipping/address service": ["shipping address", "address"],
    }
    integrations = [
        name
        for name, terms in integration_terms.items()
        if _contains_any(requirement, terms)
    ]

    data_terms = [
        "cart",
        "customer",
        "shipping address",
        "payment method",
        "promo code",
        "order",
        "inventory",
        "email confirmation",
        "login",
        "users",
        "admin",
    ]
    data_entities = [term for term in data_terms if term in requirement.lower()]

    channels = [channel for channel in ["web", "mobile"] if channel in requirement.lower()]

    return {
        "business_rules": business_rules,
        "integrations": integrations,
        "data_entities": data_entities,
        "channels": channels,
    }


def find_ambiguities(requirement: str) -> list[str]:
    """Find ambiguous or under-specified parts of a requirement."""

    checks: list[tuple[str, str]] = [
        ("quickly", "Define the expected checkout completion time and load profile."),
        ("several", "Replace 'several' with an exact threshold and boundary values."),
        ("failed attempts", "Define lockout window, reset policy, and admin override rules."),
        ("clear error", "Define exact payment failure messages and retry guidance."),
        ("allows retry", "Define retry limit, timeout behavior, and duplicate-charge prevention."),
        ("within 5 seconds", "Specify whether 5 seconds is p50, p95, or p99 and under what traffic."),
        ("inventory changes", "Define reservation rules when only part of the cart is available."),
        ("mobile", "Mobile support needs specific devices, browsers, operating systems, and accessibility expectations."),
        ("promo code", "Define promo expiry, stacking, invalid-code handling, and audit behavior."),
        ("notify", "Define notification channel, recipients, content, retry, and delivery SLA."),
    ]
    lowered = requirement.lower()
    findings = [message for needle, message in checks if needle in lowered]

    if "payment" in lowered and "idempot" not in lowered:
        findings.append("Payment flow should specify idempotency to prevent duplicate orders or charges.")
    if "email" in lowered and "bounce" not in lowered:
        findings.append("Notification flow should specify what happens when email delivery fails.")

    return findings


def draft_test_scenarios(requirement: str) -> list[str]:
    """Draft representative QE test scenarios from a requirement."""

    lowered = requirement.lower()
    scenarios: list[str] = []

    if _contains_any(lowered, ["checkout", "cart", "order", "payment", "card"]):
        scenarios.extend(
            [
                "Happy path: saved card succeeds, order is created, inventory is reduced, and confirmation email is sent.",
                "Validation path: missing or invalid shipping address blocks order creation with field-level feedback.",
            ]
        )
    if _contains_any(lowered, ["payment", "card"]):
        scenarios.extend(
            [
                "Payment failure: declined saved card shows configured error text and does not create an order.",
                "Retry path: customer retries payment without duplicate order creation or duplicate charges.",
            ]
        )
    if "inventory" in lowered:
        scenarios.append(
            "Inventory race: stock changes after Pay Now and the customer receives the expected reservation outcome."
        )
    if "promo" in lowered:
        scenarios.append(
            "Promo path: valid, expired, invalid, and conflicting promo codes are handled consistently."
        )
    if _contains_any(lowered, ["web", "mobile"]):
        scenarios.append("Cross-channel regression: same rules work on supported web and mobile environments.")
    if _contains_any(lowered, ["seconds", "quickly", "performance"]):
        scenarios.append("Performance check: completion meets the agreed latency percentile and load profile.")
    if _contains_any(lowered, ["login", "lock", "failed attempts"]):
        scenarios.extend(
            [
                "Security path: user is locked exactly at the configured failed-attempt threshold.",
                "Boundary path: one attempt below the threshold does not lock the user.",
                "Recovery path: locked user follows the defined unlock or reset process.",
            ]
        )
    if _contains_any(lowered, ["notify", "notification", "email"]):
        scenarios.append(
            "Notification path: the configured recipient receives the expected message after the triggering event."
        )

    if not scenarios:
        scenarios = [
            "Positive path: the requirement behavior works for a valid user and valid data.",
            "Negative path: invalid or missing data is rejected with useful feedback.",
            "Boundary path: minimum, maximum, and just-outside limits behave as expected.",
        ]

    return scenarios


def estimate_test_risk(requirement: str) -> dict[str, Any]:
    """Estimate QE risk level and explain the drivers."""

    lowered = requirement.lower()
    drivers: list[str] = []
    weighted_terms = [
        ("payment", "Payment creates financial and idempotency risk.", 2),
        ("inventory", "Inventory updates create concurrency and consistency risk.", 2),
        ("login", "Login behavior can create authentication and account-lockout risk.", 2),
        ("lock", "Lockout rules need boundary and recovery coverage.", 1),
        ("mobile", "Multi-channel support increases compatibility coverage.", 1),
        ("within 5 seconds", "Explicit timing target adds performance risk.", 1),
        ("promo", "Promotion rules often create boundary and policy risk.", 1),
        ("email", "Notification dependency adds async failure modes.", 1),
        ("notify", "Notification dependency adds async failure modes.", 1),
    ]

    score = 0
    for term, message, weight in weighted_terms:
        if term in lowered:
            score += weight
            drivers.append(message)

    if score >= 6:
        risk_level = "high"
    elif score >= 3:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {"risk_level": risk_level, "score": score, "drivers": drivers}


def build_traceability_matrix(requirement: str) -> list[dict[str, str]]:
    """Build a compact requirement-to-test traceability matrix."""

    signals = extract_qe_signals(requirement)
    scenarios = draft_test_scenarios(requirement)
    rows: list[TraceabilityRow] = []

    for index, rule in enumerate(signals["business_rules"][:5]):
        scenario = scenarios[min(index, len(scenarios) - 1)] if scenarios else "Create exploratory test coverage."
        test_type = "functional"
        if "seconds" in rule.lower():
            test_type = "non-functional"
        elif "inventory" in rule.lower():
            test_type = "integration"
        elif "fails" in rule.lower() or "error" in rule.lower():
            test_type = "negative"

        rows.append(
            TraceabilityRow(
                requirement_signal=rule,
                test_type=test_type,
                suggested_test=scenario,
            )
        )

    return [row.model_dump() for row in rows]


def run_qe_analysis(requirement: str) -> dict[str, Any]:
    """Run deterministic QE requirement analysis and return a structured artifact."""

    signals = extract_qe_signals(requirement)
    risk = estimate_test_risk(requirement)
    analysis = QEAnalysis(
        summary="Requirement analysis for QE test design and risk discovery.",
        business_rules=signals["business_rules"],
        integrations=signals["integrations"],
        data_entities=signals["data_entities"],
        ambiguities=find_ambiguities(requirement),
        test_scenarios=draft_test_scenarios(requirement),
        non_functional_checks=[
            "Measure checkout completion against the agreed latency percentile.",
            "Check web/mobile accessibility and responsive behavior.",
            "Verify auditability for payment, order, inventory, and notification events.",
        ],
        risk_level=risk["risk_level"],
        risk_drivers=risk["drivers"],
        traceability=[
            TraceabilityRow(**row) for row in build_traceability_matrix(requirement)
        ],
    )
    return analysis.model_dump()
