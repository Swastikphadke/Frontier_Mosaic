"""Verification tests T13-T15 for the independent bitmask checker (W05)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from toolshield.mosaic import checker as chk
from toolshield.mosaic.contracts import parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"
EXPECTED_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "expected.json"


def _load_fixtures() -> tuple[dict, dict]:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))["hand_labels"]
    return cases, expected


def _make_decision_from_map(
    assignments_map: dict[str, str],
    *,
    examined: int,
    feasible: int,
    total: int,
    worst: int,
    revision: int = 1,
    branches: list[str] | None = None,
) -> dict:
    return {
        "v": 1,
        "examined": examined,
        "feasible": feasible,
        "outcome": "READY",
        "plan": {
            "v": 1,
            "revision": revision,
            "assignments": [{"id": k, "slot": assignments_map[k]} for k in sorted(assignments_map.keys())],
            "total": total,
            "worst": worst,
            "branches": branches or ["BAND"],
        },
    }


def test_checker_never_imports_planner():
    """Checker must not import planner.py (§03, §04 A10)."""
    source = Path(chk.__file__).read_text(encoding="utf-8")
    assert "planner" not in source


def test_t13_check_s0_af_ah_and_preferred():
    """T13 (K): Check hand-labelled S0 AF, AH claiming optimum, preferred claiming safe -> PASS AF. FAIL AH as optimum and preferred as safe."""
    cases, expected = _load_fixtures()
    s0 = parse_contract(cases["S0"])

    # 1. AF passes as optimal (16 examined, 4 feasible, total 2, worst 1)
    dec_af = _make_decision_from_map(
        expected["S0_AF"]["assignments"], examined=16, feasible=4, total=2, worst=1
    )
    res_af = chk.verify(s0, dec_af)
    assert res_af["verdict"] == "PASS"
    assert res_af["examined"] == 16
    assert res_af["feasible"] == 4
    assert res_af["failures"] == []

    # 2. AH (FIXED) is safe but suboptimal (total 3, worst 2 vs optimal 2, 1) -> FAIL SUBOPTIMAL_PLAN
    dec_ah = _make_decision_from_map(
        expected["S0_FIXED"]["assignments"], examined=16, feasible=4, total=3, worst=2
    )
    res_ah = chk.verify(s0, dec_ah)
    assert res_ah["verdict"] == "FAIL"
    assert "SUBOPTIMAL_PLAN" in res_ah["failures"]

    # 3. Preferred (ORD) claiming safe -> FAIL PRIVACY_FLOOR_VIOLATION
    dec_ord = _make_decision_from_map(
        expected["S0_ORD"]["assignments"], examined=16, feasible=4, total=0, worst=0
    )
    res_ord = chk.verify(s0, dec_ord)
    assert res_ord["verdict"] == "FAIL"
    assert "PRIVACY_FLOOR_VIOLATION" in res_ord["failures"]
    assert res_ord["witness"]["members"] == ["A"]


def test_t14_check_s1_unauthorized_incomplete_and_wrong_cost():
    """T14 (K): Check S1 with AF, BF missing H, BF cost 0 separately -> FAIL unauthorized, incomplete and wrong cost."""
    cases, expected = _load_fixtures()
    s1 = parse_contract(cases["S1"])

    # Confirm valid BF passes on S1 (8 examined, 2 feasible, total 3, worst 2)
    dec_bf = _make_decision_from_map(
        expected["S1_BF"]["assignments"], examined=8, feasible=2, total=3, worst=2
    )
    assert chk.verify(s1, dec_bf)["verdict"] == "PASS"

    # 1. S1 with AF (A->11 is unauthorized in S1 because A only has 09)
    dec_af_on_s1 = _make_decision_from_map(
        expected["S0_AF"]["assignments"], examined=8, feasible=2, total=2, worst=1
    )
    res_unauth = chk.verify(s1, dec_af_on_s1)
    assert res_unauth["verdict"] == "FAIL"
    assert "UNAUTHORIZED_SLOT" in res_unauth["failures"]

    # 2. BF missing H in assignments
    dec_missing_h = copy.deepcopy(dec_bf)
    dec_missing_h["plan"]["assignments"] = [
        a for a in dec_missing_h["plan"]["assignments"] if a["id"] != "H"
    ]
    res_inc = chk.verify(s1, dec_missing_h)
    assert res_inc["verdict"] == "FAIL"
    assert "INCOMPLETE_ASSIGNMENT" in res_inc["failures"]

    # 3. BF claiming cost 0
    dec_wrong_cost = copy.deepcopy(dec_bf)
    dec_wrong_cost["plan"]["total"] = 0
    dec_wrong_cost["plan"]["worst"] = 0
    res_cost = chk.verify(s1, dec_wrong_cost)
    assert res_cost["verdict"] == "FAIL"
    assert "COST_MISMATCH" in res_cost["failures"]


def test_t15_verify_s2_negative_and_s0_false_negative():
    """T15 (K): Verify S2 negative then S0 false negative -> PASS 4/0 then FAIL 16/4."""
    cases, _ = _load_fixtures()
    s2 = parse_contract(cases["S2"])
    s0 = parse_contract(cases["S0"])

    # 1. Valid S2 negative (4 examined, 0 feasible, INFEASIBLE NO_POLICY)
    dec_s2 = {
        "v": 1,
        "examined": 4,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": {"code": "NO_POLICY", "examined": 4},
    }
    res_s2 = chk.verify(s2, dec_s2)
    assert res_s2["verdict"] == "PASS"
    assert res_s2["examined"] == 4
    assert res_s2["feasible"] == 0
    assert res_s2["witness"]["members"] == ["A"]

    # 2. S0 false negative claiming INFEASIBLE
    dec_s0_false_neg = {
        "v": 1,
        "examined": 16,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": {"code": "NO_POLICY", "examined": 16},
    }
    res_s0_bad = chk.verify(s0, dec_s0_false_neg)
    assert res_s0_bad["verdict"] == "FAIL"
    assert res_s0_bad["examined"] == 16
    assert res_s0_bad["feasible"] == 4
    assert "FEASIBLE_COUNT_MISMATCH" in res_s0_bad["failures"]
    assert "OUTCOME_MISMATCH" in res_s0_bad["failures"]
