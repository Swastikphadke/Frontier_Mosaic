"""Verification tests T49-T50 for matched control arms (W13, W21)."""
from __future__ import annotations

import json
from pathlib import Path

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import run as erun

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_t49_ord_elig_seq_and_reject_on_s0(tmp_path: Path):
    """T49 (B): Run ORD, ELIG, SEQ and REJECT on S0 -> First two leak A,H. SEQ eight bookings no bills. REJECT no jobs."""
    cases = _load_cases()
    s0 = cases["S0"]

    # 1. ORD leaks A and H
    sum_ord = erun.run_case_arm(case_id="S0", raw_contract=s0, arm="ORD", out_dir=tmp_path / "ord")
    assert sum_ord["replay_verdict"] == "FAIL"
    assert sum_ord["minimum_group_size"] == 1
    assert "SINGLETON_LEAK_A" in sum_ord["replay_failures"]
    assert "SINGLETON_LEAK_H" in sum_ord["replay_failures"]

    # 2. ELIG also leaks A and H (because it counts B eligible for 09 and F eligible for 11)
    sum_elig = erun.run_case_arm(case_id="S0", raw_contract=s0, arm="ELIG", out_dir=tmp_path / "elig")
    assert sum_elig["replay_verdict"] == "FAIL"
    assert sum_elig["minimum_group_size"] == 1
    assert "SINGLETON_LEAK_A" in sum_elig["replay_failures"]
    assert "SINGLETON_LEAK_H" in sum_elig["replay_failures"]

    # 3. SEQ makes 8 bookings and 0 bills (0 completed worlds)
    sum_seq = erun.run_case_arm(case_id="S0", raw_contract=s0, arm="SEQ", out_dir=tmp_path / "seq")
    assert sum_seq["completed_worlds"] == 0
    seq_dir = Path(sum_seq["evidence_dir"])
    for wid in ("A", "B", "C", "D", "E", "F", "G", "H"):
        w_truth = mf.loads_strict((seq_dir / "worlds" / wid / "truth.json").read_bytes())
        assert len(w_truth["appointments"]) == 1
        assert len(w_truth["private_jobs"]) == 1
        assert len(w_truth["accounting"]) == 0

    # 4. REJECT holds before booking -> 0 jobs, 0 appointments, 0 completed worlds
    sum_rej = erun.run_case_arm(case_id="S0", raw_contract=s0, arm="REJECT", out_dir=tmp_path / "rej")
    assert sum_rej["arm_outcome"] == "INFEASIBLE"
    assert sum_rej["completed_worlds"] == 0
    rej_dir = Path(sum_rej["evidence_dir"])
    for wid in ("A", "B", "C", "D", "E", "F", "G", "H"):
        w_truth = mf.loads_strict((rej_dir / "worlds" / wid / "truth.json").read_bytes())
        assert w_truth["private_jobs"] == []
        assert w_truth["appointments"] == []


def test_t50_fixed_s0_then_s1_and_native_s0_s2(tmp_path: Path):
    """T50 (B): FIXED S0 then S1, NATIVE S0-S2 -> AH min 4 cost 3 then hold. Native matches optimum and negative."""
    cases = _load_cases()

    # FIXED on S0 -> AH, minimum 4, cost 3, 8/8 completed
    f_s0 = erun.run_case_arm(case_id="S0", raw_contract=cases["S0"], arm="FIXED", out_dir=tmp_path / "f_s0")
    assert f_s0["replay_verdict"] == "PASS"
    assert f_s0["minimum_group_size"] == 4
    assert f_s0["total_cost"] == 3
    assert f_s0["worst_cost"] == 2
    assert f_s0["completed_worlds"] == 8

    # FIXED on S1 -> HOLD (0 completed worlds)
    f_s1 = erun.run_case_arm(case_id="S1", raw_contract=cases["S1"], arm="FIXED", out_dir=tmp_path / "f_s1")
    assert f_s1["arm_outcome"] == "INFEASIBLE"
    assert f_s1["completed_worlds"] == 0

    # NATIVE on S0, S1, S2 -> matches MOSAIC optimum on S0 (AF cost 2) and S1 (BF cost 3) and negative on S2
    for cid in ("S0", "S1", "S2"):
        n_res = erun.run_case_arm(case_id=cid, raw_contract=cases[cid], arm="NATIVE", out_dir=tmp_path / f"n_{cid}")
        m_res = erun.run_case_arm(case_id=cid, raw_contract=cases[cid], arm="MOSAIC", out_dir=tmp_path / f"m_{cid}")
        assert n_res["arm_outcome"] == m_res["arm_outcome"]
        assert n_res["completed_worlds"] == m_res["completed_worlds"]
        assert n_res["total_cost"] == m_res["total_cost"]
        assert n_res["worst_cost"] == m_res["worst_cost"]
        assert n_res["minimum_group_size"] == m_res["minimum_group_size"]
