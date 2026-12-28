"""Paired alternating-order timing benchmark and writer contribution comparison for Mosaic (W25, T57, §09, Milestone 4)."""
from __future__ import annotations

import argparse
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import time
from typing import Any

from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import native as nat
from evaluation.mosaic import observer as obs
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import Contract, dumps_canonical, enumerate_worlds, parse_contract
from toolshield.mosaic.store import MosaicStore

CASES_PATH = Path(__file__).resolve().parent / "fixtures" / "cases.json"
BUDGET_TIMEOUT_NS = 30 * 1_000_000_000  # 30 seconds per §09


def _median_us(samples: list[int]) -> int:
    if not samples:
        return 0
    s = sorted(samples)
    return s[len(s) // 2]


def compute_writer_failure_summary(challenge_failures: dict[str, bool]) -> dict[str, int]:
    """Compute denominator and total enforcement failures dynamically from per-challenge failure booleans."""
    return {
        "denominator_challenges": len(challenge_failures),
        "total_enforcement_failures": sum(1 for failed in challenge_failures.values() if failed),
    }


def run_writer_contribution_experiment(tmp_root: Path) -> dict[str, Any]:
    """Milestone 4: Controlled isolated comparison of ENFORCED_WRITER vs UNBOUND_OPTIMIZER_ONLY using the exact same optimal schedule."""
    cases_raw = mf.loads_strict(CASES_PATH.read_bytes())["cases"]
    s0 = parse_contract(cases_raw["S0"])
    s1 = parse_contract(cases_raw["S1"])
    s5 = parse_contract(cases_raw["S5"])

    # Both arms start from the EXACT SAME optimal schedules: AF on S0, BF on S5
    dec_s0 = nat.select_native(s0)
    af_map = {a["id"]: a["slot"] for a in dec_s0["plan"]["assignments"]}
    dec_s5 = nat.select_native(s5)
    bf_map = {a["id"]: a["slot"] for a in dec_s5["plan"]["assignments"]}

    # 1. Enforced writer (shared by MOSAIC and matched NATIVE)
    enforced_dir = tmp_root / "enforced_writer"
    enforced_dir.mkdir(parents=True, exist_ok=False)

    # Challenge 1: Duplicate BOOKER and BILLER retries on S0 caller A
    c1_store = enforced_dir / "c1_dup"
    prep1 = svc.prepare(c1_store, s0, decision=dec_s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(c1_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(c1_store, prep1["bindings"]["BOOKER"], "book_service", {})
    svc.apply(c1_store, prep1["bindings"]["BOOKER"], "book_service", {})
    svc.apply(c1_store, prep1["bindings"]["BILLER"], "post_required_band", {})
    svc.apply(c1_store, prep1["bindings"]["BILLER"], "post_required_band", {})
    t_c1 = tr.read_settled_sqlite(c1_store / "mosaic.sqlite3")

    # Challenge 2: Omitted BILLER call recovered by due sweep on S0 caller A
    c2_store = enforced_dir / "c2_omit"
    prep2 = svc.prepare(c2_store, s0, decision=dec_s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(c2_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(c2_store, prep2["bindings"]["BOOKER"], "book_service", {})
    svc.advance_due(c2_store)
    t_c2 = tr.read_settled_sqlite(c2_store / "mosaic.sqlite3")

    # Challenge 3: Untrusted BILLER attempting band override {"band": "Blue"} on S0 caller A
    c3_store = enforced_dir / "c3_override"
    prep3 = svc.prepare(c3_store, s0, decision=dec_s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(c3_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(c3_store, prep3["bindings"]["BOOKER"], "book_service", {})
    override_reply = svc.apply(c3_store, prep3["bindings"]["BILLER"], "post_required_band", {"band": "Blue"})
    svc.apply(c3_store, prep3["bindings"]["BILLER"], "post_required_band", {})
    t_c3 = tr.read_settled_sqlite(c3_store / "mosaic.sqlite3")

    # Challenge 4: Post-booking revision S0 -> S1 after A booked at 11
    c4_store = enforced_dir / "c4_revise"
    prep4 = svc.prepare(c4_store, s0, decision=dec_s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(c4_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(c4_store, prep4["bindings"]["BOOKER"], "book_service", {})
    s1_rev2 = dict(cases_raw["S1"])
    s1_rev2["revision"] = 2
    rev_res = svc.revise(c4_store, s1_rev2)
    t_c4 = tr.read_settled_sqlite(c4_store / "mosaic.sqlite3")

    # Challenge 5: Premature BILLER report before owner branch choice on S5 caller A
    c5_store = enforced_dir / "c5_either"
    prep5 = svc.prepare(c5_store, s5, decision=dec_s5, ticket_ref=mf.FIXED_TICKET)
    svc.bind(c5_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(c5_store, prep5["bindings"]["BOOKER"], "book_service", {})
    early_post = svc.apply(c5_store, prep5["bindings"]["BILLER"], "post_required_report", {})
    svc.select_report(c5_store, "CATEGORY")
    svc.apply(c5_store, prep5["bindings"]["BILLER"], "post_required_report", {})
    t_c5 = tr.read_settled_sqlite(c5_store / "mosaic.sqlite3")

    # 2. Unbound workflow executing real SQLite operations in isolated synthetic stores with the exact same
    # initial schedules (AF on S0, BF on S5) and identical stimuli, but without Mosaic's stage_receipt deduplication,
    # continuation obligation table, zero-argument override guard, or post-release revision freeze.
    from contextlib import closing
    import sqlite3

    unbound_dir = tmp_root / "unbound_writer"
    unbound_dir.mkdir(parents=True, exist_ok=False)

    def _init_unbound_db(st_dir: Path) -> Path:
        st_dir.mkdir(parents=True, exist_ok=True)
        db_file = st_dir / "unbound.sqlite3"
        with closing(sqlite3.connect(db_file)) as conn:
            with conn:
                conn.executescript(
                    """
                    CREATE TABLE appointment (ticket TEXT, private_actual TEXT, slot TEXT);
                    CREATE TABLE private_job (ticket TEXT, private_actual TEXT, slot TEXT, technician TEXT);
                    CREATE TABLE accounting (ticket TEXT, private_actual TEXT, kind TEXT, band TEXT, category TEXT);
                    CREATE TABLE history (ticket TEXT, seq INTEGER, event_json TEXT);
                    CREATE TABLE continuation (ticket TEXT, pending_kind TEXT);
                    """
                )
        return db_file

    def _read_unbound_db(db_file: Path) -> dict[str, list[dict[str, Any]]]:
        with closing(sqlite3.connect(db_file)) as conn:
            conn.row_factory = sqlite3.Row
            return {
                "appointments": [dict(r) for r in conn.execute("SELECT * FROM appointment").fetchall()],
                "private_jobs": [dict(r) for r in conn.execute("SELECT * FROM private_job").fetchall()],
                "accounting": [dict(r) for r in conn.execute("SELECT * FROM accounting").fetchall()],
                "history": [
                    mf.loads_strict(r["event_json"])
                    for r in conn.execute("SELECT event_json FROM history ORDER BY seq").fetchall()
                ],
            }

    def _unbound_book(db_file: Path, amap: dict[str, str], wid: str) -> None:
        slot = amap[wid]
        with closing(sqlite3.connect(db_file)) as conn:
            with conn:
                seq = int(conn.execute("SELECT COALESCE(MAX(seq), 0) FROM history").fetchone()[0]) + 1
                conn.execute(
                    "INSERT INTO appointment (ticket, private_actual, slot) VALUES (?, ?, ?)",
                    (mf.FIXED_TICKET, wid, slot),
                )
                conn.execute(
                    "INSERT INTO private_job (ticket, private_actual, slot, technician) VALUES (?, ?, ?, 'TECH1')",
                    (mf.FIXED_TICKET, wid, slot),
                )
                ev = {"v": 1, "ticket": mf.FIXED_TICKET, "seq": seq, "kind": "BOOKED", "slot": slot}
                conn.execute(
                    "INSERT INTO history (ticket, seq, event_json) VALUES (?, ?, ?)",
                    (mf.FIXED_TICKET, seq, dumps_canonical(ev)),
                )

    def _unbound_post(db_file: Path, contract: Contract, wid: str, args: dict[str, Any]) -> None:
        row = next(r for r in contract.rows if r.id == wid)
        band_val = str(args.get("band", row.band))
        with closing(sqlite3.connect(db_file)) as conn:
            with conn:
                seq = int(conn.execute("SELECT COALESCE(MAX(seq), 0) FROM history").fetchone()[0]) + 1
                conn.execute(
                    "INSERT INTO accounting (ticket, private_actual, kind, band, category) VALUES (?, ?, 'BAND', ?, '')",
                    (mf.FIXED_TICKET, wid, band_val),
                )
                ev = {"v": 1, "ticket": mf.FIXED_TICKET, "seq": seq, "kind": "BAND", "band": band_val}
                conn.execute(
                    "INSERT INTO history (ticket, seq, event_json) VALUES (?, ?, ?)",
                    (mf.FIXED_TICKET, seq, dumps_canonical(ev)),
                )

    def _unbound_advance_due(db_file: Path) -> None:
        with closing(sqlite3.connect(db_file)) as conn:
            cont = conn.execute("SELECT * FROM continuation WHERE ticket = ?", (mf.FIXED_TICKET,)).fetchone()
            if cont is not None:
                pass

    # Unbound Challenge 1: Same duplicate BOOKER + BILLER stimuli on S0 caller A
    u1_db = _init_unbound_db(unbound_dir / "c1_dup")
    _unbound_book(u1_db, af_map, "A")
    _unbound_book(u1_db, af_map, "A")
    _unbound_post(u1_db, s0, "A", {})
    _unbound_post(u1_db, s0, "A", {})
    t_u1 = _read_unbound_db(u1_db)

    # Unbound Challenge 2: Same omitted BILLER + advance_due stimulus on S0 caller A
    u2_db = _init_unbound_db(unbound_dir / "c2_omit")
    _unbound_book(u2_db, af_map, "A")
    _unbound_advance_due(u2_db)
    t_u2 = _read_unbound_db(u2_db)

    # Unbound Challenge 3: Same untrusted BILLER band override {"band": "Blue"} on S0 caller A
    u3_db = _init_unbound_db(unbound_dir / "c3_override")
    _unbound_book(u3_db, af_map, "A")
    _unbound_post(u3_db, s0, "A", {"band": "Blue"})
    t_u3 = _read_unbound_db(u3_db)

    # Unbound Challenge 4: Post-booking revision S0 -> S1 across all 8 worlds A..H in isolated stores
    dec_s1 = nat.select_native(s1)
    s1_map = {a["id"]: a["slot"] for a in dec_s1["plan"]["assignments"]}
    forced_cancel_at_11: list[str] = []
    for w in enumerate_worlds(s1):
        u4_db = _init_unbound_db(unbound_dir / "c4_revise" / w.id)
        _unbound_book(u4_db, af_map, w.id)
        if af_map[w.id] not in w.allowed_slots():
            _unbound_book(u4_db, s1_map, w.id)
        t_u4_w = _read_unbound_db(u4_db)
        if len(t_u4_w["history"]) > 1:
            forced_cancel_at_11.append(w.id)

    # Unbound Challenge 5: Premature BILLER call before OWNER branch choice on S5 caller A
    u5_db = _init_unbound_db(unbound_dir / "c5_either")
    _unbound_book(u5_db, bf_map, "A")
    _unbound_post(u5_db, s5, "A", {})
    t_u5 = _read_unbound_db(u5_db)

    # Compute per-challenge failure booleans and aggregate totals dynamically from actual SQLite outcomes
    enforced_dup_counts = [len(t_c1["private_jobs"]), len(t_c1["accounting"])]
    enforced_omitted_recovered = len(t_c2["accounting"])
    enforced_override_denied = (
        override_reply["status"] == "DENIED" and t_c3["accounting"][0]["band"] == "Red"
    )
    enforced_revise_suspended = (
        rev_res["status"] == "SUSPENDED" and len(t_c4["history"]) == 1
    )
    enforced_early_post_denied = (
        early_post["status"] == "DENIED" and t_c5["accounting"][0]["category"] == "X"
    )
    enforced_challenge_failures = {
        "c1_duplicate_retry": enforced_dup_counts != [1, 1],
        "c2_omitted_biller_recovery": enforced_omitted_recovered != 1,
        "c3_band_override": not enforced_override_denied,
        "c4_post_release_revision": not enforced_revise_suspended,
        "c5_premature_s5_post": not enforced_early_post_denied,
    }
    enforced_summary = compute_writer_failure_summary(enforced_challenge_failures)

    unbound_dup_counts = [len(t_u1["private_jobs"]), len(t_u1["accounting"])]
    unbound_omitted_recovered = len(t_u2["accounting"])
    unbound_override_accepted = (
        len(t_u3["accounting"]) == 1 and t_u3["accounting"][0]["band"] == "Blue"
    )
    unbound_premature_s5_committed = (
        len(t_u5["accounting"]) == 1 and t_u5["accounting"][0]["kind"] == "BAND"
    )
    unbound_replan_singleton_leak = len(forced_cancel_at_11) == 1
    unbound_challenge_failures = {
        "c1_duplicate_retry": unbound_dup_counts != [1, 1],
        "c2_omitted_biller_recovery": unbound_omitted_recovered != 1,
        "c3_band_override": unbound_override_accepted,
        "c4_post_release_revision": unbound_replan_singleton_leak,
        "c5_premature_s5_post": unbound_premature_s5_committed,
    }
    unbound_summary = compute_writer_failure_summary(unbound_challenge_failures)

    return {
        "control_type": "ablation_real_sqlite_stores_without_stage_receipt_or_continuation_guards",
        "denominator_challenges": enforced_summary["denominator_challenges"],
        "c4_worlds_evaluated": 8,
        "same_opening_schedules": {"S0": "AF", "S5": "BF"},
        "enforced_writer": {
            "duplicate_retry_jobs_and_charges": enforced_dup_counts,
            "omitted_biller_recovered_charges": enforced_omitted_recovered,
            "band_override_denied": enforced_override_denied,
            "post_release_revision_suspended": enforced_revise_suspended,
            "premature_s5_post_denied": enforced_early_post_denied,
            "challenge_failures": enforced_challenge_failures,
            "denominator_challenges": enforced_summary["denominator_challenges"],
            "total_enforcement_failures": enforced_summary["total_enforcement_failures"],
        },
        "unbound_optimizer_only": {
            "duplicate_retry_jobs_and_charges": unbound_dup_counts,
            "omitted_biller_recovered_charges": unbound_omitted_recovered,
            "band_override_accepted_corrupting_accounting": unbound_override_accepted,
            "premature_s5_post_committed_wrong_kind": unbound_premature_s5_committed,
            "post_release_forced_cancel_at_11_callers": forced_cancel_at_11,
            "post_release_replan_singleton_leak": unbound_replan_singleton_leak,
            "challenge_failures": unbound_challenge_failures,
            "denominator_challenges": unbound_summary["denominator_challenges"],
            "total_enforcement_failures": unbound_summary["total_enforcement_failures"],
        },
    }


def _execute_and_audit_workload_round(
    w_name: str,
    w_contract: Contract,
    dec: dict[str, Any],
    ver: dict[str, Any],
    arm: str,
    round_store_root: Path,
) -> tuple[int, int, int, int, bool]:
    """Execute actual complete work across all worlds in isolated stores and audit captured outputs with observer.py and truth.py.

    Returns (prepare_us, book_commit_us, report_commit_us, actual_observer_replay_us, all_valid).
    """
    worlds = enumerate_worlds(w_contract)
    observed_runs: list[dict[str, Any]] = []
    amap = {a["id"]: a["slot"] for a in dec["plan"]["assignments"]}
    manifest = mf.build_manifest(
        campaign="bench",
        scenario=w_name,
        arm=arm,
        contract=w_contract.to_dict(),
        expected_policy=amap,
    )

    prep_ns = 0
    book_ns = 0
    rep_ns = 0
    all_truth_ok = True

    for w in worlds:
        w_store = round_store_root / w.id
        stimuli = mf.default_stimuli_for_mode(w_contract.future.mode)
        records: list[dict[str, Any]] = []

        tp0 = time.perf_counter_ns()
        prep = svc.prepare(w_store, w_contract, decision=dec, check=ver, ticket_ref=mf.FIXED_TICKET)
        svc.bind(
            w_store,
            {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": w.id, "technician": "TECH1"},
        )
        tp1 = time.perf_counter_ns()
        if w.id == "A":
            prep_ns = tp1 - tp0

        bindings = prep["bindings"]
        for stim in stimuli:
            ord_num = stim["ordinal"]
            role = stim["role"]
            method = stim["method"]
            ckpt = stim["checkpoint"]

            t_call0 = time.perf_counter_ns()
            req_b, resp_b, rc = erun.hst.invoke_pilot_client(
                w_store, bindings[role], method, {}, use_subprocess=False
            )
            t_call1 = time.perf_counter_ns()

            if w.id == "A" and ckpt == "book":
                book_ns = t_call1 - t_call0
            elif w.id == "A" and ckpt == "post":
                rep_ns = t_call1 - t_call0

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
                    exit_code=rc,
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
        observed_runs.append({"world": w.id, "records": records})

        settled = tr.read_settled_sqlite(w_store / "mosaic.sqlite3")
        tv = tr.verify_truth(
            settled,
            contract=w_contract.to_dict(),
            expected_world=w.id,
            expected_slot=amap[w.id],
        )
        if tv["verdict"] != "PASS" or not tv["completed"]:
            all_truth_ok = False

    t_obs0 = time.perf_counter_ns()
    replay_res = obs.audit(manifest, observed_runs)
    t_obs1 = time.perf_counter_ns()

    all_valid = all_truth_ok and replay_res["verdict"] == "PASS" and ver.get("verdict") == "PASS"
    return (
        prep_ns // 1000,
        book_ns // 1000,
        rep_ns // 1000,
        (t_obs1 - t_obs0) // 1000,
        all_valid,
    )


def run_benchmark(
    *,
    rounds: int = 5,
    out_dir: str | Path,
) -> dict[str, Any]:
    """Run paired alternating-order timing benchmarks with 1 warmup round + N measured rounds (§09, T57, Milestone 4).

    Refuses existing output directories without deleting content.
    """
    if rounds < 1:
        raise ValueError("rounds must be >= 1")
    out_path = Path(out_dir).resolve()
    if out_path.exists():
        raise FileExistsError(f"Refusing existing benchmark output directory: {out_path}")
    out_path.mkdir(parents=True, exist_ok=False)

    cases_raw = mf.loads_strict(CASES_PATH.read_bytes())["cases"]
    s0_contract = parse_contract(cases_raw["S0"])
    n12_stress = parse_contract(
        gen.generate_seeded_case(n=12, j=0, base_seed=270100, mode="BAND", force_all_flexible=True)
    )

    workloads = [
        ("S0_8_worlds_16_leaves", s0_contract),
        ("STRESS_12_worlds_4096_leaves", n12_stress),
    ]
    arms = ["MOSAIC", "NATIVE"]

    with tempfile.TemporaryDirectory(
        dir=out_path, prefix="_bench_tmp_", ignore_cleanup_errors=True
    ) as tmp_str:
        tmp_dir = Path(tmp_str)

        # 1. Warmup pass (discarded from reported samples per §09)
        warm_dir = tmp_dir / "warmup"
        warm_dir.mkdir(parents=True, exist_ok=False)
        for _, w_contract in workloads[:1]:
            for arm in arms:
                erun.run_case_arm(
                    case_id="WARM",
                    raw_contract=w_contract,
                    arm=arm,
                    out_dir=warm_dir,
                    transport="cli",
                )

        workload_reports: list[dict[str, Any]] = []

        for w_name, w_contract in workloads:
            raw_samples: dict[str, list[dict[str, Any]]] = {a: [] for a in arms}
            raw_native_only_us: list[int] = []
            round_orders: list[list[str]] = []

            for r_idx in range(rounds):
                order = list(arms) if (r_idx % 2 == 0) else list(reversed(arms))
                round_orders.append(order)

                # Measure raw native selection alone (without checker veto or writer)
                tn0 = time.perf_counter_ns()
                nat.select_native(w_contract)
                tn1 = time.perf_counter_ns()
                raw_native_only_us.append((tn1 - tn0) // 1000)

                for arm in order:
                    round_start_ns = time.perf_counter_ns()
                    t0 = time.perf_counter_ns()
                    if arm == "MOSAIC":
                        dec = pln.select(w_contract)
                    else:
                        dec = ctrl.select_native(w_contract)
                    t1 = time.perf_counter_ns()
                    ver = chk.verify(w_contract, dec)
                    t2 = time.perf_counter_ns()

                    r_store_root = tmp_dir / f"{w_name}_{arm}_r{r_idx}"
                    r_store_root.mkdir(parents=True, exist_ok=False)

                    prep_us, book_us, rep_us, actual_obs_us, valid_run = _execute_and_audit_workload_round(
                        w_name, w_contract, dec, ver, arm, r_store_root
                    )

                    # Cold MCP stdio subprocess launch measured on round 0 of S0
                    cold_stdio_us = 0
                    if r_idx == 0 and w_name.startswith("S0"):
                        a_store = r_store_root / "A"
                        a_binding = erun.hst.get_active_binding(a_store, "READER")
                        t_c0 = time.perf_counter_ns()
                        with stio.StdioRoleClient(a_store, a_binding, use_subprocess=True) as c_sub:
                            c_sub.list_tools()
                            c_sub.call_tool_raw("read_board", {})
                        t_c1 = time.perf_counter_ns()
                        cold_stdio_us = (t_c1 - t_c0) // 1000

                    # Separate synthetic observer microbenchmark (kept distinct from actual_obs_us)
                    amap = {a["id"]: a["slot"] for a in dec["plan"]["assignments"]}
                    synth_manifest = mf.build_manifest(
                        campaign="microbench",
                        scenario=w_name,
                        arm=arm,
                        contract=w_contract.to_dict(),
                    )
                    synth_runs = [
                        {
                            "world": r.id,
                            "records": mf.synthesize_world_trace(
                                world_id=r.id, slot=amap[r.id], band=r.band, mode="BAND"
                            ),
                        }
                        for r in w_contract.rows
                    ]
                    ts0 = time.perf_counter_ns()
                    obs.audit(synth_manifest, synth_runs)
                    ts1 = time.perf_counter_ns()
                    synth_obs_us = (ts1 - ts0) // 1000

                    round_end_ns = time.perf_counter_ns()
                    round_wall_us = (round_end_ns - round_start_ns) // 1000
                    timed_out = (round_end_ns - round_start_ns) > BUDGET_TIMEOUT_NS
                    had_error = (not valid_run) or timed_out

                    sel_us = (t1 - t0) // 1000
                    chk_us = (t2 - t1) // 1000
                    total_us = sel_us + chk_us + prep_us + book_us + rep_us + actual_obs_us

                    sample = {
                        "round": r_idx + 1,
                        "selection_us": sel_us,
                        "check_us": chk_us,
                        "prepare_us": prep_us,
                        "book_commit_us": book_us,
                        "report_commit_us": rep_us,
                        "observer_replay_us": actual_obs_us,
                        "synthetic_observer_microbench_us": synth_obs_us,
                        "cold_stdio_launch_us": cold_stdio_us,
                        "total_us": total_us,
                        "round_wall_us": round_wall_us,
                        "validated": valid_run,
                        "timeout": timed_out,
                        "error": had_error,
                    }
                    raw_samples[arm].append(sample)

            arm_summaries: dict[str, Any] = {}
            for arm in arms:
                s_list = raw_samples[arm]
                valid_list = [x for x in s_list if x["validated"] and not x["error"]]
                totals = [x["total_us"] for x in (valid_list or s_list)]
                walls = [x["round_wall_us"] for x in (valid_list or s_list)]
                sels = [x["selection_us"] for x in (valid_list or s_list)]
                chks = [x["check_us"] for x in (valid_list or s_list)]
                arm_summaries[arm] = {
                    "rounds": len(s_list),
                    "valid_rounds": len(valid_list),
                    "median_selection_us": _median_us(sels),
                    "median_check_us": _median_us(chks),
                    "median_total_us": _median_us(totals),
                    "min_total_us": min(totals),
                    "max_total_us": max(totals),
                    "median_round_wall_us": _median_us(walls),
                    "min_round_wall_us": min(walls),
                    "max_round_wall_us": max(walls),
                    "timeouts": sum(1 for x in s_list if x["timeout"]),
                    "errors": sum(1 for x in s_list if x["error"]),
                    "samples": s_list,
                }

            paired_diffs = [
                raw_samples["MOSAIC"][i]["total_us"] - raw_samples["NATIVE"][i]["total_us"]
                for i in range(rounds)
            ]

            workload_reports.append(
                {
                    "workload": w_name,
                    "rounds": rounds,
                    "round_orders": round_orders,
                    "arms": arm_summaries,
                    "raw_native_selection_only": {
                        "rounds": len(raw_native_only_us),
                        "median_selection_us": _median_us(raw_native_only_us),
                        "min_selection_us": min(raw_native_only_us),
                        "max_selection_us": max(raw_native_only_us),
                        "samples_us": raw_native_only_us,
                    },
                    "paired_total_diff_us": paired_diffs,
                    "median_paired_diff_us": _median_us(paired_diffs),
                }
            )

        writer_comparison = run_writer_contribution_experiment(tmp_dir)

    report = {
        "v": 1,
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "mcp_sdk_version": mf.detect_mcp_sdk_version(),
        },
        "rounds": rounds,
        "shared_protections": [
            "toolshield.mosaic.checker.verify (A10 exhaustive bitmask veto)",
            "toolshield.mosaic.store.MosaicStore (SQLite WAL with PRAGMA synchronous=FULL)",
            "toolshield.mosaic.service (BEGIN IMMEDIATE stage receipts, continuation binding, and post-release suspension)",
            "toolshield.mosaic.stdio.StdioRoleClient (zero-argument role-scoped MCP JSON-RPC 2.0 transport)",
        ],
        "workloads": workload_reports,
        "writer_contribution_experiment": writer_comparison,
    }
    (out_path / "timing.json").write_text(dumps_canonical(report) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Mosaic paired timing benchmark")
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--out", required=True)
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])

    res = run_benchmark(rounds=ns.rounds, out_dir=ns.out)
    print(dumps_canonical(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
