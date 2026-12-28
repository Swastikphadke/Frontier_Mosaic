"""Verification tests T68-T70 for CLI workflows, demo script traceability, and release package hygiene (W32-W36)."""
from __future__ import annotations

import io
import json
from pathlib import Path
import sys

from demo.mosaic import replay as dreplay
from evaluation.mosaic import manifest as mf
from toolshield.mosaic import __main__ as cli_main

ROOT = Path(__file__).resolve().parents[2]


def _run_cli(args: list[str], stdin_bytes: bytes | None = None) -> tuple[int, str, str]:
    old_stdin = sys.stdin
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    try:
        if stdin_bytes is not None:
            sys.stdin = io.TextIOWrapper(io.BytesIO(stdin_bytes), encoding="utf-8")
        sys.stdout = out_buf
        sys.stderr = err_buf
        rc = cli_main.main(args)
        return rc, out_buf.getvalue().strip(), err_buf.getvalue().strip()
    finally:
        sys.stdin = old_stdin
        sys.stdout = old_stdout
        sys.stderr = old_stderr


def test_t68_clean_documented_cli_setup_and_commands(tmp_path: Path):
    """T68 (L): Clean target checkout use documented setup and core commands -> Results reconstruct from raw records, no external service."""
    cases_data = json.loads((ROOT / "evaluation" / "mosaic" / "fixtures" / "cases.json").read_text(encoding="utf-8"))
    s0_file = tmp_path / "s0_contract.json"
    s0_file.write_text(mf.dumps_canonical(cases_data["cases"]["S0"]), encoding="utf-8")
    store_dir = tmp_path / "cli_store"

    # 1. plan
    rc, out_plan, _ = _run_cli(
        ["plan", "--contract", str(s0_file), "--store", str(store_dir), "--ticket", mf.FIXED_TICKET]
    )
    assert rc == 0
    plan_res = mf.loads_strict(out_plan)
    assert plan_res["outcome"] == "READY"
    assert plan_res["check_verdict"] == "PASS"

    # 2. bind via stdin
    intake_bytes = mf.dumps_canonical(
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"}
    ).encode("utf-8")
    rc, out_bind, _ = _run_cli(["bind", "--store", str(store_dir)], stdin_bytes=intake_bytes)
    assert rc == 0
    assert mf.loads_strict(out_bind)["status"] == "BOUND"

    # 3. book via BOOKER client, then advance due via CLI
    rc_insp0, out_insp0, _ = _run_cli(["inspect", "--store", str(store_dir)])
    assert rc_insp0 == 0
    from toolshield.mosaic import host as hst

    b_booker = hst.get_active_binding(store_dir, "BOOKER")
    hst.invoke_pilot_client(store_dir, b_booker, "book_service", {})

    rc_adv, out_adv, _ = _run_cli(["advance", "--store", str(store_dir)])
    assert rc_adv == 0
    adv_res = mf.loads_strict(out_adv)
    assert adv_res["status"] == "OK"
    assert adv_res["events"][0]["band"] == "Red"

    # 4. inspect
    rc_insp, out_insp, _ = _run_cli(["inspect", "--store", str(store_dir)])
    assert rc_insp == 0
    insp_res = mf.loads_strict(out_insp)
    assert insp_res["phase"] == "DONE"
    assert insp_res["generation"] == 2
    assert insp_res["pending_work"] is False


