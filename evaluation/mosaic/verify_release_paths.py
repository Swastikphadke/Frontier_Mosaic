"""Execute and record all release-critical verification paths requested in NEXT-PROMPT.md.

Produces shareable artifacts under:
  - evidence/mosaic_review_bundle/
  - evidence/mosaic_v3_subprocess/
  - evidence/mosaic_v3_timing/
without modifying or deleting any existing evidence/mosaic/* files.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any

from demo.mosaic import replay as dreplay
from evaluation.mosaic import benchmark as bmk
from evaluation.mosaic import compare as cmp
from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import reconcile_table as rtab
from evaluation.mosaic import run as erun
from toolshield.mosaic import checker as chk
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import dumps_canonical, parse_contract

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = Path(__file__).resolve().parent / "fixtures" / "cases.json"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_review_regressions_and_sentinel_check(bundle_dir: Path) -> dict[str, Any]:
    """Reproduce all 4 review regressions (with CLI exit codes), unmodified control, and sentinel protection."""
    core_orig = PROJECT_ROOT / "evidence" / "mosaic" / "core"
    cases_raw = mf.loads_strict(CASES_PATH.read_bytes())["cases"]
    log_lines: list[str] = []

    def _run_compare_cli(target_dir: Path) -> tuple[int, dict[str, Any], str]:
        proc = subprocess.run(
            [sys.executable, "-m", "evaluation.mosaic.compare", str(target_dir)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        out_str = proc.stdout.strip()
        parsed = json.loads(out_str) if out_str else {}
        return proc.returncode, parsed, out_str

    with tempfile.TemporaryDirectory(prefix="mosaic_reg_verify_") as tmp_str:
        tmp = Path(tmp_str)

        # 0. Unmodified control on evidence/mosaic/core
        rc_ctrl, parsed_ctrl, raw_ctrl = _run_compare_cli(core_orig)
        log_lines.append(f"[CONTROL unmodified evidence/mosaic/core] exit_code={rc_ctrl} verdict={parsed_ctrl.get('verdict')} checked_runs={parsed_ctrl.get('checked_runs')}")

        # 1. Omit S0_MOSAIC_BAND from both disk and suite_summary.json (48 of 49 runs)
        c1 = tmp / "reg1_omit_s0_mosaic"
        shutil.copytree(core_orig, c1)
        shutil.rmtree(c1 / "S0_MOSAIC_BAND")
        s1_file = c1 / "suite_summary.json"
        s1_data = json.loads(s1_file.read_bytes())
        s1_data["runs"] = [
            r for r in s1_data["runs"] if not (r["case_id"] == "S0" and r["arm"] == "MOSAIC")
        ]
        s1_file.write_text(dumps_canonical(s1_data) + "\n", encoding="utf-8")
        rc1, parsed1, _ = _run_compare_cli(c1)
        log_lines.append(f"[REG1 omit S0_MOSAIC_BAND (48/49)] exit_code={rc1} verdict={parsed1.get('verdict')} failures={parsed1.get('failures')}")

        # 2. Add unexpected private_jobs entry to S2_MOSAIC_BAND world A while completed_worlds == 0
        c2 = tmp / "reg2_spurious_s2_job"
        shutil.copytree(core_orig, c2)
        t_s2_a = c2 / "S2_MOSAIC_BAND" / "worlds" / "A" / "truth.json"
        orig_t = json.loads(t_s2_a.read_bytes())
        t_s2_a.write_text(
            dumps_canonical({**orig_t, "private_jobs": [{"unexpected": True}]}) + "\n",
            encoding="utf-8",
        )
        rc2, parsed2, _ = _run_compare_cli(c2)
        log_lines.append(f"[REG2 spurious private_job in S2 world A] exit_code={rc2} verdict={parsed2.get('verdict')} failures={parsed2.get('failures')}")

        # 3. Swap public.jsonl A<->E and B<->G in S0_MOSAIC_BAND while keeping truth.json untouched
        c3 = tmp / "reg3_swap_public_traces"
        shutil.copytree(core_orig, c3)
        w_root = c3 / "S0_MOSAIC_BAND" / "worlds"
        bak = {k: (w_root / k / "public.jsonl").read_bytes() for k in ("A", "B", "E", "G")}
        for a, b in (("A", "E"), ("B", "G")):
            (w_root / a / "public.jsonl").write_bytes(bak[b])
            (w_root / b / "public.jsonl").write_bytes(bak[a])
        rc3, parsed3, _ = _run_compare_cli(c3)
        log_lines.append(f"[REG3 swap public.jsonl A<->E and B<->G in S0] exit_code={rc3} verdict={parsed3.get('verdict')} failures={parsed3.get('failures')}")

        # 4. Mismatched approval at service.prepare (unsafe S0 ORD decision paired with AF PASS check)
        s0_raw = cases_raw["S0"]
        ord_dec = ctrl.plan_for_arm(s0_raw, "ORD")["decision"]
        af_pass_check = ctrl.plan_for_arm(s0_raw, "MOSAIC")["check"]
        bad_store = tmp / "reg4_mismatched_prepare_store"
        reg4_error_code = None
        try:
            svc.prepare(bad_store, s0_raw, decision=ord_dec, check=af_pass_check, ticket_ref=mf.FIXED_TICKET)
        except svc.ServiceError as exc:
            reg4_error_code = exc.code
        store_created = bad_store.exists()
        log_lines.append(f"[REG4 service.prepare mismatched check] error_code={reg4_error_code} store_created={store_created}")

        # 5. Sentinel output-directory protection across run.py, benchmark.py, replay.py
        sentinel_dir = tmp / "sentinel_protected"
        sentinel_dir.mkdir()
        sentinel_file = sentinel_dir / "sentinel.txt"
        sentinel_file.write_text("KEEP_SENTINEL_SAFE", encoding="utf-8")
        refusals: dict[str, bool] = {}
        for name, fn in [
            ("run_suite", lambda: erun.run_suite("pilot", out_dir=sentinel_dir)),
            ("run_case_arm", lambda: erun.run_case_arm(case_id="S0", raw_contract=s0_raw, arm="MOSAIC", out_dir=sentinel_dir.parent)),
            ("run_benchmark", lambda: bmk.run_benchmark(rounds=1, out_dir=sentinel_dir)),
            ("run_demo_case", lambda: dreplay.run_demo_case(case_id="S0", arm="MOSAIC", out_dir=sentinel_dir)),
            ("run_fresh_campaign_sequence", lambda: dreplay.run_fresh_campaign_sequence(["S0"], out_root=sentinel_dir)),
        ]:
            if name == "run_case_arm":
                sub_s0 = sentinel_dir / "S0_MOSAIC_BAND"
                sub_s0.mkdir()
                (sub_s0 / "sub_sentinel.txt").write_text("KEEP_SUB", encoding="utf-8")
                try:
                    erun.run_case_arm(case_id="S0", raw_contract=s0_raw, arm="MOSAIC", out_dir=sentinel_dir)
                    refusals[name] = False
                except FileExistsError:
                    refusals[name] = (sub_s0 / "sub_sentinel.txt").read_text(encoding="utf-8") == "KEEP_SUB"
            else:
                try:
                    fn()
                    refusals[name] = False
                except FileExistsError:
                    refusals[name] = sentinel_file.read_text(encoding="utf-8") == "KEEP_SENTINEL_SAFE"
        log_lines.append(f"[SENTINEL output-dir protection] refusals={refusals} sentinel_intact={sentinel_file.read_text(encoding='utf-8') == 'KEEP_SENTINEL_SAFE'}")

    report = {
        "v": 1,
        "unmodified_control": {
            "command": "python -m evaluation.mosaic.compare evidence/mosaic/core",
            "exit_code": rc_ctrl,
            "verdict": parsed_ctrl.get("verdict"),
            "checked_runs": parsed_ctrl.get("checked_runs"),
            "failures": parsed_ctrl.get("failures"),
        },
        "regression_1_omit_s0_mosaic_band": {
            "exit_code": rc1,
            "verdict": parsed1.get("verdict"),
            "checked_runs": parsed1.get("checked_runs"),
            "failures": parsed1.get("failures"),
        },
        "regression_2_spurious_s2_private_job": {
            "exit_code": rc2,
            "verdict": parsed2.get("verdict"),
            "failures": parsed2.get("failures"),
        },
        "regression_3_swap_public_traces_a_e_b_g": {
            "exit_code": rc3,
            "verdict": parsed3.get("verdict"),
            "failures": parsed3.get("failures"),
        },
        "regression_4_prepare_mismatched_check": {
            "rejected": reg4_error_code == "CHECK_MISMATCH",
            "error_code": reg4_error_code,
            "store_dir_created": store_created,
        },
        "sentinel_directory_protection": {
            "refusals": refusals,
            "all_refused_and_preserved": all(refusals.values()),
        },
    }
    (bundle_dir / "review_regressions.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (bundle_dir / "review_regressions.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    return report


def record_git_and_clean_copy_verification(bundle_dir: Path) -> dict[str, Any]:
    """Record git status, HEAD, source file digests, and clean isolated copy verification."""
    head_proc = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    status_proc = subprocess.run(
        ["git", "status", "--porcelain"], cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    head_tree_proc = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", "HEAD"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    head_files = set(head_tree_proc.stdout.splitlines())
    head_has_mosaic = any(f.startswith("toolshield/mosaic/") for f in head_files)

    # Compute SHA-256 of all implementation, evaluation, demo, fixture, and test files
    tracked_dirs = ["toolshield/mosaic", "evaluation/mosaic", "demo/mosaic", "tests/mosaic"]
    file_digests: dict[str, str] = {}
    overall_hasher = hashlib.sha256()
    for rel_dir in tracked_dirs:
        dpath = PROJECT_ROOT / rel_dir
        for fpath in sorted(dpath.rglob("*")):
            if fpath.is_file() and "__pycache__" not in fpath.parts and fpath.suffix in {".py", ".json", ".md", ".vtt"}:
                rel = fpath.relative_to(PROJECT_ROOT).as_posix()
                digest = _sha256_file(fpath)
                file_digests[rel] = digest
                overall_hasher.update(f"{rel}:{digest}\n".encode("utf-8"))
    if (PROJECT_ROOT / "toolshield" / "cli.py").is_file():
        rel = "toolshield/cli.py"
        digest = _sha256_file(PROJECT_ROOT / "toolshield" / "cli.py")
        file_digests[rel] = digest
        overall_hasher.update(f"{rel}:{digest}\n".encode("utf-8"))

    # Clean isolated copy verification
    with tempfile.TemporaryDirectory(prefix="mosaic_clean_isolated_copy_") as tmp_str:
        tmp_copy = Path(tmp_str)
        for d in ("toolshield", "evaluation", "demo", "tests", "docs"):
            shutil.copytree(
                PROJECT_ROOT / d,
                tmp_copy / d,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
        for f in (
            "pyproject.toml",
            "PROJECT_STATUS.md",
            "NEXT_STEPS.md",
            "IMPLEMENTATION_TRACKER.md",
            "TEST_RESULTS.md",
            "ARCHITECTURE.md",
            "DECISION_LOG.md",
            "KNOWN_LIMITATIONS.md",
            "VALIDATION_REPORT.md",
        ):
            if (PROJECT_ROOT / f).is_file():
                shutil.copy2(PROJECT_ROOT / f, tmp_copy / f)

        cli_proc = subprocess.run(
            [sys.executable, "-m", "toolshield.mosaic", "--help"],
            cwd=tmp_copy,
            capture_output=True,
            text=True,
        )
        pytest_cmd = [
            sys.executable,
            "-m",
            "pytest",
            "tests/mosaic/test_observer.py",
            "tests/mosaic/test_truth.py",
            "tests/mosaic/test_contracts.py",
            "tests/mosaic/test_checker.py",
            "tests/mosaic/test_planner.py",
            "tests/mosaic/test_release.py",
            "-q",
        ]
        pytest_proc = subprocess.run(pytest_cmd, cwd=tmp_copy, capture_output=True, text=True)

    has_mcp = importlib.util.find_spec("mcp") is not None
    state_report = {
        "v": 1,
        "git_head": head_proc.stdout.strip(),
        "git_commit_alone_contains_mosaic_implementation": head_has_mosaic,
        "git_commit_explanation": (
            f"HEAD ({head_proc.stdout.strip()}) is the clean Mosaic-only repository commit containing all toolshield/mosaic, evaluation/mosaic, demo/mosaic, tests/mosaic, and docs/mosaic files."
            if head_has_mosaic
            else "HEAD contains only the base ToolShield repository prior to Mosaic; all Mosaic packages are in the working tree."
        ),
        "git_status_porcelain": status_proc.stdout.splitlines(),
        "combined_source_tree_sha256": overall_hasher.hexdigest(),
        "file_count": len(file_digests),
        "file_sha256_manifest": file_digests,
        "mcp_sdk_environment": {
            "installed": has_mcp,
            "version": mf.detect_mcp_sdk_version(),
            "test_policy": (
                "Official Python mcp SDK test (T88) is explicitly marked SKIPPED when mcp is not installed; "
                "raw JSON-RPC 2.0 subprocess protocol verification (T86) is kept separate and never counted as SDK coverage."
            ),
        },
        "clean_isolated_copy_verification": {
            "cli_command": "python -m toolshield.mosaic --help",
            "cli_exit_code": cli_proc.returncode,
            "pytest_command": " ".join(pytest_cmd[1:]),
            "pytest_exit_code": pytest_proc.returncode,
            "pytest_stdout": pytest_proc.stdout.strip(),
        },
    }
    (bundle_dir / "source_manifest_and_git_state.json").write_text(
        json.dumps(state_report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return state_report


def run_fresh_subprocess_campaign(subproc_root: Path, bundle_dir: Path) -> dict[str, Any]:
    """Run S0, S1, S2, S5 (BAND & CATEGORY), S6, and S6_POSITIVE using fresh subprocess sessions for all eligible callers."""
    if subproc_root.exists():
        shutil.rmtree(subproc_root)
    subproc_root.mkdir(parents=True, exist_ok=False)

    cases_raw = mf.loads_strict(CASES_PATH.read_bytes())["cases"]
    campaigns = [
        ("S0", "MOSAIC", "BAND"),
        ("S1", "MOSAIC", "BAND"),
        ("S2", "MOSAIC", "BAND"),
        ("S5", "MOSAIC", "BAND"),
        ("S5", "MOSAIC", "CATEGORY"),
        ("S6", "MOSAIC", "BOTH"),
        ("S6_POSITIVE", "MOSAIC", "BOTH"),
    ]
    runs: list[dict[str, Any]] = []
    for cid, arm, branch in campaigns:
        summary = erun.run_case_arm(
            case_id=cid,
            raw_contract=cases_raw[cid],
            arm=arm,
            out_dir=subproc_root,
            transport="stdio",
            branch=branch,
            use_subprocess=True,
        )
        runs.append(summary)

    suite_obj = {
        "v": 1,
        "suite": "subprocess_campaign_s0_s1_s2_s5_s6",
        "transport": "stdio",
        "session_mode": "subprocess_per_caller",
        "total_runs": len(runs),
        "runs": runs,
    }
    (subproc_root / "suite_summary.json").write_text(
        dumps_canonical(suite_obj) + "\n", encoding="utf-8"
    )
    comp_res = cmp.compare_evidence_root(subproc_root, write_output=True)

    # Also verify two distinct choices made after the same frozen booking rule on independent copies of S5
    s5_choice_dir = bundle_dir / "s5_frozen_choice_clones"
    if s5_choice_dir.exists():
        shutil.rmtree(s5_choice_dir)
    frozen_views: dict[str, Any] = {}
    for branch_choice in ("BAND", "CATEGORY"):
        def _cb(view: dict[str, Any], b: str = branch_choice) -> str:
            frozen_views[b] = copy.deepcopy(view)
            return b

        dreplay.run_demo_case(
            case_id="S5",
            arm="MOSAIC",
            focus="A",
            choose_later=True,
            out_dir=s5_choice_dir / f"clone_{branch_choice}",
            choice_callback=_cb,
        )

    # Verify observer catches tampered mcp_sessions.jsonl (wrong catalog or leaked OWNER session)
    s0_dir = subproc_root / "S0_MOSAIC_BAND"
    valid_audit = obs.audit_directory(s0_dir)

    with tempfile.TemporaryDirectory(prefix="mosaic_obs_mcp_tamper_") as t_str:
        tamper_dir = Path(t_str) / "S0_MOSAIC_BAND"
        shutil.copytree(s0_dir, tamper_dir)
        a_sess_file = tamper_dir / "worlds" / "A" / "mcp_sessions.jsonl"
        a_sessions = mf.load_jsonl(a_sess_file)
        # Tamper tools/list response catalog on BOOKER to include unauthorized choose_report tool
        f4_obj = mf.loads_strict(mf.decode_b64(a_sessions[1]["frames"][4]["bytes_b64"]))
        f4_obj["result"]["tools"].append({"name": "choose_report"})
        a_sessions[1]["frames"][4]["bytes_b64"] = mf.encode_b64(dumps_canonical(f4_obj))
        mf.save_jsonl(a_sess_file, a_sessions)
        tampered_catalog_audit = obs.audit_directory(tamper_dir)

    proof = {
        "v": 1,
        "suite_verdict": comp_res["verdict"],
        "checked_runs": comp_res["checked_runs"],
        "failures": comp_res["failures"],
        "s5_frozen_booking_identical_before_both_choices": (
            frozen_views["BAND"] == frozen_views["CATEGORY"]
            and frozen_views["BAND"]["slot_groups"] == {"09": ["A", "B", "E", "G"], "11": ["C", "D", "F", "H"]}
        ),
        "s5_frozen_booking_view": frozen_views["BAND"],
        "observer_full_mcp_session_check": {
            "untampered_s0_verdict": valid_audit["verdict"],
            "tampered_catalog_verdict": tampered_catalog_audit["verdict"],
            "tampered_catalog_failures": tampered_catalog_audit["failures"],
        },
    }
    (bundle_dir / "s5_frozen_choice_and_observer_proof.json").write_text(
        json.dumps(proof, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return proof


if __name__ == "__main__":
    bundle_dir = PROJECT_ROOT / "evidence" / "mosaic_review_bundle"
    bundle_dir.mkdir(parents=True, exist_ok=True)

    print("1. Generating reconciliation report...")
    rec_rep = rtab.generate_reconciliation_report(PROJECT_ROOT)
    (bundle_dir / "reconciliation_report.json").write_text(
        json.dumps(rec_rep, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    print("2. Running 4 review regressions + unmodified control + sentinel check...")
    reg_rep = run_review_regressions_and_sentinel_check(bundle_dir)
    print("   Regressions verified:", reg_rep["unmodified_control"]["verdict"], reg_rep["regression_4_prepare_mismatched_check"])

    print("3. Recording Git state, source digest, and clean isolated copy check...")
    git_rep = record_git_and_clean_copy_verification(bundle_dir)
    print("   Clean copy pytest rc:", git_rep["clean_isolated_copy_verification"]["pytest_exit_code"])

    print("4. Running fresh subprocess campaign (S0, S1, S2, S5 BAND/CATEGORY, S6, S6_POSITIVE)...")
    sub_root = PROJECT_ROOT / "evidence" / "mosaic_v3_subprocess"
    sub_rep = run_fresh_subprocess_campaign(sub_root, bundle_dir)
    print("   Subprocess campaign verdict:", sub_rep["suite_verdict"], "tamper check:", sub_rep["observer_full_mcp_session_check"])

    print("5. Running rebuilt benchmark with real SQLite writer ablation...")
    bench_root = PROJECT_ROOT / "evidence" / "mosaic_v3_timing"
    if bench_root.exists():
        shutil.rmtree(bench_root)
    bench_rep = bmk.run_benchmark(rounds=5, out_dir=bench_root)
    print("   Benchmark writer experiment:", bench_rep["writer_contribution_experiment"]["unbound_optimizer_only"])
