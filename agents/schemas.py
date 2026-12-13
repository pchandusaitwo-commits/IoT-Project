from typing import Literal

from pydantic import BaseModel, Field


class Evidence(BaseModel):

    feature: str

    observed_value: str

    interpretation: str


class Citation(BaseModel):

    source: str

    chunk_id: str


class InvestigationReport(BaseModel):

    incident_title: str

    executive_summary: str

    suspected_threat: str

    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL"
    ]

    severity_reason: str

    attack_assessment: Literal[
        "SUSPECTED",
        "INCONCLUSIVE",
        "LIKELY_BENIGN"
    ]

    evidence: list[Evidence]

    device_behavior_analysis: str

    potential_impact: list[str]

    possible_causes: list[str]

    recommended_actions: list[str]

    alternative_explanations: list[str]

    false_positive_assessment: str

    limitations: list[str]

    conclusion: str

    citations: list[Citation]