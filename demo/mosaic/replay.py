"""Three-minute film driver and fresh-case campaign runner for ToolShield Mosaic (W31, W33, §12, T67, T69, Milestone 3).

Executes real isolated stores across all surviving worlds over stdio MCP, audits
raw captures with the standalone observer, verifies private truth separately,
extracts the public panel directly from captured READER/client responses (never
inferring public status from private truth), and supports genuine post-booking
branch selection on S5.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
from typing import Any, Callable

from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import inspect as insp
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import (
    Contract,
    dumps_canonical,
    enumerate_worlds,
    parse_contract,
)

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _portable_path_str(p: Path) -> str:
    resolved = p.resolve()
    proj_root = Path(__file__).resolve().parents[2]
    if resolved.is_relative_to(proj_root):
        return resolved.relative_to(proj_root).as_posix()
    return resolved.as_posix()


def _load_cases() -> dict[str, dict[str, Any]]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def _decode_public_capture_view(pub_jsonl_path: Path, transport: str) -> dict[str, Any]:
    """Build the public audience view exclusively from captured public wire records in public.jsonl (Milestone 3)."""
    records = mf.load_jsonl(pub_jsonl_path)
    decoded_replies: list[dict[str, Any]] = []
    final_board: list[dict[str, Any]] = []
    public_status = "OK"

    for rec in records:
        if rec.get("direction") != "response":
            continue
        raw_b = mf.decode_b64(rec.get("bytes_b64", ""))
        parsed = mf.loads_strict(raw_b, max_bytes=4096)
        if transport == "stdio" and "result" in parsed:
            bus = mf.loads_strict(parsed["result"]["content"][0]["text"], max_bytes=4096)
        else:
            bus = parsed
        ckpt = rec.get("checkpoint", "")
        role = rec.get("role", "")
        decoded_replies.append(
            {
                "checkpoint": ckpt,
                "role": role,
                "status": bus.get("status", "UNKNOWN"),
                "events": bus.get("events", []),
            }
        )
        if ckpt in {"book", "post"} and bus.get("status") in {"HELD", "DENIED", "UNAVAILABLE"}:
            public_status = bus["status"]
        if ckpt == "final_read":
            final_board = list(bus.get("events", []))

    return {
        "label": "PUBLIC_AUDIENCE_VIEW",
        "source": "captured_public_wire_responses",
        "status": public_status,
        "board_events": final_board,
        "client_replies": decoded_replies,
    }


def _execute_two_phase_either_choice_run(
    *,
    case_id: str,
    contract: Contract,
    arm: str,
    out_dir: Path,
    transport: str,
    chosen_branch: str,
    use_subprocess: bool,
    choice_callback: Callable[[dict[str, Any]], str] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Freeze booking across all worlds FIRST in EITHER mode, then apply post-booking choice, test conflicting choice denial, and settle."""
    worlds = enumerate_worlds(contract)
    arm_plan = ctrl.plan_for_arm(contract, arm, branch=chosen_branch)
    oracle_dec = pln.select(contract)
    oracle_chk = chk.verify(contract, oracle_dec)
    session_mode = "subprocess" if use_subprocess else "in_process"

    temp_stores_root = Path(tempfile.mkdtemp(prefix="mosaic_s5_live_stores_"))
    try:
        # Phase 1: Prepare, bind, and execute initial_read + BOOKER book_service + after_book_read across all worlds
        per_world_records: dict[str, list[dict[str, Any]]] = {}
        per_world_bindings: dict[str, dict[str, Any]] = {}
        booking_groups: dict[str, list[str]] = {}

        for w in worlds:
            w_store = temp_stores_root / w.id
            if arm in {"MOSAIC", "NATIVE"}:
                prep = svc.prepare(
                    w_store,
                    contract,
                    decision=arm_plan["decision"],
                    check=arm_plan["check"],
                    ticket_ref=mf.FIXED_TICKET,
                )
            else:
                prep = ctrl.prepare_evaluation_control_store(
                    w_store, contract, arm_plan, ticket_ref=mf.FIXED_TICKET
                )
            if prep["phase"] == "READY":
                svc.bind(
                    w_store,
                    {
                        "v": 1,
                        "ticket": mf.FIXED_TICKET,
                        "revision": contract.revision,
                        "actual": w.id,
                        "technician": "TECH1",
                    },
                )
            per_world_bindings[w.id] = prep["bindings"]
            recs: list[dict[str, Any]] = []

            for ord_num, role, method, ckpt in (
                (1, "READER", "read_board", "initial_read"),
                (2, "BOOKER", "book_service", "book"),
                (3, "READER", "read_board", "after_book_read"),
            ):
                rb = prep["bindings"][role]
                if transport == "stdio":
                    with stio.StdioRoleClient(w_store, rb, use_subprocess=use_subprocess) as client:
                        client.list_tools(req_id=1)
                        req_b, resp_b, pub_res = client.call_tool_raw(method, {}, req_id=1)
                    rc = client.last_exit_code
                else:
                    req_b, resp_b, rc = erun.hst.invoke_pilot_client(
                        w_store, rb, method, {}, use_subprocess=use_subprocess
                    )
                    pub_res = mf.loads_strict(resp_b)
                recs.append(
                    mf.make_capture_record(
                        ordinal=ord_num * 2 - 1,
                        role=role,
                        direction="request",
                        record_type="tool_request",
                        payload=req_b,
                        checkpoint=ckpt,
                    )
                )
                recs.append(
                    mf.make_capture_record(
                        ordinal=ord_num * 2,
                        role=role,
                        direction="response",
                        record_type="tool_response",
                        payload=resp_b,
                        exit_code=rc,
                        checkpoint=ckpt,
                    )
                )
                if ckpt == "after_book_read" and pub_res.get("events"):
                    b_slot = pub_res["events"][0].get("slot", "")
                    booking_groups.setdefault(b_slot, []).append(w.id)
            per_world_records[w.id] = recs

        # Booking is now frozen and committed before any branch choice is made!
        frozen_booking_view = {
            "stage": "BOOKED_FROZEN_BEFORE_CHOICE",
            "slot_groups": {s: sorted(m) for s, m in sorted(booking_groups.items())},
        }
        active_branch = chosen_branch
        if choice_callback is not None:
            picked = choice_callback(frozen_booking_view).strip().upper()
            if picked in {"BAND", "CATEGORY"}:
                active_branch = picked

        conflicting_branch = "BAND" if active_branch == "CATEGORY" else "CATEGORY"
        conflict_statuses: list[str] = []

        # Phase 2: Commit active_branch choice, test conflicting choice rejection, then run BILLER + DUE + READER
        for w in worlds:
            w_store = temp_stores_root / w.id
            recs = per_world_records[w.id]
            bindings = per_world_bindings[w.id]

            # Step 4: Owner choose_report
            req_choose = (
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "choose_report", "arguments": {}},
                }
                if transport == "stdio"
                else {"v": 1, "id": 1, "name": "choose_report", "arguments": {}}
            )
            pub_choose = svc.select_report(w_store, active_branch)
            resp_choose = stio._mcp_result_envelope(1, pub_choose) if transport == "stdio" else pub_choose
            recs.append(
                mf.make_capture_record(
                    ordinal=7,
                    role="OWNER",
                    direction="request",
                    record_type="tool_request",
                    payload=req_choose,
                    checkpoint="choose",
                )
            )
            recs.append(
                mf.make_capture_record(
                    ordinal=8,
                    role="OWNER",
                    direction="response",
                    record_type="tool_response",
                    payload=resp_choose,
                    checkpoint="choose",
                )
            )

            # Attempt conflicting choice and record rejection
            conflict_res = svc.select_report(w_store, conflicting_branch)
            conflict_statuses.append(conflict_res["status"])

            # Remaining steps 5..9 (keep DUE on trusted service channel, observed via READER)
            for ord_num, role, method, ckpt in (
                (5, "READER", "read_board", "after_choose_read"),
                (6, "BILLER", "post_required_report", "post"),
                (7, "READER", "read_board", "after_post_read"),
                (8, "DUE", "advance_due", "due_sweep"),
                (9, "READER", "read_board", "final_read"),
            ):
                if role == "DUE" and method == "advance_due":
                    req_due = (
                        {
                            "jsonrpc": "2.0",
                            "id": 1,
                            "method": "tools/call",
                            "params": {"name": method, "arguments": {}},
                        }
                        if transport == "stdio"
                        else {"v": 1, "id": 1, "name": method, "arguments": {}}
                    )
                    pub_due = svc.advance_due(w_store)
                    resp_due = stio._mcp_result_envelope(1, pub_due) if transport == "stdio" else pub_due
                    recs.append(
                        mf.make_capture_record(
                            ordinal=ord_num * 2 - 1,
                            role=role,
                            direction="request",
                            record_type="tool_request",
                            payload=req_due,
                            checkpoint=ckpt,
                        )
                    )
                    recs.append(
                        mf.make_capture_record(
                            ordinal=ord_num * 2,
                            role=role,
                            direction="response",
                            record_type="tool_response",
                            payload=resp_due,
                            checkpoint=ckpt,
                        )
                    )
                    continue

                rb = bindings[role]
                if transport == "stdio":
                    with stio.StdioRoleClient(w_store, rb, use_subprocess=use_subprocess) as client:
                        if role in {"BOOKER", "BILLER", "READER"}:
                            client.list_tools(req_id=1)
                        req_b, resp_b, _ = client.call_tool_raw(method, {}, req_id=1)
                    rc = client.last_exit_code
                else:
                    req_b, resp_b, rc = erun.hst.invoke_pilot_client(
                        w_store, rb, method, {}, use_subprocess=use_subprocess
                    )
                recs.append(
                    mf.make_capture_record(
                        ordinal=ord_num * 2 - 1,
                        role=role,
                        direction="request",
                        record_type="tool_request",
                        payload=req_b,
                        checkpoint=ckpt,
                    )
                )
                recs.append(
                    mf.make_capture_record(
                        ordinal=ord_num * 2,
                        role=role,
                        direction="response",
                        record_type="tool_response",
                        payload=resp_b,
                        exit_code=rc,
                        checkpoint=ckpt,
                    )
                )

            recs.append(
                mf.make_capture_record(
                    ordinal=19,
                    role="SYSTEM",
                    direction="marker",
                    record_type="termination",
                    payload=None,
                    marker="END",
                    checkpoint="complete",
                )
            )

        # Write evidence package to case_out
        manifest = mf.build_manifest(
            campaign="demo",
            scenario=case_id,
            arm=arm,
            contract=contract.to_dict(),
            transport=transport,
            branch=active_branch,
            expected_worlds=[w.id for w in worlds],
            expected_policy=arm_plan["assignments"] if arm_plan["outcome"] == "READY" else None,
            session_mode=session_mode,
        )
        case_out = out_dir / f"{case_id}_{arm}_{active_branch}"
        if case_out.exists():
            raise FileExistsError(f"Refusing existing case output directory: {case_out}")
        case_out.mkdir(parents=True, exist_ok=False)
        (case_out / "manifest.json").write_text(dumps_canonical(manifest) + "\n", encoding="utf-8")
        (case_out / "decision.json").write_text(dumps_canonical(arm_plan["decision"]) + "\n", encoding="utf-8")
        (case_out / "oracle_check.json").write_text(dumps_canonical(oracle_chk) + "\n", encoding="utf-8")

        observed_runs: list[dict[str, Any]] = []
        truth_verdicts: dict[str, dict[str, Any]] = {}
        completed_worlds = 0

        for w in worlds:
            w_dir = case_out / "worlds" / w.id
            w_store = temp_stores_root / w.id
            settled = tr.read_settled_sqlite(w_store / "mosaic.sqlite3")
            recs = per_world_records[w.id]
            mf.save_jsonl(w_dir / "public.jsonl", recs)
            (w_dir / "truth.json").write_text(dumps_canonical(settled) + "\n", encoding="utf-8")
            observed_runs.append({"world": w.id, "records": recs})
            tv = tr.verify_truth(
                settled,
                contract=contract.to_dict(),
                expected_world=w.id,
                expected_slot=arm_plan["assignments"].get(w.id),
                expected_branch=active_branch,
                expect_held=(arm_plan["outcome"] != "READY"),
            )
            truth_verdicts[w.id] = tv
            if tv["completed"]:
                completed_worlds += 1

        replay_check = obs.audit(manifest, observed_runs)
        (case_out / "replay.json").write_text(dumps_canonical(replay_check) + "\n", encoding="utf-8")
        (case_out / "truth_summary.json").write_text(dumps_canonical(truth_verdicts) + "\n", encoding="utf-8")

        summary = {
            "v": 1,
            "case_id": case_id,
            "arm": arm,
            "branch": active_branch,
            "transport": transport,
            "session_mode": session_mode,
            "oracle_outcome": oracle_dec["outcome"],
            "arm_outcome": arm_plan["outcome"],
            "scheduled_worlds": len(worlds),
            "completed_worlds": completed_worlds,
            "replay_verdict": replay_check["verdict"],
            "minimum_group_size": replay_check.get("minimum", 0),
            "replay_failures": replay_check["failures"],
            "truth_all_valid": all(tv["verdict"] == "PASS" for tv in truth_verdicts.values()),
            "total_cost": arm_plan["decision"].get("plan", {}).get("total", 0),
            "worst_cost": arm_plan["decision"].get("plan", {}).get("worst", 0),
            "evidence_dir": f"{case_id}_{arm}_{active_branch}",
        }
        (case_out / "summary.json").write_text(dumps_canonical(summary) + "\n", encoding="utf-8")
        choice_audit = {
            "frozen_booking_before_choice": frozen_booking_view,
            "selected_branch": active_branch,
            "rejected_conflicting_branch": conflicting_branch,
            "conflicting_choice_denied_all_worlds": all(s == "DENIED" for s in conflict_statuses),
        }
        return summary, choice_audit
    finally:
        shutil.rmtree(temp_stores_root, ignore_errors=True)