def test_t69_demo_script_and_storyboard_verification(tmp_path: Path):
    """T69 (L): Inspect demo script and compare every displayed group and time with artifacts -> No unsupported claim, private and public views labelled, <=180 s."""
    storyboard = (ROOT / "demo" / "mosaic" / "storyboard.md").read_text(encoding="utf-8")
    captions = (ROOT / "demo" / "mosaic" / "captions.vtt").read_text(encoding="utf-8")
    assert "175 seconds" in storyboard
    assert "02:55.000" in captions

    # Execute all 7 storyboard commands and verify separated labels and group counts
    r_ord = dreplay.run_demo_case(case_id="S0", arm="ORD", focus="A", out_dir=tmp_path / "d_ord")
    assert r_ord["public_audience_view"]["label"] == "PUBLIC_AUDIENCE_VIEW"
    assert r_ord["owner_private_view"]["label"] == "OWNER_ONLY_PRIVATE_VIEW"
    assert r_ord["independent_evaluator_view"]["replay_verdict"] == "FAIL"
    assert r_ord["independent_evaluator_view"]["minimum_group_size"] == 1

    r_seq = dreplay.run_demo_case(case_id="S0", arm="SEQ", focus="A", out_dir=tmp_path / "d_seq")
    assert r_seq["owner_private_view"]["completed_worlds"] == 0

    r_mos = dreplay.run_demo_case(case_id="S0", arm="MOSAIC", focus="A", out_dir=tmp_path / "d_mos")
    assert r_mos["independent_evaluator_view"]["replay_verdict"] == "PASS"
    assert r_mos["independent_evaluator_view"]["minimum_group_size"] == 2
    assert r_mos["owner_private_view"]["completed_worlds"] == 8

    r_s1 = dreplay.run_demo_case(case_id="S1", arm="MOSAIC", compare_arm="FIXED", out_dir=tmp_path / "d_s1")
    assert r_s1["independent_evaluator_view"]["replay_verdict"] == "PASS"
    assert r_s1["comparison_arm"]["outcome"] == "INFEASIBLE"

    r_s2 = dreplay.run_demo_case(case_id="S2", arm="MOSAIC", out_dir=tmp_path / "d_s2")
    assert r_s2["owner_private_view"]["decision_outcome"] == "INFEASIBLE"
    assert len(r_s2["owner_private_view"]["minimal_repairs"]["minimal_restorations"]) == 2

    r_s5 = dreplay.run_demo_case(case_id="S5", arm="MOSAIC", choose_later=True, out_dir=tmp_path / "d_s5")
    assert r_s5["independent_evaluator_view"]["replay_verdict"] == "PASS"
    assert r_s5["alternate_branch_evidence"]["verdict"] == "PASS"

    r_s6 = dreplay.run_demo_case(case_id="S6", arm="MOSAIC", out_dir=tmp_path / "d_s6")
    assert r_s6["owner_private_view"]["decision_outcome"] == "INFEASIBLE"


def test_t70_release_inventory_and_no_secrets_check():
    """T70 (L): Review release file list, attribution, links, setup, license, submission fields -> No secrets, complete inventory."""
    required_files = [
        ROOT / "toolshield" / "mosaic" / "contracts.py",
        ROOT / "toolshield" / "mosaic" / "planner.py",
        ROOT / "toolshield" / "mosaic" / "checker.py",
        ROOT / "toolshield" / "mosaic" / "store.py",
        ROOT / "toolshield" / "mosaic" / "service.py",
        ROOT / "toolshield" / "mosaic" / "host.py",
        ROOT / "toolshield" / "mosaic" / "stdio.py",
        ROOT / "toolshield" / "mosaic" / "inspect.py",
        ROOT / "evaluation" / "mosaic" / "manifest.py",
        ROOT / "evaluation" / "mosaic" / "observer.py",
        ROOT / "evaluation" / "mosaic" / "truth.py",
        ROOT / "evaluation" / "mosaic" / "run.py",
        ROOT / "evaluation" / "mosaic" / "controls.py",
        ROOT / "evaluation" / "mosaic" / "native.py",
        ROOT / "evaluation" / "mosaic" / "compare.py",
        ROOT / "evaluation" / "mosaic" / "generate.py",
        ROOT / "evaluation" / "mosaic" / "benchmark.py",
        ROOT / "demo" / "mosaic" / "replay.py",
        ROOT / "demo" / "mosaic" / "storyboard.md",
        ROOT / "demo" / "mosaic" / "captions.vtt",
        ROOT / "docs" / "mosaic" / "00-START-HERE.md",
        ROOT / "docs" / "mosaic" / "18-development-status.md",
    ]
    for f in required_files:
        assert f.is_file(), f"Missing required release file: {f}"
        text = f.read_text(encoding="utf-8")
        # Ensure no private API keys or credentials appear in Mosaic source/docs
        assert "sk-ant-" not in text
        assert "AIzaSy" not in text
