"""
DREAD risk scoring engine.

DREAD Score = (Damage + Reproducibility + Exploitability + Affected Users + Discoverability) / 5
Scale: 1-10 for each component.

Risk classification is configurable via RISK_THRESHOLDS below, per the project
methodology's requirement that scoring be configurable rather than hard-coded.
"""

# Configurable classification thresholds (upper bound inclusive for each band)
RISK_THRESHOLDS = [
    (3.0, "Low"),
    (5.0, "Medium"),
    (7.0, "High"),
    (10.0, "Critical"),
]

DREAD_COMPONENTS = [
    "damage",
    "reproducibility",
    "exploitability",
    "affected_users",
    "discoverability",
]


def validate_component(name: str, value: int):
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if value < 1 or value > 10:
        raise ValueError(f"{name} must be between 1 and 10 (got {value})")


def calculate_dread_score(damage, reproducibility, exploitability, affected_users, discoverability) -> float:
    values = {
        "damage": damage,
        "reproducibility": reproducibility,
        "exploitability": exploitability,
        "affected_users": affected_users,
        "discoverability": discoverability,
    }
    for name, value in values.items():
        validate_component(name, value)

    score = sum(values.values()) / 5
    return round(score, 2)


def classify_risk(score: float) -> str:
    for upper_bound, label in RISK_THRESHOLDS:
        if score <= upper_bound:
            return label
    return RISK_THRESHOLDS[-1][1]


def score_and_classify(damage, reproducibility, exploitability, affected_users, discoverability):
    score = calculate_dread_score(damage, reproducibility, exploitability, affected_users, discoverability)
    level = classify_risk(score)
    return score, level
