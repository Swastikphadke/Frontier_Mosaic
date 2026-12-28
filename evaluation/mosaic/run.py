"""Evaluation runner for Mosaic suites (W12, W14, W20, W24, W28, §07, §09)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any

from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import host as hst
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import (
    Contract,
    dumps_canonical,
    enumerate_worlds,
    parse_contract,
)

CASES_PATH = Path(__file__).resolve().parent / "fixtures" / "cases.json"


def _load_named_cases() -> dict[str, dict[str, Any]]:
    base = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    heldout = gen.build_heldout_cases()
    return {**base, **heldout}


def execute_world_in_isolated_store(
    *,
    store_dir: Path,
    contract: Contract,
    arm_plan: dict[str, Any],
    world_id: str,
    transport: str = "cli",
    branch: str = "BAND",
    ticket: str = mf.FIXED_TICKET,
    use_subprocess: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Run one possible caller world against an isolated SQLite store and capture raw public records + private truth."""
    if store_dir.exists():
        raise FileExistsError(f"Refusing existing store directory: {store_dir}")

    mode = contract.future.mode
    stimuli = mf.default_stimuli_for_mode(mode)
    records: list[dict[str, Any]] = []
    mcp_session_logs: list[dict[str, Any]] = []

    if arm_plan["arm"] in {"MOSAIC", "NATIVE"}:
        # Use genuine production prepare() and bind() with mandatory independent checker verification
        prep = svc.prepare(
            store_dir,
            contract,
            decision=arm_plan["decision"],
            check=arm_plan["check"],
            ticket_ref=ticket,
        )
        bindings = prep["bindings"]
        if prep["phase"] == "READY":
            svc.bind(
                store_dir,
                {
                    "v": 1,
                    "ticket": ticket,
                    "revision": contract.revision,
                    "actual": world_id,
                    "technician": "TECH1",
                },
            )
    else:
        # Isolated synthetic evaluation writer for non-optimizing baseline controls (ORD, ELIG, SEQ, REJECT, FIXED)
        prep = ctrl.prepare_evaluation_control_store(
            store_dir,
            contract,
            arm_plan,
            ticket_ref=ticket,
        )
        bindings = prep["bindings"]
        if prep["phase"] == "READY":
            svc.bind(
                store_dir,
                {
                    "v": 1,
                    "ticket": ticket,
                    "revision": contract.revision,
                    "actual": world_id,
                    "technician": "TECH1",
                },
            )

    withheld_slots: set[str] = set(arm_plan.get("withhold_report_for_slots", set()))
    assigned_slot = arm_plan.get("assignments", {}).get(world_id)

    for stim in stimuli:
        ord_num = stim["ordinal"]
        role = stim["role"]
        method = stim["method"]
        ckpt = stim["checkpoint"]

        # SEQ arm: if report is withheld for this slot class, suspend before post/due so service returns common HELD
        if (
            arm_plan["arm"] == "SEQ"
            and assigned_slot in withheld_slots
            and method in {"post_required_band", "post_required_report", "advance_due"}
        ):
            with svc.MosaicStore(store_dir).immediate_transaction() as conn:
                conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (ticket,))

        if role == "OWNER" and method == "choose_report":
            req_payload = {"v": 1, "id": 1, "name": method, "arguments": {}}
            if transport == "stdio":
                req_payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": method, "arguments": {}},
                }
            records.append(
                mf.make_capture_record(
                    ordinal=ord_num * 2 - 1,
                    role=role,
                    direction="request",
                    record_type="tool_request",
                    payload=req_payload,
                    checkpoint=ckpt,
                )
            )
            pub_res = svc.select_report(store_dir, branch)
            resp_payload = (
                stio._mcp_result_envelope(1, pub_res) if transport == "stdio" else pub_res
            )
            records.append(
                mf.make_capture_record(
                    ordinal=ord_num * 2,
                    role=role,
                    direction="response",
                    record_type="tool_response",
                    payload=resp_payload,
                    checkpoint=ckpt,
                )
            )
            continue

        if role == "DUE" and method == "advance_due":
            req_payload_due = {"v": 1, "id": 1, "name": method, "arguments": {}}
            if transport == "stdio":
                req_payload_due = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": method, "arguments": {}},
                }
            records.append(
                mf.make_capture_record(
                    ordinal=ord_num * 2 - 1,
                    role=role,
                    direction="request",
                    record_type="tool_request",
                    payload=req_payload_due,
                    checkpoint=ckpt,
                )
            )
            pub_res_due = svc.advance_due(store_dir)
            resp_payload_due = (
                stio._mcp_result_envelope(1, pub_res_due) if transport == "stdio" else pub_res_due
            )
            records.append(
                mf.make_capture_record(
                    ordinal=ord_num * 2,
                    role=role,
                    direction="response",
                    record_type="tool_response",
                    payload=resp_payload_due,
                    checkpoint=ckpt,
                )
            )
            continue

        role_binding = bindings[role]
        if transport == "stdio":
            with stio.StdioRoleClient(
                store_dir, role_binding, use_subprocess=use_subprocess
            ) as client:
                if role in {"BOOKER", "BILLER", "READER"}:
                    client.list_tools(req_id=1)
                req_b, resp_b, _ = client.call_tool_raw(method, {}, req_id=1)
            exit_code = client.last_exit_code
            mcp_session_logs.append(
                {
                    "ordinal": ord_num,
                    "checkpoint": ckpt,
                    "role": role,
                    "session_mode": "subprocess" if use_subprocess else "in_process",
                    "exit_code": exit_code,
                    "frames": [
                        {"type": f["type"], "bytes_b64": mf.encode_b64(f["bytes"])}
                        for f in client.session_records
                    ],
                }
            )
        else:
            req_b, resp_b, exit_code = hst.invoke_pilot_client(
                store_dir,
                role_binding,
                method,
                {},
                use_subprocess=use_subprocess,
            )

        records.append(
            mf.make_capture_record(
                ordinal=ord_num * 2 - 1,
                role=role,
                direction="request",
                record_type="tool_request",
                payload=req_b,
                checkpoint=ckpt,
            )
        )
        records.append(
            mf.make_capture_record(
                ordinal=ord_num * 2,
                role=role,
                direction="response",
                record_type="tool_response",
                payload=resp_b,
                exit_code=exit_code,
                checkpoint=ckpt,
            )
        )

    records.append(
        mf.make_capture_record(
            ordinal=len(stimuli) * 2 + 1,
            role="SYSTEM",
            direction="marker",
            record_type="termination",
            payload=None,
            marker="END",
            checkpoint="complete",
        )
    )

    settled_truth = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    if mcp_session_logs:
        settled_truth["_mcp_session_logs"] = mcp_session_logs
    return records, settled_truth


