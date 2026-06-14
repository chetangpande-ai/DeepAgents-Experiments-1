"""Structured outputs for the QE lab."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TraceabilityRow(BaseModel):
    """Maps one requirement signal to QE coverage."""

    requirement_signal: str
    test_type: str
    suggested_test: str


class QEAnalysis(BaseModel):
    """A compact requirement analysis artifact."""

    summary: str
    business_rules: list[str] = Field(default_factory=list)
    integrations: list[str] = Field(default_factory=list)
    data_entities: list[str] = Field(default_factory=list)
    ambiguities: list[str] = Field(default_factory=list)
    test_scenarios: list[str] = Field(default_factory=list)
    non_functional_checks: list[str] = Field(default_factory=list)
    risk_level: Literal["low", "medium", "high"]
    risk_drivers: list[str] = Field(default_factory=list)
    traceability: list[TraceabilityRow] = Field(default_factory=list)

