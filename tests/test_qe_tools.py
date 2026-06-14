from deepagents_qe_lab.qe_tools import (
    draft_test_scenarios,
    estimate_test_risk,
    find_ambiguities,
    run_qe_analysis,
)
from deepagents_qe_lab.sample_data import SAMPLE_REQUIREMENT


def test_requirement_analysis_finds_key_qe_artifacts() -> None:
    analysis = run_qe_analysis(SAMPLE_REQUIREMENT)

    assert analysis["risk_level"] == "high"
    assert "payment gateway" in analysis["integrations"]
    assert "inventory service" in analysis["integrations"]
    assert analysis["ambiguities"]
    assert analysis["test_scenarios"]
    assert analysis["traceability"]


def test_ambiguity_detection_flags_retry_and_mobile() -> None:
    ambiguities = find_ambiguities(SAMPLE_REQUIREMENT)

    assert any("retry" in item.lower() for item in ambiguities)
    assert any("mobile" in item.lower() for item in ambiguities)


def test_scenarios_adapt_when_payment_is_absent() -> None:
    scenarios = draft_test_scenarios("The profile page must show the user's display name.")

    assert all("payment" not in scenario.lower() for scenario in scenarios)
    assert all("card" not in scenario.lower() for scenario in scenarios)


def test_risk_estimation_changes_with_complexity() -> None:
    low = estimate_test_risk("The profile page must show the user's display name.")
    high = estimate_test_risk(SAMPLE_REQUIREMENT)

    assert low["risk_level"] == "low"
    assert high["risk_level"] == "high"

