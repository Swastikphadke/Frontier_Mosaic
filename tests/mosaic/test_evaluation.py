"""Verification tests T55-T58 for full evaluation suites, held-out parity, timing, and missing-world detection (W24-W25)."""
from __future__ import annotations

from pathlib import Path
import shutil

from evaluation.mosaic import benchmark as bmk
from evaluation.mosaic import compare as cmp
from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import run as erun
from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln


def test_t55_core_stdio_suite_including_s7_and_s8(tmp_path: Path):
    """T55 (V): Core stdio suite including S7 and S8 -> Exact §07 predictions, inherited deficit labelled, no missing cases."""
    out_dir = tmp_path / "core_stdio"
    suite_res = erun.run_suite("core", transport="stdio", out_dir=out_dir, use_subprocess=False)
    # 7 cases (S0, S1, S2, S3, S4, S7, S8) x 7 arms = 49 runs
    assert suite_res["total_runs"] == 49

    comp = cmp.compare_evidence_root(out_dir)
    assert comp["verdict"] == "PASS"
    assert comp["failures"] == []

    # Check S7 and S8 specifically
    s7_mosaic = next(
        r for r in suite_res["runs"] if r["case_id"] == "S7" and r["arm"] == "MOSAIC"
    )
    assert s7_mosaic["scheduled_worlds"] == 4
    assert s7_mosaic["completed_worlds"] == 4
    assert s7_mosaic["minimum_group_size"] == 4
    assert s7_mosaic["total_cost"] == 1

    s8_mosaic = next(
        r for r in suite_res["runs"] if r["case_id"] == "S8" and r["arm"] == "MOSAIC"
    )
    assert s8_mosaic["scheduled_worlds"] == 1
    assert s8_mosaic["completed_worlds"] == 0
    assert "PRIOR_DEFICIT" in s8_mosaic["replay_failures"]


def test_t56_reserved_h1_h5_and_generated_evaluation_plus_stress_copy(tmp_path: Path):
    """T56 (V): Reserved H1-H5 plus generated evaluation and stress copy -> Parity with independent truth per supported case."""
    heldout = gen.freeze_heldout_fixture()
    for hid in ("H1", "H2", "H3", "H4", "H5"):
        c_dict = heldout["cases"][hid]
        dec_m = pln.select(c_dict)
        dec_n = ctrl.select_native(c_dict)
        ver = chk.verify(c_dict, dec_m)
        assert ver["verdict"] == "PASS"
        assert dec_m["outcome"] == dec_n["outcome"]
        assert dec_m["feasible"] == dec_n["feasible"]
        if dec_m["outcome"] == "READY":
            assert dec_m["plan"] == dec_n["plan"]

    # Heldout suite run & compare
    h_out = tmp_path / "heldout_ev"
    erun.run_suite("heldout", transport="cli", out_dir=h_out)
    assert cmp.compare_evidence_root(h_out)["verdict"] == "PASS"

    # Full 101-case generated evaluation suite (100 seeded + 1 all-flexible n=12 stress case with 4096 candidates)
    eval_suite = gen.generate_suite(base_seed=270100, mode="BAND", include_stress_n12=True)
    assert len(eval_suite) == 101
    stress = eval_suite[-1]
    assert stress["stress"] is True
    assert stress["expected_decision"]["examined"] == 4096
    assert stress["oracle_check"]["verdict"] == "PASS"

    for item in eval_suite:
        assert item["oracle_check"]["verdict"] == "PASS"
        n_dec = ctrl.select_native(item["contract"])
        assert n_dec["outcome"] == item["expected_decision"]["outcome"]
        if n_dec["outcome"] == "READY":
            assert n_dec["plan"] == item["expected_decision"]["plan"]


def test_t57_run_timing_profile_twice_on_frozen_suite(tmp_path: Path):
    """T57 (V): Run timing profile §09 twice on same frozen suite -> Raw samples, equal workloads, alternating arms and retained errors."""
    run1 = bmk.run_benchmark(rounds=5, out_dir=tmp_path / "timing1")
    run2 = bmk.run_benchmark(rounds=5, out_dir=tmp_path / "timing2")

    for rep in (run1, run2):
        assert rep["rounds"] == 5
        assert len(rep["workloads"]) == 2
        for wl in rep["workloads"]:
            # Verify alternating arm order across rounds
            assert wl["round_orders"][0] == ["MOSAIC", "NATIVE"]
            assert wl["round_orders"][1] == ["NATIVE", "MOSAIC"]
            assert wl["round_orders"][2] == ["MOSAIC", "NATIVE"]
            for arm in ("MOSAIC", "NATIVE"):
                arm_data = wl["arms"][arm]
                assert arm_data["rounds"] == 5
                assert len(arm_data["samples"]) == 5
                assert arm_data["errors"] == 0
                assert arm_data["timeouts"] == 0


def test_t58_remove_one_world_from_evidence_causes_compare_failure(tmp_path: Path):
    """T58 (V): Remove one world from evidence then invoke comparison -> Nonzero, explicit missing denominator, no success summary."""
    out_dir = tmp_path / "t58_pilot"
    erun.run_suite("pilot", transport="cli", out_dir=out_dir)

    # Remove world H from S0_MOSAIC_BAND evidence directory
    s0_mosaic_worlds = out_dir / "S0_MOSAIC_BAND" / "worlds" / "H"
    shutil.rmtree(s0_mosaic_worlds)

    comp = cmp.compare_evidence_root(out_dir)
    assert comp["verdict"] == "FAIL"
    assert any(f.startswith("MISSING_DENOMINATOR:S0:MOSAIC:BAND:7/8") for f in comp["failures"])

    # CLI compare also exits nonzero (1)
    exit_code = cmp.main([str(out_dir)])
    assert exit_code != 0
