from dataclasses import dataclass, asdict, field


# ============================================================
# CLASSIFIER EVIDENCE
# ============================================================

@dataclass
class ClassifierEvidenceFrame:
    predicted_class: str
    confidence: float
    margin: float
    entropy: float
    normal_probability: float
    dos_probability: float


# ============================================================
# AUTOENCODER EVIDENCE
# ============================================================

@dataclass
class AnomalyEvidenceFrame:
    reconstruction_error: float
    anomaly_score: float


# ============================================================
# ANFIS EVIDENCE
# ============================================================

@dataclass
class ANFISEvidenceFrame:
    unknown_score: float
    prediction: int
    threshold: float

    @property
    def is_unknown(self):
        return self.prediction == 1


# ============================================================
# FUZZY ART EVIDENCE
# ============================================================

@dataclass
class FuzzyARTEvidenceFrame:
    match_score: float
    novelty_score: float
    prediction: int
    vigilance: float

    @property
    def is_novel(self):
        return self.prediction == 1


# ============================================================
# HYBRID EVIDENCE
# ============================================================

@dataclass
class HybridEvidenceFrame:
    decision: str
    models_agree: bool


# ============================================================
# SECURITY EVENT
# ============================================================

@dataclass
class SecurityEventFrame:
    event_id: int
    classifier: ClassifierEvidenceFrame
    anomaly: AnomalyEvidenceFrame
    anfis: ANFISEvidenceFrame
    fuzzy_art: FuzzyARTEvidenceFrame
    hybrid: HybridEvidenceFrame


# ============================================================
# EXPLANATION
# ============================================================

@dataclass
class ExplanationFrame:
    reasons: list[str] = field(default_factory=list)
    supporting_evidence: list[str] = field(default_factory=list)
    conflicting_evidence: list[str] = field(default_factory=list)
    contextual_evidence: list[str] = field(default_factory=list)


# ============================================================
# ONTOLOGY DECISION
# ============================================================

@dataclass
class OntologyDecisionFrame:
    event_id: int

    decision: str

    risk_level: str

    review_priority: str

    risk_score: int

    classifier_uncertainty: str

    evidence_strength: str

    rule_id: str

    explanation: ExplanationFrame

    def to_dict(self):
        return asdict(self)


# ============================================================
# THRESHOLDS
# ============================================================

@dataclass
class OntologyThresholds:
    low_confidence: float
    low_margin: float
    high_entropy: float

    high_reconstruction_error: float

    dos_support_probability: float

    anfis_threshold: float

    fuzzy_art_vigilance: float


# ============================================================
# THRESHOLDS FROM DICT
# ============================================================

def thresholds_from_dict(data):

    return OntologyThresholds(

        low_confidence=float(
            data["low_confidence"]
        ),

        low_margin=float(
            data["low_margin"]
        ),

        high_entropy=float(
            data["high_entropy"]
        ),

        high_reconstruction_error=float(
            data["high_reconstruction_error"]
        ),

        dos_support_probability=float(
            data["dos_support_probability"]
        ),

        anfis_threshold=float(
            data["anfis_threshold"]
        ),

        fuzzy_art_vigilance=float(
            data["fuzzy_art_vigilance"]
        ),
    )


# ============================================================
# ONTOLOGY CORE
# ============================================================

