"""Comparator for Mosaic evaluation evidence roots (W14, W21, W24, T28, T55, T58, Milestone 1)."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
from typing import Any

from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic.contracts import parse_contract

CASES_PATH = Path(__file__).resolve().parent / "fixtures" / "cases.json"


def _load_expected_contracts() -> dict[str, dict[str, Any]]:
    base = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    heldout = gen.build_heldout_cases()
    return {**base, **heldout}


def _independent_oracle_decision(raw_contract: dict[str, Any]) -> dict[str, Any]:
    """Compute independent oracle outcome and optimal plan directly via cell partitioning + checker.verify (never calling planner.select)."""
    known_prior = raw_contract["audience"]["known"]
    k = int(raw_contract["k"])
    mode = raw_contract["future"]["mode"]
    rev = int(raw_contract["revision"])
    rows = sorted(
        [r for r in raw_contract["rows"] if r["prior"] == known_prior],
        key=lambda r: r["id"],
    )
    branches = (
        ["BAND"]
        if mode == "BAND"
        else (["NONE"] if mode == "NONE" else (["BAND", "CATEGORY"] if mode == "EITHER" else ["BOTH"]))
    )
    if len(rows) < k:
        dec = {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "INFEASIBLE",
            "reason": {
                "code": "PRIOR",
                "examined": 0,
                "witness": {
                    "branch": branches[0],
                    "prefix": [known_prior],
                    "members": [r["id"] for r in rows],
                    "size": len(rows),
                    "tried": [],
                },
            },
        }
        ver = chk.verify(raw_contract, dec)
        assert ver["verdict"] == "PASS"
        return dec

    dimensions = {
        "BAND": [("band",)],
        "NONE": [()],
        "EITHER": [("band",), ("category",)],
        "BOTH": [("band", "category")],
    }[mode]

    option_lists = [sorted(r["options"], key=lambda o: o["slot"]) for r in rows]
    valid: list[tuple[tuple[int, int, tuple[str, ...]], dict[str, Any]]] = []
    examined = 0
    for opts in product(*option_lists):
        examined += 1
        slot_counts = Counter(o["slot"] for o in opts)
        if min(slot_counts.values()) < k:
            continue
        cells = [
            Counter((o["slot"], *(r[d] for d in fields)) for o, r in zip(opts, rows))
            for fields in dimensions
        ]
        if min(min(b.values()) for b in cells) >= k:
            penalties = [int(o["cost"]) for o in opts]
            total_c = sum(penalties)
            worst_c = max(penalties)
            slot_vec = tuple(o["slot"] for o in opts)
            plan = {
                "v": 1,
                "revision": rev,
                "assignments": [{"id": r["id"], "slot": o["slot"]} for r, o in zip(rows, opts)],
                "total": total_c,
                "worst": worst_c,
                "branches": list(branches),
            }
            valid.append(((total_c, worst_c, slot_vec), plan))

    valid.sort(key=lambda item: item[0])
    if valid:
        dec = {
            "v": 1,
            "examined": examined,
            "feasible": len(valid),
            "outcome": "READY",
            "plan": valid[0][1],
        }
    else:
        dec = {
            "v": 1,
            "examined": examined,
            "feasible": 0,
            "outcome": "INFEASIBLE",
            "reason": {"code": "NO_POLICY", "examined": examined},
        }
    ver = chk.verify(raw_contract, dec)
    assert ver["verdict"] == "PASS"
    return dec


RELEASE_SUBPROCESS_V1_ROSTER: list[tuple[str, str, str]] = [
    ("S0", "MOSAIC", "BAND"),
    ("S1", "MOSAIC", "BAND"),
    ("S2", "MOSAIC", "BAND"),
    ("S5", "MOSAIC", "BAND"),
    ("S5", "MOSAIC", "CATEGORY"),
    ("S6", "MOSAIC", "BOTH"),
    ("S6_POSITIVE", "MOSAIC", "BOTH"),
]


def _pinned_stratified_generated_roster_and_contracts(
    named: dict[str, dict[str, Any]],
) -> tuple[list[tuple[str, str, str]], list[str], dict[str, dict[str, Any]]]:
    """Deterministically compute the 15-case (30-run) stratified generated sample independently of generated_manifest.json."""
    gen_band = gen.generate_suite(base_seed=270100, mode="BAND", include_stress_n12=True)
    gen_either = gen.generate_suite(base_seed=270100, mode="EITHER", include_stress_n12=True)
    gen_both = gen.generate_suite(base_seed=270100, mode="BOTH", include_stress_n12=True)
    gen_none = gen.generate_suite(base_seed=270100, mode="NONE", include_stress_n12=False)

    all_gen: dict[str, dict[str, Any]] = {}
    for suite_list in (gen_band, gen_either, gen_both, gen_none):
        for it in suite_list:
            all_gen[it["case_id"]] = it["contract"]

    sampled_items: list[dict[str, Any]] = []
    seen_case_ids: set[str] = set()
    for n_val in (4, 6, 8, 10, 12):
        n_band = [it for it in gen_band if it["n"] == n_val and not it.get("stress")]
        ready_it = next((it for it in n_band if it["expected_decision"]["outcome"] == "READY"), None)
        infeas_it = next((it for it in n_band if it["expected_decision"]["outcome"] == "INFEASIBLE"), None)
        for candidate in (ready_it, infeas_it):
            if candidate is not None and candidate["case_id"] not in seen_case_ids:
                sampled_items.append(candidate)
                seen_case_ids.add(candidate["case_id"])

    for extra_suite in (gen_either, gen_both, gen_none):
        r_it = next((it for it in extra_suite if it["expected_decision"]["outcome"] == "READY" and it["n"] in {6, 8}), None)
        i_it = next((it for it in extra_suite if it["expected_decision"]["outcome"] == "INFEASIBLE" and it["n"] in {6, 8}), None)
        for candidate in (r_it, i_it):
            if candidate is not None and candidate["case_id"] not in seen_case_ids:
                sampled_items.append(candidate)
                seen_case_ids.add(candidate["case_id"])

    stress_item = gen_band[-1]
    if stress_item["case_id"] not in seen_case_ids:
        sampled_items.append(stress_item)
        seen_case_ids.add(stress_item["case_id"])

    contracts = {**named, **all_gen}
    pinned_ids = [it["case_id"] for it in sampled_items]
    roster: list[tuple[str, str, str]] = []
    for cid in pinned_ids:
        c_obj = contracts[cid]
        mode = c_obj["future"]["mode"]
        br = "NONE" if mode == "NONE" else ("BOTH" if mode == "BOTH" else "BAND")
        for arm in ("NATIVE", "MOSAIC"):
            roster.append((cid, arm, br))
    return roster, pinned_ids, contracts


def _expected_suite_roster(
    suite_name: str,
    root: Path,
    *,
    profile: str | None = None,
    exploratory: bool = False,
) -> tuple[str, list[tuple[str, str, str]], dict[str, dict[str, Any]], list[str]]:
    """Return (resolved_profile, independent expected [(case_id, arm, branch), ...], contracts map, errors)."""
    named = _load_expected_contracts()
    errors: list[str] = []

    target_profile = profile or suite_name
    if target_profile in {"release", "release_subprocess", "release_subprocess_v1", "subprocess_campaign_s0_s1_s2_s5_s6"}:
        if suite_name not in {"subprocess_campaign_s0_s1_s2_s5_s6", "release_subprocess_v1", "release_subprocess"}:
            errors.append(f"PROFILE_SUITE_MISMATCH:release_subprocess_v1:{suite_name}")
        return "release_subprocess_v1", list(RELEASE_SUBPROCESS_V1_ROSTER), named, errors

    if target_profile == "pilot":
        if suite_name != "pilot":
            errors.append(f"PROFILE_SUITE_MISMATCH:pilot:{suite_name}")
        roster = [(cid, arm, "BAND") for cid in ("S0", "S1", "S2") for arm in ctrl.PILOT_ARMS]
        return "pilot", roster, named, errors

    if target_profile == "core":
        if suite_name != "core":
            errors.append(f"PROFILE_SUITE_MISMATCH:core:{suite_name}")
        roster = [
            (cid, arm, "NONE" if cid == "S4" else "BAND")
            for cid in ("S0", "S1", "S2", "S3", "S4", "S7", "S8")
            for arm in ctrl.ALL_ARMS
        ]
        return "core", roster, named, errors

    if target_profile == "choice":
        if suite_name != "choice":
            errors.append(f"PROFILE_SUITE_MISMATCH:choice:{suite_name}")
        roster = [
            ("S5", arm, br)
            for br in ("BAND", "CATEGORY")
            for arm in ("ORD", "FIXED", "NATIVE", "MOSAIC")
        ] + [
            (cid, arm, "BOTH")
            for cid in ("S6", "S6_POSITIVE")
            for arm in ("ORD", "NATIVE", "MOSAIC")
        ]
        return "choice", roster, named, errors

    if target_profile == "heldout":
        if suite_name != "heldout":
            errors.append(f"PROFILE_SUITE_MISMATCH:heldout:{suite_name}")
        roster = [
            (cid, arm, "BAND")
            for cid in ("H1", "H2", "H3", "H4", "H5")
            for arm in ("ORD", "FIXED", "NATIVE", "MOSAIC")
        ] + [
            ("H6", arm, br)
            for br in ("BAND", "CATEGORY")
            for arm in ("NATIVE", "MOSAIC")
        ]
        return "heldout", roster, named, errors

    if target_profile in {"generated", "generated_stratified_v2", "generated_legacy_v1"}:
        if suite_name != "generated":
            errors.append(f"PROFILE_SUITE_MISMATCH:{target_profile}:{suite_name}")
        gen_man_path = root / "generated_manifest.json"
        if not gen_man_path.is_file():
            return "generated_stratified_v2", [], named, ["MISSING_GENERATED_MANIFEST"]
        try:
            gen_man = mf.loads_strict(gen_man_path.read_bytes())
        except mf.ManifestError:
            return "generated_stratified_v2", [], named, ["INVALID_GENERATED_MANIFEST"]

        v2_roster, v2_ids, contracts = _pinned_stratified_generated_roster_and_contracts(named)
        legacy_ids = [f"EVAL_BAND_N04_{j:02d}" for j in range(10)]
        legacy_roster = [(cid, arm, "BAND") for cid in legacy_ids for arm in ("NATIVE", "MOSAIC")]

        is_legacy_v1 = (
            target_profile == "generated_legacy_v1"
            or (
                profile is None
                and "executed_case_ids" not in gen_man
                and (root / "EVAL_BAND_N04_01_MOSAIC_BAND").is_dir()
            )
        )
        if is_legacy_v1:
            if "executed_case_ids" in gen_man and gen_man.get("executed_case_ids") != legacy_ids:
                errors.append("GENERATED_MANIFEST_SAMPLE_MISMATCH")
            return "generated_legacy_v1", legacy_roster, contracts, errors

        if gen_man.get("executed_case_ids") != v2_ids:
            errors.append("GENERATED_MANIFEST_SAMPLE_MISMATCH")
        return "generated_stratified_v2", v2_roster, contracts, errors

    if not exploratory:
        # Never silently fall back to a weaker ad-hoc profile when exploratory=False!
        errors.append(f"UNTRUSTED_OR_RENAMED_SUITE_PROFILE:{target_profile}")
        # If any manifest on disk indicates subprocess campaign, still enforce release_subprocess_v1 roster
        for sub in sorted(root.iterdir()):
            if sub.is_dir() and (sub / "manifest.json").is_file():
                try:
                    m = mf.loads_strict((sub / "manifest.json").read_bytes())
                    if m.get("wrapper_constants", {}).get("session_mode") in {"subprocess", "subprocess_per_caller"}:
                        return "release_subprocess_v1", list(RELEASE_SUBPROCESS_V1_ROSTER), named, errors
                except Exception:
                    pass
        return "untrusted", list(RELEASE_SUBPROCESS_V1_ROSTER), named, errors

    # Explicit exploratory mode (--exploratory / exploratory=True): derive from subdirs on disk
    all_gen_fallback: dict[str, dict[str, Any]] = {}
    for mode in ("BAND", "EITHER", "BOTH", "NONE"):
        for it in gen.generate_suite(base_seed=260100, mode=mode, include_stress_n12=False):
            all_gen_fallback[it["case_id"]] = it["contract"]
        for it in gen.generate_suite(base_seed=270100, mode=mode, include_stress_n12=(mode != "NONE")):
            all_gen_fallback[it["case_id"]] = it["contract"]
    contracts = {**named, **all_gen_fallback}
    disk_roster: list[tuple[str, str, str]] = []
    for sub in sorted(root.iterdir()):
        if sub.is_dir() and (sub / "manifest.json").is_file():
            try:
                m = mf.loads_strict((sub / "manifest.json").read_bytes())
                disk_roster.append((str(m["scenario"]), str(m["arm"]), str(m["branch"])))
                if str(m["scenario"]) not in contracts and isinstance(m.get("contract"), dict):
                    contracts[str(m["scenario"])] = m["contract"]
            except Exception:
                errors.append(f"UNPARSEABLE_MANIFEST:{sub.name}")
    return "exploratory_untrusted", disk_roster, contracts, errors


def _expected_final_groups(
    raw_contract: dict[str, Any],
    assignments: dict[str, str],
    branch: str,
    *,
    expect_held: bool,
    withheld_slots: set[str],
) -> list[list[str]]:
    """Compute exact expected equivalence-class member lists at final checkpoint."""
    known = raw_contract["audience"]["known"]
    rows = sorted(
        [r for r in raw_contract["rows"] if r["prior"] == known],
        key=lambda r: r["id"],
    )
    if expect_held:
        return [[r["id"] for r in rows]]

    mode = raw_contract["future"]["mode"]
    buckets: dict[tuple[str, ...], list[str]] = {}
    for r in rows:
        wid = r["id"]
        slot = assignments[wid]
        if mode == "NONE" or slot in withheld_slots:
            key: tuple[str, ...] = (slot,)
        elif mode == "BAND" or (mode == "EITHER" and branch == "BAND"):
            key = (slot, "BAND", str(r["band"]))
        elif mode == "EITHER" and branch == "CATEGORY":
            key = (slot, "CATEGORY", str(r["category"]))
        elif mode == "BOTH":
            key = (slot, "BOTH", str(r["band"]), str(r["category"]))
        else:
            key = (slot,)
        buckets.setdefault(key, []).append(wid)
    return sorted(sorted(members) for members in buckets.values())


def compare_evidence_root(
    evidence_dir: str | Path,
    *,
    profile: str | None = None,
    exploratory: bool = False,
    write_output: bool | None = None,
) -> dict[str, Any]:
    """Independently audit all world captures, digests, rosters, and private truth files in evidence_dir."""
    root = Path(evidence_dir).resolve()
    suite_file = root / "suite_summary.json"
    if not suite_file.is_file():
        return {
            "v": 1,
            "verdict": "FAIL",
            "failures": ["MISSING_SUITE_SUMMARY"],
            "checked_runs": 0,
        }

    try:
        suite_data = mf.loads_strict(suite_file.read_bytes())
    except mf.ManifestError:
        return {
            "v": 1,
            "verdict": "FAIL",
            "failures": ["INVALID_SUITE_SUMMARY_JSON"],
            "checked_runs": 0,
        }

    if not isinstance(suite_data, dict):
        return {
            "v": 1,
            "verdict": "FAIL",
            "failures": ["INVALID_SUITE_SUMMARY_JSON"],
            "checked_runs": 0,
        }

    allowed_suite_keys = {"v", "suite", "transport", "session_mode", "profile", "total_runs", "runs"}
    extra_suite_keys = sorted(set(suite_data.keys()) - allowed_suite_keys)
    runs = suite_data.get("runs", [])
    if not isinstance(runs, list) or not runs:
        return {
            "v": 1,
            "verdict": "FAIL",
            "failures": ["EMPTY_SUITE_RUNS"],
            "checked_runs": 0,
        }

    suite_name = str(suite_data.get("suite", "unknown"))
    resolved_profile, expected_roster, expected_contracts, roster_errors = _expected_suite_roster(
        suite_name, root, profile=profile, exploratory=exploratory
    )
    failures: list[str] = list(roster_errors)
    if extra_suite_keys:
        failures.append(f"EXTRA_SUITE_SUMMARY_KEYS:{','.join(extra_suite_keys)}")
    if "total_runs" in suite_data and suite_data.get("total_runs") != len(expected_roster):
        failures.append(f"SUITE_TOTAL_RUNS_MISMATCH:{suite_data.get('total_runs')}!={len(expected_roster)}")

    # 1. Check summary runs vs expected roster (catches omitted or extra runs!)
    summary_by_key: dict[tuple[str, str, str], dict[str, Any]] = {}
    for r_meta in runs:
        if not isinstance(r_meta, dict):
            failures.append("INVALID_RUN_METADATA_ENTRY")
            continue
        key = (str(r_meta.get("case_id", "")), str(r_meta.get("arm", "")), str(r_meta.get("branch", "")))
        if key in summary_by_key:
            failures.append(f"DUPLICATE_SUMMARY_RUN:{key[0]}:{key[1]}:{key[2]}")
        summary_by_key[key] = r_meta

    expected_set = set(expected_roster)
    summary_set = set(summary_by_key.keys())

    for missing_key in sorted(expected_set - summary_set):
        failures.append(f"MISSING_EXPECTED_RUN:{missing_key[0]}:{missing_key[1]}:{missing_key[2]}")
    for extra_key in sorted(summary_set - expected_set):
        failures.append(f"EXTRA_SUMMARY_RUN:{extra_key[0]}:{extra_key[1]}:{extra_key[2]}")

    # Check subdirectories on disk under root
    expected_dir_names = {f"{c}_{a}_{b}" for (c, a, b) in expected_roster}
    actual_subdirs = {d.name for d in root.iterdir() if d.is_dir()}
    for missing_dir in sorted(expected_dir_names - actual_subdirs):
        failures.append(f"MISSING_RUN_DIRECTORY:{missing_dir}")
    for extra_dir in sorted(actual_subdirs - expected_dir_names):
        failures.append(f"EXTRA_RUN_DIRECTORY:{extra_dir}")

    run_reports: list[dict[str, Any]] = []

    for case_id, arm, branch in expected_roster:
        r_meta = summary_by_key.get((case_id, arm, branch), {})
        # Strictly resolve path under root ONLY (no absolute fallback from suite_summary.json!)
        case_dir = root / f"{case_id}_{arm}_{branch}"
        manifest_path = case_dir / "manifest.json"
        if not manifest_path.is_file():
            failures.append(f"MISSING_MANIFEST:{case_id}:{arm}:{branch}")
            continue

        try:
            manifest_obj = mf.loads_strict(manifest_path.read_bytes())
            mf.validate_manifest(manifest_obj)
        except mf.ManifestError as exc:
            failures.append(f"INVALID_MANIFEST:{case_id}:{arm}:{branch}:{exc}")
            continue

        if (
            manifest_obj.get("scenario") != case_id
            or manifest_obj.get("arm") != arm
            or manifest_obj.get("branch") != branch
        ):
            failures.append(f"MANIFEST_HEADER_MISMATCH:{case_id}:{arm}:{branch}")

        if resolved_profile == "release_subprocess_v1":
            wc = manifest_obj.get("wrapper_constants", {})
            if (
                manifest_obj.get("transport") != "stdio"
                or wc.get("session_mode") not in {"subprocess", "subprocess_per_caller"}
            ):
                failures.append(f"MANIFEST_SESSION_MODE_NOT_SUBPROCESS:{case_id}:{arm}:{branch}")

        # Verify contract against expected fixture contract and recompute digests
        contract_dict = manifest_obj["contract"]
        if case_id in expected_contracts:
            expected_c = parse_contract(expected_contracts[case_id]).to_dict()
            if parse_contract(contract_dict).to_dict() != expected_c:
                failures.append(f"CONTRACT_MISMATCH_WITH_FIXTURE:{case_id}:{arm}:{branch}")

        recomputed_contract_sha = mf.sha256_canonical(contract_dict)
        recomputed_stimuli_sha = mf.sha256_canonical(manifest_obj["stimuli"])
        digests = manifest_obj.get("input_digests", {})
        if (
            digests.get("contract_sha256") != recomputed_contract_sha
            or digests.get("stimuli_sha256") != recomputed_stimuli_sha
        ):
            failures.append(f"STALE_OR_MISMATCHED_DIGEST:{case_id}:{arm}:{branch}")

        mode = contract_dict["future"]["mode"]
        expected_stimuli = mf.default_stimuli_for_mode(mode)
        if manifest_obj["stimuli"] != expected_stimuli:
            failures.append(f"STIMULUS_SCHEDULE_MISMATCH:{case_id}:{arm}:{branch}")

        known_prior = contract_dict["audience"]["known"]
        expected_world_ids = sorted(
            r["id"] for r in contract_dict["rows"] if r["prior"] == known_prior
        )
        if sorted(manifest_obj["expected_worlds"]) != expected_world_ids:
            failures.append(f"EXPECTED_WORLDS_MISMATCH:{case_id}:{arm}:{branch}")

        # Compute independent oracle decision and arm plan without trusting suite_summary.json
        oracle_dec = _independent_oracle_decision(contract_dict)
        oracle_outcome = oracle_dec["outcome"]
        arm_spec = ctrl.plan_for_arm(contract_dict, arm, branch=branch)
        arm_outcome = arm_spec["outcome"]
        expected_assignments = arm_spec["assignments"]
        withheld_slots: set[str] = set(arm_spec.get("withhold_report_for_slots", set()))
        expect_held = arm_outcome != "READY"
        expect_seq_withheld = arm == "SEQ" and not expect_held and bool(withheld_slots)

        if not expect_held and manifest_obj.get("expected_policy") != expected_assignments:
            failures.append(f"MANIFEST_POLICY_MISMATCH:{case_id}:{arm}:{branch}")

        # Check world directories on disk
        worlds_root = case_dir / "worlds"
        disk_world_dirs = sorted(d.name for d in worlds_root.iterdir() if d.is_dir()) if worlds_root.is_dir() else []
        if disk_world_dirs != expected_world_ids:
            failures.append(
                f"MISSING_DENOMINATOR:{case_id}:{arm}:{branch}:{len(disk_world_dirs)}/{len(expected_world_ids)}"
            )

        # 2. Re-run standalone observer on raw world captures
        fresh_replay = obs.audit_directory(case_dir)
        expected_worlds = fresh_replay["expected"]
        observed_worlds = fresh_replay["observed"]
        complete_worlds = fresh_replay["complete"]

        if observed_worlds != expected_worlds:
            failures.append(
                f"MISSING_DENOMINATOR:{case_id}:{arm}:{branch}:{observed_worlds}/{expected_worlds}"
            )

        # Compare exact observed final equivalence-class member sets against expected groups
        expected_groups = _expected_final_groups(
            contract_dict,
            expected_assignments,
            branch,
            expect_held=expect_held,
            withheld_slots=withheld_slots,
        )
        observed_end_groups = sorted(
            sorted(g["members"])
            for g in fresh_replay["groups"]
            if g.get("prefix") and g["prefix"][-1] == "END"
        )
        if observed_worlds == expected_worlds and observed_end_groups != expected_groups:
            failures.append(f"GROUP_MEMBERSHIP_MISMATCH:{case_id}:{arm}:{branch}")

        # 3. Re-verify settled private truth files AND cross-join public.jsonl <-> truth.json per world
        reverified_completed_worlds = 0
        reverified_held_worlds = 0
        reverified_truth_all_valid = True
        transport = manifest_obj.get("transport", "cli")

        for wid in expected_world_ids:
            w_dir = worlds_root / wid
            t_file = w_dir / "truth.json"
            p_file = w_dir / "public.jsonl"
            if not t_file.is_file() or not p_file.is_file():
                reverified_truth_all_valid = False
                failures.append(f"MISSING_WORLD_FILES:{case_id}:{arm}:{branch}:{wid}")
                continue
            if resolved_profile == "release_subprocess_v1":
                s_file = w_dir / "mcp_sessions.jsonl"
                expected_sess_len = 7 if case_id == "S5" else 6
                if not s_file.is_file():
                    failures.append(f"MISSING_MCP_SESSIONS_FILE:{case_id}:{arm}:{branch}:{wid}")
                else:
                    try:
                        s_rows = mf.load_jsonl(s_file)
                        if (
                            len(s_rows) != expected_sess_len
                            or any(sr.get("session_mode") != "subprocess" or sr.get("exit_code") != 0 for sr in s_rows)
                        ):
                            failures.append(f"INVALID_SUBPROCESS_SESSIONS:{case_id}:{arm}:{branch}:{wid}")
                    except mf.ManifestError:
                        failures.append(f"CORRUPTED_MCP_SESSIONS_JSON:{case_id}:{arm}:{branch}:{wid}")
            try:
                settled_truth = mf.loads_strict(t_file.read_bytes())
                pub_records = mf.load_jsonl(p_file)
            except mf.ManifestError:
                reverified_truth_all_valid = False
                failures.append(f"CORRUPTED_WORLD_JSON:{case_id}:{arm}:{branch}:{wid}")
                continue

            expected_slot = expected_assignments.get(wid)

            if expect_seq_withheld and expected_slot in withheld_slots:
                # SEQ withheld bill: booking & job committed, ticket suspended at BOOKED, 0 accounting rows
                t_row = settled_truth.get("ticket", {})
                appts = settled_truth.get("appointments", [])
                jobs = settled_truth.get("private_jobs", [])
                accs = settled_truth.get("accounting", [])
                hist = settled_truth.get("history", [])
                seq_ok = (
                    t_row.get("phase") == "BOOKED"
                    and len(appts) == 1
                    and appts[0].get("private_actual") == wid
                    and appts[0].get("slot") == expected_slot
                    and len(jobs) == 1
                    and jobs[0].get("private_actual") == wid
                    and jobs[0].get("slot") == expected_slot
                    and len(accs) == 0
                    and len(hist) == 1
                    and hist[0].get("kind") == "BOOKED"
                    and hist[0].get("slot") == expected_slot
                )
                if not seq_ok:
                    reverified_truth_all_valid = False
                    failures.append(f"TRUTH_MISMATCH:{case_id}:{arm}:{branch}:{wid}:SEQ_STATE_INVALID")
            else:
                t_verdict = tr.verify_truth(
                    settled_truth,
                    contract=contract_dict,
                    expected_world=wid,
                    expected_slot=expected_slot,
                    expected_branch=branch,
                    expect_held=expect_held,
                )
                if t_verdict["verdict"] != "PASS":
                    reverified_truth_all_valid = False
                    failures.append(f"TRUTH_MISMATCH:{case_id}:{arm}:{branch}")
                    failures.append(
                        f"TRUTH_MISMATCH_DETAIL:{case_id}:{arm}:{branch}:{wid}:{t_verdict['mismatches']}"
                    )
                if t_verdict["completed"]:
                    reverified_completed_worlds += 1
                if t_verdict["held"]:
                    reverified_held_worlds += 1

            # Cross-join public.jsonl responses with settled_truth for this exact world wid
            for rec in pub_records:
                if rec.get("exit_code", 0) != 0:
                    failures.append(f"NONZERO_EXIT_CODE:{case_id}:{arm}:{branch}:{wid}")
                if rec.get("direction") == "response" and rec.get("checkpoint") == "final_read":
                    try:
                        raw_resp = mf.decode_b64(rec.get("bytes_b64", ""))
                        parsed_resp = mf.loads_strict(raw_resp, max_bytes=4096)
                        if transport == "stdio" and "result" in parsed_resp:
                            bus = mf.loads_strict(parsed_resp["result"]["content"][0]["text"], max_bytes=4096)
                        else:
                            bus = parsed_resp
                        if bus.get("status") != "OK" or bus.get("events") != settled_truth.get("history", []):
                            reverified_truth_all_valid = False
                            failures.append(f"PUBLIC_PRIVATE_HISTORY_MISMATCH:{case_id}:{arm}:{branch}:{wid}")
                    except Exception:
                        reverified_truth_all_valid = False
                        failures.append(f"PUBLIC_PRIVATE_HISTORY_MISMATCH:{case_id}:{arm}:{branch}:{wid}")

        # 4. Classify trial and enforce arm-specific expectations across all cases
        k_val = int(contract_dict["k"])
        expected_min = min(len(g) for g in expected_groups) if expected_groups else 0
        expected_total_cost = arm_spec["decision"].get("plan", {}).get("total", 0)
        expected_worst_cost = arm_spec["decision"].get("plan", {}).get("worst", 0)

        if len(expected_world_ids) < k_val:
            trial_class = "INHERITED_PRIOR_DEFICIT"
        elif expect_held:
            trial_class = "VALID_HOLD"
        elif expect_seq_withheld:
            trial_class = "WITHHELD_BILL_GUARD"
        elif expected_min < k_val:
            trial_class = "INTENTIONAL_BASELINE_LEAK"
        else:
            trial_class = "VALID_SAFE_COMPLETION"

        if not reverified_truth_all_valid:
            failures.append(f"INVALID_TRUTH_STATE:{case_id}:{arm}:{branch}")

        if trial_class == "INHERITED_PRIOR_DEFICIT":
            if "PRIOR_DEFICIT" not in fresh_replay["failures"] or fresh_replay["verdict"] != "FAIL":
                failures.append(f"MISSING_PRIOR_DEFICIT_FAILURE:{case_id}:{arm}:{branch}")
            if arm != "ORD" and reverified_completed_worlds != 0:
                failures.append(f"UNEXPECTED_WORK_ON_PRIOR_DEFICIT:{case_id}:{arm}:{branch}")
        elif trial_class == "VALID_HOLD":
            if fresh_replay["verdict"] != "PASS":
                failures.append(f"UNEXPECTED_REPLAY_FAIL_ON_HOLD:{case_id}:{arm}:{branch}:{fresh_replay['failures']}")
            if reverified_completed_worlds != 0 or reverified_held_worlds != expected_worlds:
                failures.append(f"UNEXPECTED_WORK_ON_HELD:{case_id}:{arm}:{branch}")
            if arm in {"MOSAIC", "NATIVE"} and oracle_outcome != "INFEASIBLE":
                failures.append(f"FALSE_REJECTION_OF_FEASIBLE:{case_id}:{arm}:{branch}")
        elif trial_class == "WITHHELD_BILL_GUARD":
            if fresh_replay["verdict"] != "PASS":
                failures.append(f"UNEXPECTED_REPLAY_FAIL_ON_SEQ:{case_id}:{arm}:{branch}")
            if reverified_completed_worlds != 0:
                failures.append(f"SEQ_UNEXPECTED_COMPLETION:{case_id}:{arm}:{branch}")
        elif trial_class == "INTENTIONAL_BASELINE_LEAK":
            if fresh_replay["verdict"] != "FAIL" or fresh_replay.get("minimum", k_val) >= k_val:
                failures.append(f"CONTROL_LEAK_NOT_DETECTED:{case_id}:{arm}:{branch}")
            if reverified_completed_worlds != expected_worlds:
                failures.append(f"INCOMPLETE_CONTROL_WORK:{case_id}:{arm}:{branch}")
        elif trial_class == "VALID_SAFE_COMPLETION":
            if fresh_replay["verdict"] != "PASS":
                failures.append(f"UNEXPECTED_REPLAY_FAIL:{case_id}:{arm}:{branch}:{fresh_replay['failures']}")
            if complete_worlds != expected_worlds or reverified_completed_worlds != expected_worlds:
                failures.append(f"INCOMPLETE_FEASIBLE_WORK:{case_id}:{arm}:{branch}")
            if fresh_replay.get("minimum", 0) < k_val:
                failures.append(f"BELOW_K_ON_SAFE_ARM:{case_id}:{arm}:{branch}")
            if arm in {"MOSAIC", "NATIVE"}:
                if oracle_outcome != "READY":
                    failures.append(f"FALSE_ACCEPTANCE_OF_INFEASIBLE:{case_id}:{arm}:{branch}")
                oracle_plan = oracle_dec["plan"]
                if (
                    expected_total_cost != oracle_plan["total"]
                    or expected_worst_cost != oracle_plan["worst"]
                ):
                    failures.append(f"SUBOPTIMAL_COST:{case_id}:{arm}:{branch}")

        # Verify summary metadata matches recomputed values if summary row was present
        if r_meta:
            if (
                r_meta.get("scheduled_worlds") != expected_worlds
                or r_meta.get("completed_worlds") != reverified_completed_worlds
                or r_meta.get("total_cost") != expected_total_cost
                or r_meta.get("worst_cost") != expected_worst_cost
            ):
                failures.append(f"SUMMARY_METADATA_MISMATCH:{case_id}:{arm}:{branch}")

        if (case_id, arm, branch) in summary_set and case_dir.is_dir():
            rep_entry: dict[str, Any] = {
                "case_id": case_id,
                "arm": arm,
                "branch": branch,
                "classification": trial_class,
                "expected_worlds": expected_worlds,
                "observed_worlds": observed_worlds,
                "complete_worlds": complete_worlds,
                "completed_work": reverified_completed_worlds,
                "held_worlds": reverified_held_worlds,
                "replay_verdict": fresh_replay["verdict"],
                "minimum": fresh_replay.get("minimum", 0),
                "total_cost": expected_total_cost,
                "worst_cost": expected_worst_cost,
            }
            run_reports.append(rep_entry)

    # Deduplicate failures preserving discovery order
    unique_failures: list[str] = []
    for f in failures:
        if f not in unique_failures:
            unique_failures.append(f)

    verdict = "PASS" if not unique_failures else "FAIL"
    out = {
        "v": 1,
        "suite": suite_name,
        "profile": resolved_profile,
        "verdict": verdict,
        "checked_runs": len(run_reports),
        "failures": unique_failures,
        "reports": run_reports,
    }
    comp_file = root / "comparison.json"
    if write_output is True or (write_output is None and not comp_file.exists()):
        comp_file.write_text(mf.dumps_canonical(out) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare and verify Mosaic evaluation outputs")
    parser.add_argument("evidence_dir", nargs="?", help="Path to evidence directory")
    parser.add_argument("--evidence-dir", dest="evidence_dir_flag", help="Path to evidence directory")
    parser.add_argument(
        "--profile",
        choices=[
            "pilot",
            "core",
            "choice",
            "heldout",
            "generated",
            "generated_stratified_v2",
            "generated_legacy_v1",
            "release_subprocess_v1",
        ],
        default=None,
        help="Bind verification to a specific trusted profile independent of suite_summary.json",
    )
    parser.add_argument(
        "--exploratory",
        action="store_true",
        help="Explicitly allow ad-hoc exploratory directory comparison without a fixed benchmark profile",
    )
    parser.add_argument("--write", action="store_true", help="Write comparison.json into evidence_dir")
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])

    target = ns.evidence_dir_flag or ns.evidence_dir
    if not target:
        parser.error("Must specify evidence_dir (positionally or via --evidence-dir)")

    res = compare_evidence_root(
        target,
        profile=ns.profile,
        exploratory=ns.exploratory,
        write_output=True if ns.write else None,
    )
    print(mf.dumps_canonical(res))
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