def _portable_path_str(p: Path) -> str:
    resolved = p.resolve()
    proj_root = Path(__file__).resolve().parents[2]
    if resolved.is_relative_to(proj_root):
        return resolved.relative_to(proj_root).as_posix()
    return resolved.as_posix()


def run_case_arm(
    *,
    case_id: str,
    raw_contract: Contract | dict[str, Any],
    arm: str,
    out_dir: Path,
    transport: str = "cli",
    branch: str = "BAND",
    campaign: str = "eval",
    use_subprocess: bool = False,
) -> dict[str, Any]:
    """Run all surviving worlds for one (case_id, arm, branch) and write full evidence package."""
    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    worlds = enumerate_worlds(contract)
    arm_plan = ctrl.plan_for_arm(contract, arm, branch=branch)
    oracle_dec = pln.select(contract)
    oracle_chk = chk.verify(contract, oracle_dec)
    session_mode = "subprocess" if use_subprocess else "in_process"

    manifest = mf.build_manifest(
        campaign=campaign,
        scenario=case_id,
        arm=arm,
        contract=contract.to_dict(),
        transport=transport,
        branch=branch,
        expected_worlds=[w.id for w in worlds],
        expected_policy=arm_plan["assignments"] if arm_plan["outcome"] == "READY" else None,
        session_mode=session_mode,
    )

    case_out = out_dir / f"{case_id}_{arm}_{branch}"
    if case_out.exists():
        raise FileExistsError(f"Refusing existing case output directory: {case_out}")
    case_out.mkdir(parents=True, exist_ok=False)
    (case_out / "manifest.json").write_text(dumps_canonical(manifest) + "\n", encoding="utf-8")
    (case_out / "decision.json").write_text(
        dumps_canonical(arm_plan["decision"]) + "\n", encoding="utf-8"
    )
    (case_out / "oracle_check.json").write_text(
        dumps_canonical(oracle_chk) + "\n", encoding="utf-8"
    )

    observed_runs: list[dict[str, Any]] = []
    truth_verdicts: dict[str, dict[str, Any]] = {}
    completed_worlds = 0
    expect_held = arm_plan["outcome"] != "READY"
    stores_tmp = case_out / "_tmp_stores"

    try:
        for w in worlds:
            w_dir = case_out / "worlds" / w.id
            w_store = stores_tmp / w.id
            # When use_subprocess=True, every scheduled caller uses genuine independent subprocesses (Milestone 3)
            recs, settled = execute_world_in_isolated_store(
                store_dir=w_store,
                contract=contract,
                arm_plan=arm_plan,
                world_id=w.id,
                transport=transport,
                branch=branch,
                use_subprocess=use_subprocess,
            )
            mcp_logs = settled.pop("_mcp_session_logs", [])
            mf.save_jsonl(w_dir / "public.jsonl", recs)
            if mcp_logs:
                mf.save_jsonl(w_dir / "mcp_sessions.jsonl", mcp_logs)
            (w_dir / "truth.json").write_text(dumps_canonical(settled) + "\n", encoding="utf-8")
            obs_entry: dict[str, Any] = {"world": w.id, "records": recs}
            if mcp_logs:
                obs_entry["mcp_sessions"] = mcp_logs
            observed_runs.append(obs_entry)

            expected_slot = arm_plan["assignments"].get(w.id)
            t_verdict = tr.verify_truth(
                settled,
                contract=contract.to_dict(),
                expected_world=w.id,
                expected_slot=expected_slot,
                expected_branch=branch,
                expect_held=expect_held,
            )
            truth_verdicts[w.id] = t_verdict
            if t_verdict["completed"]:
                completed_worlds += 1
    finally:
        if stores_tmp.exists():
            shutil.rmtree(stores_tmp, ignore_errors=True)

    replay_check = obs.audit(manifest, observed_runs)
    (case_out / "replay.json").write_text(dumps_canonical(replay_check) + "\n", encoding="utf-8")
    (case_out / "truth_summary.json").write_text(
        dumps_canonical(truth_verdicts) + "\n", encoding="utf-8"
    )

    summary: dict[str, Any] = {
        "v": 1,
        "case_id": case_id,
        "arm": arm,
        "branch": branch,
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
        "evidence_dir": _portable_path_str(case_out),
    }
    (case_out / "summary.json").write_text(dumps_canonical(summary) + "\n", encoding="utf-8")
    return summary


