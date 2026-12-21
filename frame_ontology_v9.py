from __future__ import annotations

from ontology.frame_ontology_core import (
    ANFISEvidenceFrame,
    AnomalyEvidenceFrame,
    ClassifierEvidenceFrame,
    ExplanationFrame,
    FrameOntologyEngineCore,
    FuzzyARTEvidenceFrame,
    HybridEvidenceFrame,
    OntologyDecisionFrame,
    OntologyThresholds,
    SecurityEventFrame,
    thresholds_from_dict,
)


V9_VERSION = "Ontology V9"
V9_POLICY_ID = "AE_ANFIS_FUZZY_CONSENSUS_V1"
V9_NEW_RULE_ID = "V9_R1_AE_AU_FN_CONSENSUS_MEDIUM"


class FrameOntologyEngineV9(FrameOntologyEngineCore):
    """
    Primary Ontology V9 policy.

    Base rules provide the established uncertainty/open-set triage logic.
    V9 adds one conservative consensus promotion:

        Autoencoder anomaly high
        + ANFIS Unknown
        + Fuzzy ART Novel
        + base priority in {Low, Watch}
        -> Medium

    The rule is intentionally conservative:
    - Autoencoder alone never creates Active priority.
    - Three independent non-MLP signals must agree.
    - Existing High/Medium decisions are protected.
    - No ground-truth label is used during inference.
    """

    def _ae_open_set_consensus(self, event: SecurityEventFrame) -> bool:
        return (
            self.anomaly_high(event)
            and event.anfis.is_unknown
            and event.fuzzy_art.is_novel
        )

    def infer(self, event: SecurityEventFrame) -> OntologyDecisionFrame:
        base_decision = super().infer(event)

        if (
            base_decision.review_priority in {"Low", "Watch"}
            and self._ae_open_set_consensus(event)
        ):
            contextual = self.get_contextual_evidence(event)

            return OntologyDecisionFrame(
                event_id=event.event_id,
                decision="Uncertain",
                risk_level="Medium",
                review_priority="Medium",
                risk_score=4,
                classifier_uncertainty=base_decision.classifier_uncertainty,
                evidence_strength="Strong",
                rule_id=V9_NEW_RULE_ID,
                explanation=ExplanationFrame(
                    reasons=[
                        "Autoencoder, ANFIS и Fuzzy ART одновременно "
                        "поддерживают неизвестность/аномальность события."
                    ],
                    supporting_evidence=[
                        "Autoencoder anomaly = High.",
                        "ANFIS = Unknown.",
                        "Fuzzy ART = Novel.",
                        f"Base priority = {base_decision.review_priority}.",
                        f"Base rule = {base_decision.rule_id}.",
                    ],
                    contextual_evidence=contextual,
                ),
            )

        return base_decision


__all__ = [
    "ANFISEvidenceFrame",
    "AnomalyEvidenceFrame",
    "ClassifierEvidenceFrame",
    "ExplanationFrame",
    "FrameOntologyEngineV9",
    "FuzzyARTEvidenceFrame",
    "HybridEvidenceFrame",
    "OntologyDecisionFrame",
    "OntologyThresholds",
    "SecurityEventFrame",
    "thresholds_from_dict",
    "V9_VERSION",
    "V9_POLICY_ID",
    "V9_NEW_RULE_ID",
]
