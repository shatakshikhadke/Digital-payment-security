import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pytest
from dread import calculate_dread_score, classify_risk, score_and_classify, RISK_THRESHOLDS


def test_calculate_dread_score_basic():
    score = calculate_dread_score(8, 8, 8, 8, 8)
    assert score == 8.0


def test_calculate_dread_score_rounding():
    score = calculate_dread_score(7, 7, 7, 7, 8)
    assert score == 7.2


def test_calculate_dread_score_min_max():
    assert calculate_dread_score(1, 1, 1, 1, 1) == 1.0
    assert calculate_dread_score(10, 10, 10, 10, 10) == 10.0


@pytest.mark.parametrize("value", [0, -1, 11, 100])
def test_calculate_dread_score_rejects_out_of_range(value):
    with pytest.raises(ValueError):
        calculate_dread_score(value, 5, 5, 5, 5)


def test_classify_risk_boundaries():
    assert classify_risk(1.0) == "Low"
    assert classify_risk(3.0) == "Low"
    assert classify_risk(3.1) == "Medium"
    assert classify_risk(5.0) == "Medium"
    assert classify_risk(5.1) == "High"
    assert classify_risk(7.0) == "High"
    assert classify_risk(7.1) == "Critical"
    assert classify_risk(10.0) == "Critical"


def test_score_and_classify_combined():
    score, level = score_and_classify(9, 9, 9, 9, 9)
    assert score == 9.0
    assert level == "Critical"


def test_thresholds_are_configurable_and_ordered():
    bounds = [b for b, _ in RISK_THRESHOLDS]
    assert bounds == sorted(bounds)
    assert bounds[-1] == 10.0