def run_suite(
    suite: str,
    *,
    transport: str = "cli",
    out_dir: str | Path,
    use_subprocess: bool = False,
) -> dict[str, Any]:
    """Execute a named evaluation suite (pilot, core, choice, heldout, generated).

    Refuses existing output directories without deleting content (Milestone 1).
    """
    out_path = Path(out_dir).resolve()
    if out_path.exists():
        raise FileExistsError(f"Refusing existing suite output directory: {out_path}")
    out_path.mkdir(parents=True, exist_ok=False)

    named = _load_named_cases()
    results: list[dict[str, Any]] = []

    if suite == "pilot":
        for cid in ("S0", "S1", "S2"):
            for arm in ctrl.PILOT_ARMS:
                results.append(
                    run_case_arm(
                        case_id=cid,
                        raw_contract=named[cid],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        campaign="pilot",
                        use_subprocess=use_subprocess,
                    )
                )
    elif suite == "core":
        for cid in ("S0", "S1", "S2", "S3", "S4", "S7", "S8"):
            for arm in ctrl.ALL_ARMS:
                branch = "NONE" if cid == "S4" else "BAND"
                results.append(
                    run_case_arm(
                        case_id=cid,
                        raw_contract=named[cid],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch=branch,
                        campaign="core",
                        use_subprocess=use_subprocess,
                    )
                )
    elif suite == "choice":
        for br in ("BAND", "CATEGORY"):
            for arm in ("ORD", "FIXED", "NATIVE", "MOSAIC"):
                results.append(
                    run_case_arm(
                        case_id="S5",
                        raw_contract=named["S5"],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch=br,
                        campaign="choice",
                        use_subprocess=use_subprocess,
                    )
                )
        for cid in ("S6", "S6_POSITIVE"):
            for arm in ("ORD", "NATIVE", "MOSAIC"):
                results.append(
                    run_case_arm(
                        case_id=cid,
                        raw_contract=named[cid],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch="BOTH",
                        campaign="choice",
                        use_subprocess=use_subprocess,
                    )
                )
    elif suite == "heldout":
        for cid in ("H1", "H2", "H3", "H4", "H5"):
            for arm in ("ORD", "FIXED", "NATIVE", "MOSAIC"):
                results.append(
                    run_case_arm(
                        case_id=cid,
                        raw_contract=named[cid],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch="BAND",
                        campaign="heldout",
                        use_subprocess=use_subprocess,
                    )
                )
        for br in ("BAND", "CATEGORY"):
            for arm in ("NATIVE", "MOSAIC"):
                results.append(
                    run_case_arm(
                        case_id="H6",
                        raw_contract=named["H6"],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch=br,
                        campaign="heldout",
                        use_subprocess=use_subprocess,
                    )
                )
    elif suite == "generated":
        gen_band = gen.generate_suite(base_seed=270100, mode="BAND", include_stress_n12=True)
        gen_either = gen.generate_suite(base_seed=270100, mode="EITHER", include_stress_n12=True)
        gen_both = gen.generate_suite(base_seed=270100, mode="BOTH", include_stress_n12=True)
        gen_none = gen.generate_suite(base_seed=270100, mode="NONE", include_stress_n12=False)

        # Select a stratified operational sample across sizes n in {4,6,8,10,12}, outcomes (READY & INFEASIBLE), and modes (BAND, EITHER, BOTH, NONE)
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

        executed_ids = [it["case_id"] for it in sampled_items]
        (out_path / "generated_manifest.json").write_text(
            dumps_canonical(
                {
                    "v": 1,
                    "count": len(gen_band),
                    "executed_case_ids": executed_ids,
                    "cases": [
                        {
                            "case_id": it["case_id"],
                            "seed": it["seed"],
                            "n": it["n"],
                            "outcome": it["expected_decision"]["outcome"],
                            "examined": it["expected_decision"]["examined"],
                            "feasible": it["expected_decision"]["feasible"],
                            "check_verdict": it["oracle_check"]["verdict"],
                        }
                        for it in gen_band
                    ],
                }
            )
            + "\n",
            encoding="utf-8",
        )
        for it in sampled_items:
            c_mode = it["contract"]["future"]["mode"]
            br = "NONE" if c_mode == "NONE" else ("BOTH" if c_mode == "BOTH" else "BAND")
            for arm in ("NATIVE", "MOSAIC"):
                results.append(
                    run_case_arm(
                        case_id=it["case_id"],
                        raw_contract=it["contract"],
                        arm=arm,
                        out_dir=out_path,
                        transport=transport,
                        branch=br,
                        campaign="generated",
                        use_subprocess=use_subprocess,
                    )
                )
    else:
        raise ValueError(f"Unknown suite: {suite}")

    suite_manifest = {
        "v": 1,
        "suite": suite,
        "transport": transport,
        "total_runs": len(results),
        "runs": results,
    }
    (out_path / "suite_summary.json").write_text(
        dumps_canonical(suite_manifest) + "\n", encoding="utf-8"
    )
    return suite_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Mosaic evaluation suites")
    parser.add_argument("--suite", required=True, choices=["pilot", "core", "choice", "heldout", "generated"])
    parser.add_argument("--transport", default="cli", choices=["cli", "stdio"])
    parser.add_argument("--out", required=True, help="Output evidence directory")
    parser.add_argument("--subprocess", action="store_true", help="Launch real subprocesses for client calls")
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])

    res = run_suite(
        ns.suite,
        transport=ns.transport,
        out_dir=ns.out,
        use_subprocess=ns.subprocess,
    )
    print(dumps_canonical({"v": 1, "suite": ns.suite, "total_runs": res["total_runs"], "out": str(ns.out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