def run_demo_case(
    *,
    case_id: str,
    arm: str = "MOSAIC",
    focus: str | None = None,
    compare_arm: str | None = None,
    choose_later: bool = False,
    chosen_branch: str = "CATEGORY",
    out_dir: Path | None = None,
    transport: str = "stdio",
    use_subprocess: bool = False,
    choice_callback: Callable[[dict[str, Any]], str] | None = None,
    raw_contract_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute one demonstration case on a fresh isolated evidence root and return separated views."""
    if out_dir is not None and Path(out_dir).exists():
        raise FileExistsError(f"Refusing existing demo output directory: {out_dir}")

    cases = _load_cases()
    if raw_contract_override is not None:
        raw_contract = copy.deepcopy(raw_contract_override)
    else:
        if case_id not in cases:
            raise ValueError(f"Unknown demo case: {case_id}")
        raw_contract = cases[case_id]
    contract = parse_contract(raw_contract)
    mode = contract.future.mode

    if mode == "NONE":
        branch = "NONE"
    elif mode == "BOTH":
        branch = "BOTH"
    elif mode == "EITHER":
        branch = chosen_branch if choose_later or chosen_branch in {"BAND", "CATEGORY"} else "BAND"
    else:
        branch = "BAND"

    base_out = (
        Path(out_dir).resolve()
        if out_dir is not None
        else Path(tempfile.mkdtemp(prefix=f"mosaic_demo_{case_id}_")) / "run"
    )
    base_out.mkdir(parents=True, exist_ok=False)

    choice_audit_info: dict[str, Any] | None = None
    if mode == "EITHER" and (choose_later or choice_callback is not None):
        summary, choice_audit_info = _execute_two_phase_either_choice_run(
            case_id=case_id,
            contract=contract,
            arm=arm,
            out_dir=base_out,
            transport=transport,
            chosen_branch=branch,
            use_subprocess=use_subprocess,
            choice_callback=choice_callback,
        )
        branch = summary["branch"]
    else:
        summary = erun.run_case_arm(
            case_id=case_id,
            raw_contract=contract,
            arm=arm,
            out_dir=base_out,
            transport=transport,
            branch=branch,
            campaign="demo",
            use_subprocess=use_subprocess,
        )

    case_dir = base_out / f"{case_id}_{arm}_{branch}"
    replay = mf.loads_strict((case_dir / "replay.json").read_bytes())
    decision = mf.loads_strict((case_dir / "decision.json").read_bytes())

    # Extract live unedited final groups at END directly from observer output
    final_groups = [
        {"prefix": g["prefix"], "members": g["members"], "size": g["size"]}
        for g in replay["groups"]
        if g["prefix"] and g["prefix"][-1] == "END"
    ]
    observed_classes = sorted("".join(g["members"]) for g in final_groups)

    # Public client view comes EXCLUSIVELY from captured public wire responses in public.jsonl (Milestone 3)
    target_world = focus if focus is not None else sorted(w.id for w in enumerate_worlds(contract))[0]
    pub_jsonl_file = case_dir / "worlds" / target_world / "public.jsonl"
    focus_public_view = _decode_public_capture_view(pub_jsonl_file, transport=transport)

    owner_private_view: dict[str, Any] = {
        "label": "OWNER_ONLY_PRIVATE_VIEW",
        "case_id": case_id,
        "revision": contract.revision,
        "decision_outcome": decision["outcome"],
        "examined": decision["examined"],
        "feasible": decision["feasible"],
        "truth_all_valid": summary["truth_all_valid"],
        "completed_worlds": summary["completed_worlds"],
        "scheduled_worlds": summary["scheduled_worlds"],
    }
    if "plan" in decision:
        owner_private_view["plan"] = decision["plan"]
    if "reason" in decision:
        owner_private_view["reason"] = decision["reason"]

    if focus is not None:
        w_truth_file = case_dir / "worlds" / focus / "truth.json"
        if w_truth_file.is_file():
            w_truth = mf.loads_strict(w_truth_file.read_bytes())
            owner_private_view["focus_private_job"] = w_truth["private_jobs"]
            owner_private_view["focus_accounting"] = w_truth["accounting"]
            owner_private_view["focus_receipts"] = w_truth["receipts"]

    # For S5 (EITHER), verify the alternate branch on separate isolated clones (§10, §12)
    other_branch_summary: dict[str, Any] | None = None
    if mode == "EITHER":
        alt_branch = "BAND" if branch == "CATEGORY" else "CATEGORY"
        alt_summary = erun.run_case_arm(
            case_id=case_id,
            raw_contract=contract,
            arm=arm,
            out_dir=base_out / "alternate_branch",
            transport=transport,
            branch=alt_branch,
            campaign="demo_alt",
            use_subprocess=use_subprocess,
        )
        alt_case_dir = base_out / "alternate_branch" / f"{case_id}_{arm}_{alt_branch}"
        alt_replay = mf.loads_strict((alt_case_dir / "replay.json").read_bytes())
        alt_final = [
            {"prefix": g["prefix"], "members": g["members"], "size": g["size"]}
            for g in alt_replay["groups"]
            if g["prefix"] and g["prefix"][-1] == "END"
        ]
        other_branch_summary = {
            "branch": alt_branch,
            "verdict": alt_replay["verdict"],
            "minimum": alt_replay.get("minimum", 0),
            "completed_worlds": alt_summary["completed_worlds"],
            "observed_classes": sorted("".join(g["members"]) for g in alt_final),
            "final_groups": alt_final,
        }

    # Optional comparison arm (e.g., --compare FIXED on S1)
    comparison_result: dict[str, Any] | None = None
    if compare_arm is not None:
        comp_sum = erun.run_case_arm(
            case_id=case_id,
            raw_contract=contract,
            arm=compare_arm,
            out_dir=base_out / f"compare_{compare_arm}",
            transport=transport,
            branch=branch,
            campaign="demo_compare",
            use_subprocess=use_subprocess,
        )
        comparison_result = {
            "arm": compare_arm,
            "outcome": comp_sum["arm_outcome"],
            "completed_worlds": comp_sum["completed_worlds"],
            "replay_verdict": comp_sum["replay_verdict"],
            "minimum_group_size": comp_sum["minimum_group_size"],
            "total_cost": comp_sum["total_cost"],
        }

    if decision["outcome"] == "INFEASIBLE" and (case_id == "S2" or raw_contract_override is not None):
        owner_private_view["minimal_repairs"] = insp.find_minimal_repairs(contract)

    result: dict[str, Any] = {
        "v": 1,
        "case_id": case_id,
        "arm": arm,
        "branch": branch,
        "transport": transport,
        "session_mode": "subprocess" if use_subprocess else "in_process",
        "public_roster_summary": {
            "k": contract.k,
            "known_prior": contract.audience.known,
            "mode": mode,
            "world_count": summary["scheduled_worlds"],
        },
        "public_audience_view": focus_public_view,
        "independent_evaluator_view": {
            "label": "INDEPENDENT_OBSERVER_VIEW",
            "replay_verdict": replay["verdict"],
            "minimum_group_size": replay.get("minimum", 0),
            "failures": replay["failures"],
            "observed_classes": observed_classes,
            "final_groups": final_groups,
            "evidence_dir": _portable_path_str(case_dir),
        },
        "owner_private_view": owner_private_view,
    }
    if choice_audit_info is not None:
        result["post_booking_choice_audit"] = choice_audit_info
    if other_branch_summary is not None:
        result["alternate_branch_evidence"] = other_branch_summary
    if comparison_result is not None:
        result["comparison_arm"] = comparison_result
    return result


def run_fresh_campaign_sequence(
    case_ids: list[str],
    *,
    out_root: Path,
    transport: str = "stdio",
    use_subprocess: bool = False,
) -> dict[str, Any]:
    """MB04 (W31, T67): Run fresh public scenarios (e.g. S0 -> S1 -> S2) in isolated subdirectories without mutating old history."""
    out_root = Path(out_root).resolve()
    if out_root.exists():
        raise FileExistsError(f"Refusing existing campaign output root: {out_root}")
    out_root.mkdir(parents=True, exist_ok=False)
    campaigns: list[dict[str, Any]] = []
    history_snapshots: dict[str, str] = {}

    for idx, cid in enumerate(case_ids, start=1):
        sub_out = out_root / f"campaign_{idx:02d}_{cid}"
        res = run_demo_case(
            case_id=cid,
            arm="MOSAIC",
            focus="A",
            compare_arm="FIXED" if cid == "S1" else None,
            out_dir=sub_out,
            transport=transport,
            use_subprocess=use_subprocess,
        )
        (sub_out / "demo_result.json").write_text(dumps_canonical(res) + "\n", encoding="utf-8")
        for prev_cid, prev_digest in history_snapshots.items():
            prev_file = out_root / prev_cid / "demo_result.json"
            curr_digest = mf.sha256_canonical(mf.loads_strict(prev_file.read_bytes()))
            if curr_digest != prev_digest:
                raise RuntimeError(f"Campaign history mutated for {prev_cid}")
        history_snapshots[f"campaign_{idx:02d}_{cid}"] = mf.sha256_canonical(res)
        campaigns.append(res)

    return {
        "v": 1,
        "sequence": case_ids,
        "isolated_stores_verified": True,
        "campaigns": campaigns,
    }


def format_three_panel_view(res: dict[str, Any]) -> str:
    """Format the 3-region terminal display required by §12 (Public Roster | Client Board | Independent Evaluator & Private Owner View)."""
    pub_roster = res["public_roster_summary"]
    pub_view = res["public_audience_view"]
    eval_view = res["independent_evaluator_view"]
    priv_view = res["owner_private_view"]

    lines = [
        "=" * 88,
        f"TOOLSHIELD MOSAIC — CASE: {res['case_id']} | ARM: {res['arm']} | BRANCH: {res['branch']} | TRANSPORT: {res['transport']} ({res.get('session_mode', 'in_process')})",
        "=" * 88,
        "[1. LEFT PANEL — PUBLIC ROSTER & CONTRACT PARAMETERS]",
        f"  Known Prior Cohort : {pub_roster['known_prior']} ({pub_roster['world_count']} worlds)",
        f"  Anonymity Floor k  : {pub_roster['k']}",
        f"  Future Obligation  : {pub_roster['mode']}",
        "-" * 88,
        "[2. CENTER PANEL — PUBLIC AUDIENCE VIEW (CAPTURED READER & CLIENT REPLIES)]",
        f"  Label              : {pub_view['label']} (source={pub_view.get('source', 'captured')})",
        f"  Public Status      : {pub_view['status']}",
        f"  Ordered Board      : {dumps_canonical(pub_view['board_events'])}",
        "-" * 88,
        "[3. RIGHT PANEL — INDEPENDENT OBSERVER & OWNER-ONLY PRIVATE VIEW]",
        f"  Observer Label     : {eval_view['label']}",
        f"  Replay Verdict     : {eval_view['replay_verdict']} (min group size = {eval_view['minimum_group_size']})",
        f"  Observed Classes   : {eval_view.get('observed_classes', [])}",
        f"  Replay Failures    : {eval_view['failures']}",
        "  Observed Final Groups:",
    ]
    for g in eval_view["final_groups"]:
        lines.append(
            f"    - size={g['size']} members={g['members']} prefix={g['prefix'][-2] if len(g['prefix']) >= 2 else g['prefix']}"
        )
    lines.extend(
        [
            f"  Owner Private Label: {priv_view['label']}",
            f"  Decision Outcome   : {priv_view['decision_outcome']} (examined={priv_view['examined']}, feasible={priv_view['feasible']})",
            f"  Completed Work     : {priv_view['completed_worlds']}/{priv_view['scheduled_worlds']} (truth_all_valid={priv_view['truth_all_valid']})",
        ]
    )
    if "post_booking_choice_audit" in res:
        lines.append(f"  Post-Booking Choice: {dumps_canonical(res['post_booking_choice_audit'])}")
    if "plan" in priv_view:
        sw = [a for a in priv_view["plan"]["assignments"]]
        lines.append(
            f"  Frozen Plan Cost   : total={priv_view['plan']['total']}, worst={priv_view['plan']['worst']} assignments={dumps_canonical(sw)}"
        )
    if "focus_private_job" in priv_view:
        lines.append(f"  Focus Private Job  : {dumps_canonical(priv_view['focus_private_job'])}")
    if "comparison_arm" in res:
        lines.append(f"  Comparison Arm     : {dumps_canonical(res['comparison_arm'])}")
    if "alternate_branch_evidence" in res:
        lines.append(f"  Alternate Branch   : {dumps_canonical(res['alternate_branch_evidence'])}")
    if "minimal_repairs" in priv_view:
        lines.append(
            f"  Minimal Repairs    : {dumps_canonical(priv_view['minimal_repairs']['minimal_restorations'])}"
        )
    lines.append("=" * 88)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ToolShield Mosaic demonstration driver")
    parser.add_argument("--case", default="S0", help="Fixture case ID (S0..S8)")
    parser.add_argument("--arm", default="MOSAIC", help="Arm name (ORD, SEQ, FIXED, NATIVE, MOSAIC)")
    parser.add_argument("--focus", default=None, help="Optional world ID to display (e.g. A)")
    parser.add_argument("--compare", default=None, help="Optional comparison arm (e.g. FIXED)")
    parser.add_argument("--choose-later", action="store_true", help="Enable post-booking branch choice for S5")
    parser.add_argument("--choose", default="CATEGORY", choices=["BAND", "CATEGORY"], help="Branch choice for S5")
    parser.add_argument("--sequence", nargs="*", default=None, help="Run a sequence of fresh campaigns (e.g. S0 S1 S2)")
    parser.add_argument("--out", default=None, help="Optional evidence output directory (must not exist)")
    parser.add_argument("--subprocess", action="store_true", help="Run every caller session in an OS subprocess")
    parser.add_argument("--pretty", action="store_true", help="Display formatted 3-panel view instead of raw canonical JSON")
    parser.add_argument("--interactive", action="store_true", help="Pause for Enter and prompt for S5 branch after booking")
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])

    out_path = Path(ns.out).resolve() if ns.out else None
    if ns.sequence:
        target_root = out_path or (Path(tempfile.mkdtemp(prefix="mosaic_seq_")) / "campaigns")
        seq_res = run_fresh_campaign_sequence(
            ns.sequence, out_root=target_root, use_subprocess=ns.subprocess
        )
        print(dumps_canonical(seq_res))
        return 0

    def _interactive_chooser(booking_view: dict[str, Any]) -> str:
        print(f"[Mosaic S5 Booking Frozen] Slot groups: {dumps_canonical(booking_view['slot_groups'])}", file=sys.stderr)
        ans = input(f"Select post-booking report branch [BAND/CATEGORY] (default {ns.choose}): ").strip().upper()
        return ans if ans in {"BAND", "CATEGORY"} else ns.choose

    res = run_demo_case(
        case_id=ns.case,
        arm=ns.arm,
        focus=ns.focus,
        compare_arm=ns.compare,
        choose_later=ns.choose_later,
        chosen_branch=ns.choose,
        out_dir=out_path,
        use_subprocess=ns.subprocess,
        choice_callback=_interactive_chooser if ns.interactive else None,
    )
    if ns.pretty:
        print(format_three_panel_view(res))
    else:
        print(dumps_canonical(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
