"""Verification tests T16-T20 for the public counterfactual planner (W06-W07)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic.contracts import parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"
EXPECTED_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "expected.json"


def _load_fixtures() -> tuple[dict, dict]:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))["hand_labels"]
    return cases, expected


def test_t16_select_s0_s1_s2_from_public_inputs():
    """T16 (P): Select S0,S1,S2 from public inputs only -> Exact counts, assignments and outcomes in §07."""
    cases, expected = _load_fixtures()

    # S0 -> 16 examined, 4 feasible, AF, total 2, worst 1
    d0 = pln.select(cases["S0"])
    assert d0["outcome"] == "READY"
    assert d0["examined"] == 16
    assert d0["feasible"] == 4
    assert d0["plan"]["total"] == 2
    assert d0["plan"]["worst"] == 1
    assert {a["id"]: a["slot"] for a in d0["plan"]["assignments"]} == expected["S0_AF"]["assignments"]
    assert chk.verify(cases["S0"], d0)["verdict"] == "PASS"

    # S1 -> 8 examined, 2 feasible, BF, total 3, worst 2
    d1 = pln.select(cases["S1"])
    assert d1["outcome"] == "READY"
    assert d1["examined"] == 8
    assert d1["feasible"] == 2
    assert d1["plan"]["total"] == 3
    assert d1["plan"]["worst"] == 2
    assert {a["id"]: a["slot"] for a in d1["plan"]["assignments"]} == expected["S1_BF"]["assignments"]
    assert chk.verify(cases["S1"], d1)["verdict"] == "PASS"

    # S2 -> 4 examined, 0 feasible, INFEASIBLE NO_POLICY
    d2 = pln.select(cases["S2"])
    assert d2["outcome"] == "INFEASIBLE"
    assert d2["examined"] == 4
    assert d2["feasible"] == 0
    assert d2["reason"]["code"] == "NO_POLICY"
    assert d2["reason"]["witness"]["members"] == ["A"]
    assert chk.verify(cases["S2"], d2)["verdict"] == "PASS"


def test_t17_select_s3_s4_s7_s8():
    """T17 (P): Select S3,S4,S7,S8 -> AH, empty switches, A, prior hold with zero search."""
    cases, expected = _load_fixtures()

    # S3 (k=3) -> 16/1, AH, total 3, worst 2
    d3 = pln.select(cases["S3"])
    assert d3["outcome"] == "READY"
    assert d3["examined"] == 16
    assert d3["feasible"] == 1
    assert d3["plan"]["total"] == 3
    assert d3["plan"]["worst"] == 2
    assert {a["id"]: a["slot"] for a in d3["plan"]["assignments"]} == expected["S3_AH"]["assignments"]
    assert chk.verify(cases["S3"], d3)["verdict"] == "PASS"

    # S4 (NONE due 0) -> 16/16, empty switches (all preferred), total 0, worst 0
    d4 = pln.select(cases["S4"])
    assert d4["outcome"] == "READY"
    assert d4["examined"] == 16
    assert d4["feasible"] == 16
    assert d4["plan"]["total"] == 0
    assert d4["plan"]["worst"] == 0
    assert {a["id"]: a["slot"] for a in d4["plan"]["assignments"]} == expected["S4_NONE"]["assignments"]
    assert chk.verify(cases["S4"], d4)["verdict"] == "PASS"

    # S7 (REDSET prior) -> 4/2, A switches to 11, total 1, worst 1
    d7 = pln.select(cases["S7"])
    assert d7["outcome"] == "READY"
    assert d7["examined"] == 4
    assert d7["feasible"] == 2
    assert d7["plan"]["total"] == 1
    assert d7["plan"]["worst"] == 1
    assert {a["id"]: a["slot"] for a in d7["plan"]["assignments"]} == expected["S7_REDSET"]["assignments"]
    assert chk.verify(cases["S7"], d7)["verdict"] == "PASS"

    # S8 (ONE prior deficit) -> 0 examined, 0 feasible, INFEASIBLE PRIOR
    d8 = pln.select(cases["S8"])
    assert d8["outcome"] == "INFEASIBLE"
    assert d8["examined"] == 0
    assert d8["feasible"] == 0
    assert d8["reason"]["code"] == "PRIOR"
    assert d8["reason"]["witness"]["members"] == ["A"]
    assert chk.verify(cases["S8"], d8)["verdict"] == "PASS"


def test_t18_cap_15_and_interrupted_search_return_unknown():
    """T18 (P): Set S0 cap 15, separately interrupt after one passing leaf -> UNKNOWN, never install incumbent."""
    cases, _ = _load_fixtures()

    # 1. Cap 15 on S0 (16 candidates) -> UNKNOWN LIMIT, examined 0
    d_cap = pln.select(cases["S0"], max_candidates=15)
    assert d_cap["outcome"] == "UNKNOWN"
    assert d_cap["reason"]["code"] == "LIMIT"
    assert "plan" not in d_cap
    assert chk.verify(cases["S0"], d_cap)["verdict"] == "UNKNOWN"

    # 2. Interrupt after seeing at least one passing leaf (e.g., stop_after_leaves=6 on S0)
    # Leaf 3 (0-indexed: BH is leaf 5, BF is leaf 6, AH is leaf 9, AF is leaf 10)
    d_int = pln.select(cases["S0"], stop_after_leaves=8)
    assert d_int["outcome"] == "UNKNOWN"
    assert d_int["reason"]["code"] == "LIMIT"
    assert d_int["examined"] == 8
    assert d_int["feasible"] >= 1
    assert "plan" not in d_int
    assert chk.verify(cases["S0"], d_int)["verdict"] == "UNKNOWN"


def test_t19_lexicographic_tie_break_and_row_order_invariance():
    """T19 (P): S0 give all alternatives cost 1 then reverse input row order -> BH wins both by slot vector, cost 2 worst 1."""
    cases, _ = _load_fixtures()
    s0_equal = copy.deepcopy(cases["S0"])
    for row in s0_equal["rows"]:
        for opt in row["options"]:
            if opt["slot"] != row["preferred"]:
                opt["cost"] = 1

    # Under cost=1 for all 4 flexible IDs (A, B, F, H), AF, AH, BF, BH all have total=2, worst=1.
    # Let's check their slot vectors on (A, B, C, D, E, F, G, H):
    # BH: A=09, B=09, C=11, D=11, E=09, F=09, G=09, H=09 -> ("09","09","11","11","09","09","09","09")
    # BF: A=09, B=09, C=11, D=11, E=09, F=11, G=09, H=11 -> ("09","09","11","11","09","11","09","11")
    # AH: A=11, B=11, C=11, D=11, E=09, F=09, G=09, H=09 -> ("11","11","11","11","09","09","09","09")
    # AF: A=11, B=11, C=11, D=11, E=09, F=11, G=09, H=11 -> ("11","11","11","11","09","11","09","11")
    # Lexicographically smallest slot vector is BH!
    d_fwd = pln.select(s0_equal)
    assert d_fwd["outcome"] == "READY"
    assert d_fwd["plan"]["total"] == 2
    assert d_fwd["plan"]["worst"] == 1
    expected_bh = {
        "A": "09",
        "B": "09",
        "C": "11",
        "D": "11",
        "E": "09",
        "F": "09",
        "G": "09",
        "H": "09",
    }
    assert {a["id"]: a["slot"] for a in d_fwd["plan"]["assignments"]} == expected_bh
    assert chk.verify(s0_equal, d_fwd)["verdict"] == "PASS"

    # Reverse input row order -> identical winner BH
    s0_rev = copy.deepcopy(s0_equal)
    s0_rev["rows"] = list(reversed(s0_rev["rows"]))
    d_rev = pln.select(s0_rev)
    assert d_rev == d_fwd
    assert chk.verify(s0_rev, d_rev)["verdict"] == "PASS"


def test_t20_count_a_peers_under_preferred_vs_legal_eligibility():
    """T20 (P): Count A's 09/Red peers under preferred and legal actions separately -> Actual A, eligibility AB. Reject preferred claim."""
    cases, expected = _load_fixtures()
    s0 = parse_contract(cases["S0"])
    ord_map = expected["S0_ORD"]["assignments"]

    peers = pln.count_peers_for_outcome(s0, policy_assignments=ord_map, slot="09", band="Red")
    assert peers["actual_peers"] == ["A"]
    assert peers["eligible_peers"] == ["A", "B"]

    # Witness for preferred rule shows A alone at 09/Red because B was sent to 11
    wit = pln.explain_witness(s0, ord_map)
    assert wit is not None
    assert wit["members"] == ["A"]
    assert wit["size"] == 1
    assert {"id": "B", "slot": "11"} in wit["tried"]