class FrameOntologyEngineCore:

    def __init__(self, thresholds):

        self.thresholds = thresholds


    # ========================================================
    # CLASSIFIER STATES
    # ========================================================

    def confidence_low(self, event):

        return (
            event.classifier.confidence
            <=
            self.thresholds.low_confidence
        )


    def margin_low(self, event):

        return (
            event.classifier.margin
            <=
            self.thresholds.low_margin
        )


    def entropy_high(self, event):

        return (
            event.classifier.entropy
            >=
            self.thresholds.high_entropy
        )


    # ========================================================
    # AUTOENCODER
    # ========================================================

    def anomaly_high(self, event):

        return (
            event.anomaly.reconstruction_error
            >=
            self.thresholds.high_reconstruction_error
        )


    # ========================================================
    # CLASSIFIER UNCERTAINTY
    # ========================================================

    def classifier_uncertainty_count(self, event):

        count = 0

        if self.confidence_low(event):
            count += 1

        if self.margin_low(event):
            count += 1

        if self.entropy_high(event):
            count += 1

        return count


    def classifier_uncertainty_level(self, event):

        count = self.classifier_uncertainty_count(
            event
        )

        if count == 0:
            return "Low"

        if count == 1:
            return "Weak"

        if count == 2:
            return "Moderate"

        return "Strong"


    # ========================================================
    # BOOL CONVERSION
    # ========================================================

    @staticmethod
    def _to_bool(value):

        if isinstance(value, bool):
            return value

        if isinstance(value, str):

            return (
                value
                .strip()
                .lower()
                in {
                    "true",
                    "1",
                    "yes",
                }
            )

        return bool(value)


    # ========================================================
    # BUILD EVENT
    #
    # true_attack и target здесь не используются.
    # ========================================================

    def build_event_frame(
        self,
        row,
        event_id,
    ):

        classifier = ClassifierEvidenceFrame(

            predicted_class=str(
                row["predicted_class"]
            ),

            confidence=float(
                row["classifier_confidence"]
            ),

            margin=float(
                row["class_margin"]
            ),

            entropy=float(
                row["classifier_entropy"]
            ),

            normal_probability=float(
                row["normal_probability"]
            ),

            dos_probability=float(
                row["dos_probability"]
            ),
        )


        anomaly = AnomalyEvidenceFrame(

            reconstruction_error=float(
                row["reconstruction_error"]
            ),

            anomaly_score=float(
                row["anomaly_score"]
            ),
        )


        anfis = ANFISEvidenceFrame(

            unknown_score=float(
                row["unknown_score"]
            ),

            prediction=int(
                row["anfis_prediction"]
            ),

            threshold=(
                self.thresholds.anfis_threshold
            ),
        )


        fuzzy_art = FuzzyARTEvidenceFrame(

            match_score=float(
                row["fuzzy_art_match"]
            ),

            novelty_score=float(
                row["novelty_score"]
            ),

            prediction=int(
                row["fuzzy_art_prediction"]
            ),

            vigilance=(
                self.thresholds
                .fuzzy_art_vigilance
            ),
        )


        hybrid = HybridEvidenceFrame(

            decision=str(
                row["hybrid_decision"]
            ),

            models_agree=(
                self._to_bool(
                    row["models_agree"]
                )
            ),
        )


        return SecurityEventFrame(

            event_id=event_id,

            classifier=classifier,

            anomaly=anomaly,

            anfis=anfis,

            fuzzy_art=fuzzy_art,

            hybrid=hybrid,
        )


    # ========================================================
    # CONTEXT
    # ========================================================

    def get_contextual_evidence(
        self,
        event,
    ):

        contextual = []


        if self.anomaly_high(event):

            contextual.append(

                "Autoencoder обнаруживает "
                "отклонение от Normal-профиля."
            )


            contextual.append(

                "Reconstruction error "
                "используется только как "
                "контекстный сигнал."
            )


        return contextual


    # ========================================================
    # INFERENCE CORE
    # ========================================================

    def infer(self, event):

        uncertainty = (
            self.classifier_uncertainty_level(
                event
            )
        )


        contextual = (
            self.get_contextual_evidence(
                event
            )
        )


        # ====================================================
        # V9_R2
        #
        # STRONGEST PATTERN
        #
        # ANFIS Unknown
        # Fuzzy Known
        # Strong MLP uncertainty
        # predicted DoS
        #
        # -> HIGH
        # ====================================================

        if (
            event.anfis.is_unknown
            and
            not event.fuzzy_art.is_novel
            and
            uncertainty == "Strong"
            and
            event.classifier.predicted_class == "DoS"
        ):

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Uncertain",

                risk_level="High",

                review_priority="High",

                risk_score=7,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="VeryStrong",

                rule_id=(
                    "V9_R2_AU_FK_STRONG_DOS"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "Выявлен сильный конфликт "
                        "между моделями в "
                        "DoS-подобной области."
                    ],

                    supporting_evidence=[

                        "ANFIS = Unknown.",

                        "Fuzzy ART = Known.",

                        (
                            "Classifier "
                            "uncertainty = Strong."
                        ),

                        "MLP predicted class = DoS.",
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R3
        #
        # ANFIS Unknown
        # Fuzzy Known
        # Strong uncertainty
        #
        # -> HIGH
        # ====================================================

        if (
            event.anfis.is_unknown
            and
            not event.fuzzy_art.is_novel
            and
            uncertainty == "Strong"
        ):

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Uncertain",

                risk_level="High",

                review_priority="High",

                risk_score=6,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="Strong",

                rule_id=(
                    "V9_R3_AU_FK_STRONG"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "ANFIS поддерживает "
                        "Unknown, Fuzzy ART "
                        "видит известную структуру, "
                        "а классификатор сильно "
                        "не уверен."
                    ],

                    supporting_evidence=[

                        "ANFIS = Unknown.",

                        "Fuzzy ART = Known.",

                        (
                            "Classifier "
                            "uncertainty = Strong."
                        ),
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R4
        #
        # ANFIS Unknown
        # Fuzzy Known
        # uncertainty != Strong
        #
        # V7 = Low
        # CORE = WATCH
        #
        # Не отправляем аналитику сразу,
        # но событие сохраняется для корреляции.
        # ====================================================

        if (
            event.anfis.is_unknown
            and
            not event.fuzzy_art.is_novel
        ):

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Watch",

                risk_level="Watch",

                review_priority="Watch",

                risk_score=2,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="Weak",

                rule_id=(
                    "V9_R4_AU_FK_WATCH"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "ANFIS обнаруживает "
                        "признаки неизвестности, "
                        "но остальные свидетельства "
                        "недостаточно сильны "
                        "для активного расследования."
                    ],

                    supporting_evidence=[
                        "ANFIS = Unknown."
                    ],

                    conflicting_evidence=[
                        "Fuzzy ART = Known."
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R5
        #
        # Both Known
        # Strong MLP uncertainty
        # predicted DoS
        #
        # -> MEDIUM
        # ====================================================

        if (
            not event.anfis.is_unknown
            and
            not event.fuzzy_art.is_novel
            and
            event.classifier.predicted_class == "DoS"
            and
            uncertainty == "Strong"
        ):

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Uncertain",

                risk_level="Medium",

                review_priority="Medium",

                risk_score=4,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="Moderate",

                rule_id=(
                    "V9_R5_AK_FK_STRONG_DOS"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "Обе метамодели считают "
                        "событие известным, "
                        "но MLP сильно не уверен "
                        "в DoS-подобной области."
                    ],

                    supporting_evidence=[

                        "MLP predicted class = DoS.",

                        (
                            "Classifier "
                            "uncertainty = Strong."
                        ),
                    ],

                    conflicting_evidence=[

                        "ANFIS = Known.",

                        "Fuzzy ART = Known.",
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R6
        #
        # Both Known
        # Strong uncertainty
        # not DoS
        #
        # V7 = Low
        # CORE = WATCH
        # ====================================================

        if (
            not event.anfis.is_unknown
            and
            not event.fuzzy_art.is_novel
            and
            uncertainty == "Strong"
        ):

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Watch",

                risk_level="Watch",

                review_priority="Watch",

                risk_score=2,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="Weak",

                rule_id=(
                    "V9_R6_AK_FK_STRONG_WATCH"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "ANFIS и Fuzzy ART "
                        "считают событие известным, "
                        "но MLP демонстрирует "
                        "сильную неопределённость."
                    ],

                    supporting_evidence=[
                        (
                            "Classifier "
                            "uncertainty = Strong."
                        ),
                    ],

                    conflicting_evidence=[

                        "ANFIS = Known.",

                        "Fuzzy ART = Known.",
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R7
        #
        # FUZZY NOVEL
        #
        # Не используем как Medium/High.
        # Но сохраняем событие как Watch.
        # ====================================================

        if event.fuzzy_art.is_novel:

            return OntologyDecisionFrame(

                event_id=event.event_id,

                decision="Watch",

                risk_level="Watch",

                review_priority="Watch",

                risk_score=2,

                classifier_uncertainty=(
                    uncertainty
                ),

                evidence_strength="Weak",

                rule_id=(
                    "V9_R7_FUZZY_NOVEL_WATCH"
                ),

                explanation=ExplanationFrame(

                    reasons=[

                        "Fuzzy ART обнаружил "
                        "структурную новизну, "
                        "но одного данного сигнала "
                        "недостаточно для активной "
                        "очереди расследования."
                    ],

                    supporting_evidence=[
                        "Fuzzy ART = Novel."
                    ],

                    contextual_evidence=(
                        contextual
                    ),
                ),
            )


        # ====================================================
        # V9_R8
        #
        # ORDINARY KNOWN
        #
        # -> LOW
        # ====================================================

        return OntologyDecisionFrame(

            event_id=event.event_id,

            decision="Known",

            risk_level="Low",

            review_priority="Low",

            risk_score=0,

            classifier_uncertainty=(
                uncertainty
            ),

            evidence_strength="None",

            rule_id="V9_R8_KNOWN",

            explanation=ExplanationFrame(

                reasons=[

                    "Существенных свидетельств "
                    "неизвестного поведения "
                    "не обнаружено."
                ],

                supporting_evidence=[

                    "ANFIS = Known.",

                    "Fuzzy ART = Known.",
                ],

                contextual_evidence=(
                    contextual
                ),
            ),
        )
