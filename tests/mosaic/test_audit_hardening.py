"""Independent audit hardening and adversarial regression tests T71-T80 (Phases 2-7)."""
from __future__ import annotations

import ast
import copy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from typing import Any
import pytest

from demo.mosaic import replay as dreplay
from evaluation.mosaic import compare as cmp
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
from toolshield.mosaic.contracts import dumps_canonical, loads_canonical, parse_contract
from toolshield.mosaic.store import MosaicStore

ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / "evaluation" / "mosaic" / "fixtures" / "cases.json").read_text(encoding="utf-8"))["cases"]
EXPECTED = json.loads((ROOT / "evaluation" / "mosaic" / "fixtures" / "expected.json").read_text(encoding="utf-8"))["hand_labels"]


def _independent_partition_oracle(raw_contract: dict[str, Any], max_candidates: int = 4096) -> dict[str, Any]:
    """Completely independent relational quotient-partition solver (shares zero planner/checker helpers)."""
    known_prior = raw_contract["audience"]["known"]
    k = int(raw_contract["k"])
    mode = raw_contract["future"]["mode"]
    rows = sorted(
        [r for r in raw_contract["rows"] if r["prior"] == known_prior],
        key=lambda r: r["id"],
    )
    if not rows:
        return {"outcome": "INVALID", "examined": 0, "feasible": 0}
    if len(rows) < k:
        return {"outcome": "INFEASIBLE", "code": "PRIOR", "examined": 0, "feasible": 0}

    option_lists = [sorted(r["options"], key=lambda o: o["slot"]) for r in rows]
    m_total = 1
    for opts in option_lists:
        m_total *= len(opts)
    if m_total > max_candidates:
        return {"outcome": "UNKNOWN", "code": "LIMIT", "examined": 0, "feasible": 0}

    branches = (
        ["BAND"]
        if mode == "BAND"
        else (["NONE"] if mode == "NONE" else (["BAND", "CATEGORY"] if mode == "EITHER" else ["BOTH"]))
    )

    feasible_solutions = []
    for choice_tuple in product(*option_lists):
        slot_of = {r["id"]: opt["slot"] for r, opt in zip(rows, choice_tuple)}
        cost_of = {r["id"]: int(opt["cost"]) for r, opt in zip(rows, choice_tuple)}

        all_branches_ok = True
        for br in branches:
            slot_classes: dict[str, set[str]] = {}
            for r in rows:
                slot_classes.setdefault(slot_of[r["id"]], set()).add(r["id"])
            if any(len(eq_class) < k for eq_class in slot_classes.values()):
                all_branches_ok = False
                break

            if mode == "NONE":
                continue

            final_classes: dict[tuple[str, ...], set[str]] = {}
            for r in rows:
                wid = r["id"]
                s = slot_of[wid]
                if mode == "BAND" or (mode == "EITHER" and br == "BAND"):
                    key: tuple[str, ...] = (s, "BAND", r["band"])
                elif mode == "EITHER" and br == "CATEGORY":
                    key = (s, "CATEGORY", r["category"])
                else:
                    key = (s, "BOTH", r["band"], r["category"])
                final_classes.setdefault(key, set()).add(wid)

            if any(len(eq_class) < k for eq_class in final_classes.values()):
                all_branches_ok = False
                break

        if all_branches_ok:
            total_c = sum(cost_of.values())
            worst_c = max(cost_of.values())
            slot_vec = tuple(slot_of[r["id"]] for r in rows)
            feasible_solutions.append(
                (
                    (total_c, worst_c, slot_vec),
                    {
                        "assignments": [{"id": r["id"], "slot": slot_of[r["id"]]} for r in rows],
                        "total": total_c,
                        "worst": worst_c,
                        "branches": branches,
                    },
                )
            )

    feasible_solutions.sort(key=lambda item: item[0])
    if feasible_solutions:
        return {
            "outcome": "READY",
            "examined": m_total,
            "feasible": len(feasible_solutions),
            "plan": feasible_solutions[0][1],
        }
    return {
        "outcome": "INFEASIBLE",
        "code": "NO_POLICY",
        "examined": m_total,
        "feasible": 0,
    }


def test_t71_sqlite_synchronous_full_and_wal_enforced(tmp_path: Path):
    """T71 (Audit D01): Verify SQLite WAL mode, synchronous=FULL (2), and foreign_keys=ON (1) on connections."""
    store = MosaicStore(tmp_path / "t71_store")
    store.initialize()
    with store.connect() as conn:
        j_mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        sync_mode = conn.execute("PRAGMA synchronous").fetchone()[0]
        fk_mode = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    assert j_mode.lower() == "wal"
    assert sync_mode == 2  # 2 == FULL in SQLite
    assert fk_mode == 1


def test_t72_checker_rejects_fabricated_witness_on_infeasible_and_prior():
    """T72 (Audit D02): Verify checker.py vetoes INFEASIBLE decisions that carry a fabricated witness."""
    s2 = parse_contract(CASES["S2"])
    bad_s2 = {
        "v": 1,
        "examined": 4,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": {
            "code": "NO_POLICY",
            "examined": 4,
            "witness": {
                "branch": "BAND",
                "prefix": ["ALL", "BOOKED:11", "BAND:Blue"],
                "members": ["Z"],
                "size": 99,
                "tried": [],
            },
        },
    }
    res_s2 = chk.verify(s2, bad_s2)
    assert res_s2["verdict"] == "FAIL"
    assert "WITNESS_MISMATCH" in res_s2["failures"]

    s8 = parse_contract(CASES["S8"])
    bad_s8 = {
        "v": 1,
        "examined": 0,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": {
            "code": "PRIOR",
            "examined": 0,
            "witness": {
                "branch": "BAND",
                "prefix": ["ONE"],
                "members": ["A", "B"],
                "size": 2,
                "tried": [],
            },
        },
    }
    res_s8 = chk.verify(s8, bad_s8)
    assert res_s8["verdict"] == "FAIL"
    assert "WITNESS_MISMATCH" in res_s8["failures"]


def test_t73_checker_rejects_malformed_unknown_and_verifies_invalid_contract():
    """T73 (Audit D03 & D04): Verify checker rejects UNKNOWN with plan/bad reason and handles INVALID contracts cleanly."""
    s0 = parse_contract(CASES["S0"])
    bad_unk = {
        "v": 1,
        "examined": 8,
        "feasible": 1,
        "outcome": "UNKNOWN",
        "plan": {"v": 1, "revision": 1, "assignments": [], "total": 0, "worst": 0, "branches": ["BAND"]},
        "reason": {"code": "WRONG", "examined": 999},
    }
    res_unk = chk.verify(s0, bad_unk)
    assert res_unk["verdict"] == "FAIL"
    assert "UNEXPECTED_PLAN_ON_UNKNOWN" in res_unk["failures"]
    assert "REASON_CODE_MISMATCH" in res_unk["failures"]

    # Invalid contract + genuine INVALID decision -> PASS
    bad_contract = copy.deepcopy(CASES["S0"])
    bad_contract["k"] = 99
    inv_dec = pln.select(bad_contract)
    assert inv_dec["outcome"] == "INVALID"
    res_inv = chk.verify(bad_contract, inv_dec)
    assert res_inv["verdict"] == "PASS"

    # Invalid contract + forged READY decision -> FAIL
    forged_ready = copy.deepcopy(pln.select(s0))
    assert chk.verify(bad_contract, forged_ready)["verdict"] == "FAIL"


def test_t74_independent_partition_oracle_4way_parity():
    """T74 (Phase 3 & Milestone 4): Verify 4-way parity across all 519 scenarios (30,281 candidate mappings)."""
    heldout = gen.build_heldout_cases()
    named_cases = {**CASES, **heldout}
    assert len(named_cases) == 16

    total_scenarios = 0
    total_examined = 0
    named_ready = 0
    named_infeasible = 0

    for raw in named_cases.values():
        d_pln = pln.select(raw)
        v_chk = chk.verify(raw, d_pln)
        d_nat = nat.select_native(raw)
        d_ref = _independent_partition_oracle(raw)
        assert v_chk["verdict"] == "PASS"
        assert d_pln["outcome"] == d_nat["outcome"] == d_ref["outcome"]
        assert d_pln["examined"] == d_nat["examined"] == d_ref["examined"]
        assert d_pln["feasible"] == d_nat["feasible"] == d_ref["feasible"]
        total_scenarios += 1
        total_examined += d_pln["examined"]
        if d_pln["outcome"] == "READY":
            named_ready += 1
            assert d_pln["plan"]["assignments"] == d_nat["plan"]["assignments"] == d_ref["plan"]["assignments"]
            assert d_pln["plan"]["total"] == d_nat["plan"]["total"] == d_ref["plan"]["total"]
            assert d_pln["plan"]["worst"] == d_nat["plan"]["worst"] == d_ref["plan"]["worst"]
        else:
            named_infeasible += 1

    # Reconcile exact 12 feasible and 4 infeasible named cases (Milestone 4)
    assert named_ready == 12
    assert named_infeasible == 4

    # Check H1 and H4 exact switches specifically
    d_h1 = pln.select(heldout["H1"])
    h1_switches = [
        a["id"]
        for a in d_h1["plan"]["assignments"]
        if a["slot"] != next(r["preferred"] for r in heldout["H1"]["rows"] if r["id"] == a["id"])
    ]
    assert h1_switches == ["F"]
    assert d_h1["plan"]["total"] == 1
    assert d_h1["plan"]["worst"] == 1

    d_h4 = pln.select(heldout["H4"])
    h4_switches = [
        a["id"]
        for a in d_h4["plan"]["assignments"]
        if a["slot"] != next(r["preferred"] for r in heldout["H4"]["rows"] if r["id"] == a["id"])
    ]
    assert h4_switches == ["B", "H"]
    assert d_h4["plan"]["total"] == 3
    assert d_h4["plan"]["worst"] == 2

    # Run all 503 seeded generated cases across DEV_BAND, EVAL_BAND, EVAL_EITHER, EVAL_BOTH, EVAL_NONE
    expected_splits = [
        ("DEV_BAND", 260100, "BAND", False, 100, 42, 3901),
        ("EVAL_BAND", 270100, "BAND", True, 101, 56, 7572),
        ("EVAL_EITHER", 270100, "EITHER", True, 101, 34, 7572),
        ("EVAL_BOTH", 270100, "BOTH", True, 101, 14, 7572),
        ("EVAL_NONE", 270100, "NONE", False, 100, 98, 3476),
    ]
    for _label, seed, mode, stress, exp_len, exp_ready, exp_cands in expected_splits:
        suite_items = gen.generate_suite(base_seed=seed, mode=mode, include_stress_n12=stress)
        assert len(suite_items) == exp_len
        s_ready = 0
        s_cands = 0
        for it in suite_items:
            raw = it["contract"]
            d_pln = it["expected_decision"]
            v_chk = it["oracle_check"]
            d_nat = nat.select_native(raw)
            d_ref = _independent_partition_oracle(raw)
            assert v_chk["verdict"] == "PASS"
            assert d_pln["outcome"] == d_nat["outcome"] == d_ref["outcome"]
            assert d_pln["examined"] == d_nat["examined"] == d_ref["examined"]
            assert d_pln["feasible"] == d_nat["feasible"] == d_ref["feasible"]
            if d_pln["outcome"] == "READY":
                s_ready += 1
                assert d_pln["plan"]["assignments"] == d_nat["plan"]["assignments"] == d_ref["plan"]["assignments"]
                assert d_pln["plan"]["total"] == d_nat["plan"]["total"] == d_ref["plan"]["total"]
                assert d_pln["plan"]["worst"] == d_nat["plan"]["worst"] == d_ref["plan"]["worst"]
            s_cands += d_pln["examined"]
            total_scenarios += 1
            total_examined += d_pln["examined"]
        assert s_ready == exp_ready
        assert s_cands == exp_cands

    assert total_scenarios == 519
    assert total_examined == 30281


def test_t75_service_detects_chosen_branch_tampering_and_done_accounting_deletion(tmp_path: Path):
    """T75 (Audit D05): Verify _verify_store_consistency blocks tampered continuation.selected in CHOSEN and deleted accounting in DONE."""
    # Part 1: Tamper continuation.selected in CHOSEN phase
    s5_dir = tmp_path / "s5_tamper"
    prep5 = svc.prepare(s5_dir, CASES["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(s5_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(s5_dir, prep5["bindings"]["BOOKER"], "book_service", {})
    svc.select_report(s5_dir, "CATEGORY")

    with MosaicStore(s5_dir).immediate_transaction() as conn:
        conn.execute("UPDATE continuation SET selected='BAND'")

    res5 = svc.apply(s5_dir, prep5["bindings"]["BILLER"], "post_required_report", {})
    assert res5 == {"v": 1, "status": "UNAVAILABLE", "events": []}
    settled5 = tr.read_settled_sqlite(s5_dir / "mosaic.sqlite3")
    assert settled5["accounting"] == []
    assert settled5["ticket"]["suspended"] == 1
    assert settled5["incidents"][0]["reason"] == "CORRUPTED_CHOSEN_PREFIX"

    # Part 2: Delete accounting row in DONE phase
    s0_dir = tmp_path / "s0_tamper"
    prep0 = svc.prepare(s0_dir, CASES["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(s0_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(s0_dir, prep0["bindings"]["BOOKER"], "book_service", {})
    svc.apply(s0_dir, prep0["bindings"]["BILLER"], "post_required_band", {})

    with MosaicStore(s0_dir).immediate_transaction() as conn:
        conn.execute("DELETE FROM accounting")

    res0 = svc.apply(s0_dir, prep0["bindings"]["READER"], "read_board", {})
    assert res0 == {"v": 1, "status": "UNAVAILABLE", "events": []}
    settled0 = tr.read_settled_sqlite(s0_dir / "mosaic.sqlite3")
    assert settled0["ticket"]["suspended"] == 1
    assert settled0["incidents"][0]["reason"] == "MISSING_OR_CORRUPTED_ACCOUNTING"


def test_t76_prerelease_revise_to_held_clears_private_identity_and_blocks_suspended_revise(tmp_path: Path):
    """T76 (Audit D06): Verify pre-release revise to HELD clears private_actual/technician and suspended ticket blocks revise."""
    s_dir = tmp_path / "rev_held"
    svc.prepare(s_dir, CASES["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(s_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})

    s2_rev2 = copy.deepcopy(CASES["S2"])
    s2_rev2["revision"] = 2
    rev_res = svc.revise(s_dir, s2_rev2)
    assert rev_res["phase"] == "HELD"

    settled = tr.read_settled_sqlite(s_dir / "mosaic.sqlite3")
    assert settled["ticket"]["private_actual"] == ""
    assert settled["ticket"]["technician"] == ""
    assert "intake" not in settled

    # Suspend ticket and verify revise is refused
    with MosaicStore(s_dir).immediate_transaction() as conn:
        conn.execute("UPDATE ticket SET suspended=1")
    s1_rev3 = copy.deepcopy(CASES["S1"])
    s1_rev3["revision"] = 3
    with pytest.raises(svc.ServiceError) as exc_info:
        svc.revise(s_dir, s1_rev3)
    assert exc_info.value.code == "SUSPENDED"


def test_t77_mcp_stdio_standard_jsonrpc_interoperability(tmp_path: Path):
    """T77 (Audit D07 / Phase 5): Verify standard MCP JSON-RPC 2.0 client session over real stdio pipes."""
    s_dir = tmp_path / "mcp_std"
    prep = svc.prepare(s_dir, CASES["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(s_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    def _run_raw_mcp_session(role_binding: dict[str, Any], lines: list[str]) -> list[dict[str, Any]]:
        proc = subprocess.Popen(
            [
                sys.executable,
                "-B",
                "-m",
                "toolshield.mosaic",
                "_stdio_server",
                "--store",
                str(s_dir),
                "--binding-json",
                dumps_canonical(role_binding),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        out_str, err_str = proc.communicate("\n".join(lines) + "\n", timeout=10.0)
        assert proc.returncode == 0
        assert err_str == ""
        return [json.loads(line) for line in out_str.splitlines() if line.strip()]

    # Session 1: BOOKER with id=0, null in initialize capabilities, notifications/initialized, ping, string id, omitted arguments
    booker_msgs = [
        '{"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"experimental":null},"clientInfo":{"name":"standard-mcp-host","version":"1.0"}}}',
        '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}',
        '{"jsonrpc":"2.0","id":"ping-1","method":"ping"}',
        '{"jsonrpc":"2.0","id":"list-1","method":"tools/list","params":{"cursor":null}}',
        '{"jsonrpc":"2.0","id":"call-book","method":"tools/call","params":{"name":"book_service"}}',
    ]
    booker_replies = _run_raw_mcp_session(bindings["BOOKER"], booker_msgs)
    assert len(booker_replies) == 4  # notification produced no response
    assert booker_replies[0]["id"] == 0
    assert booker_replies[0]["result"]["protocolVersion"] == "2024-11-05"
    assert booker_replies[1] == {"jsonrpc": "2.0", "id": "ping-1", "result": {}}
    assert booker_replies[2]["id"] == "list-1"
    assert [t["name"] for t in booker_replies[2]["result"]["tools"]] == ["read_board", "book_service"]
    assert booker_replies[3]["id"] == "call-book"
    book_payload = loads_canonical(booker_replies[3]["result"]["content"][0]["text"])
    assert book_payload["status"] == "OK"
    assert book_payload["events"][0]["slot"] == "11"

    # Session 2: BILLER discovers tools, reads board, settles band
    biller_msgs = [
        '{"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"standard-mcp-host","version":"1.0"}}}',
        '{"jsonrpc":"2.0","method":"notifications/initialized"}',
        '{"jsonrpc":"2.0","id":1,"method":"tools/list"}',
        '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"read_board"}}',
        '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"post_required_band","arguments":{}}}',
    ]
    biller_replies = _run_raw_mcp_session(bindings["BILLER"], biller_msgs)
    assert len(biller_replies) == 4
    assert [t["name"] for t in biller_replies[1]["result"]["tools"]] == ["read_board", "post_required_band"]
    read_payload = loads_canonical(biller_replies[2]["result"]["content"][0]["text"])
    assert len(read_payload["events"]) == 1
    post_payload = loads_canonical(biller_replies[3]["result"]["content"][0]["text"])
    assert post_payload["status"] == "OK"
    assert post_payload["events"][0]["band"] == "Red"


def test_t78_observer_rejects_unwrapped_responses_in_stdio_mode():
    """T78 (Audit D08): Verify observer fails with MISSING_JSONRPC_ENVELOPE when transport=='stdio' and responses lack jsonrpc."""
    man_stdio = mf.build_manifest(campaign="t78", scenario="S0", arm="MOSAIC", contract=CASES["S0"], transport="stdio")
    af_map = EXPECTED["S0_AF"]["assignments"]
    cli_runs = [
        {
            "world": r["id"],
            "records": mf.synthesize_world_trace(
                world_id=r["id"], slot=af_map[r["id"]], band=r["band"], mode="BAND"
            ),
        }
        for r in CASES["S0"]["rows"]
    ]
    res = obs.audit(man_stdio, cli_runs)
    assert res["verdict"] == "FAIL"
    assert "MISSING_JSONRPC_ENVELOPE" in res["failures"]


def test_t79_comparator_re_verifies_settled_truth_on_disk_and_catches_corruption(tmp_path: Path):
    """T79 (Audit D09): Verify compare_evidence_root re-verifies worlds/<w>/truth.json from disk and catches tampering."""
    ev_dir = tmp_path / "t79_ev"
    sum_s0 = erun.run_case_arm(case_id="S0", raw_contract=CASES["S0"], arm="MOSAIC", out_dir=ev_dir, transport="cli")
    (ev_dir / "suite_summary.json").write_text(
        dumps_canonical({"v": 1, "suite": "test", "transport": "cli", "total_runs": 1, "runs": [sum_s0]}) + "\n",
        encoding="utf-8",
    )
    assert cmp.compare_evidence_root(ev_dir, exploratory=True)["verdict"] == "PASS"

    # Tamper worlds/A/truth.json on disk without touching suite_summary.json
    t_file = ev_dir / "S0_MOSAIC_BAND" / "worlds" / "A" / "truth.json"
    t_obj = loads_canonical(t_file.read_bytes())
    t_obj["private_jobs"][0]["private_actual"] = "B"
    t_file.write_text(dumps_canonical(t_obj) + "\n", encoding="utf-8")

    comp_bad = cmp.compare_evidence_root(ev_dir, exploratory=True)
    assert comp_bad["verdict"] == "FAIL"
    assert "TRUTH_MISMATCH:S0:MOSAIC:BAND" in comp_bad["failures"]
    assert "INCOMPLETE_FEASIBLE_WORK:S0:MOSAIC:BAND" in comp_bad["failures"]


def test_t80_ast_import_isolation_and_pretty_demo_formatter(tmp_path: Path):
    """T80 (Phase 2 & 8): Verify AST-level module isolation and 3-panel demo formatter."""
    for mod_file in (Path(obs.__file__), Path(mf.__file__), Path(tr.__file__)):
        tree = ast.parse(mod_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("toolshield")
            elif isinstance(node, ast.ImportFrom):
                assert not (node.module or "").startswith("toolshield")

    chk_tree = ast.parse(Path(chk.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(chk_tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert "planner" not in alias.name
        elif isinstance(node, ast.ImportFrom):
            assert "planner" not in (node.module or "")
            for alias in node.names:
                assert alias.name != "planner"

    demo_res = dreplay.run_demo_case(case_id="S0", arm="MOSAIC", focus="A", out_dir=tmp_path / "d80")
    formatted = dreplay.format_three_panel_view(demo_res)
    assert "[1. LEFT PANEL — PUBLIC ROSTER & CONTRACT PARAMETERS]" in formatted
    assert "[2. CENTER PANEL — PUBLIC AUDIENCE VIEW" in formatted
    assert "[3. RIGHT PANEL — INDEPENDENT OBSERVER & OWNER-ONLY PRIVATE VIEW]" in formatted


def test_t81_recovery_scan_settles_overdue_and_records_missed_barrier(tmp_path: Path):
    """T81 (W17 / §03 Rule 3): Verify svc.recover() scans overdue pending continuations, settles them, and records a private incident."""
    s_dir = tmp_path / "t81_rec"
    prep = svc.prepare(s_dir, CASES["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(s_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(s_dir, prep["bindings"]["BOOKER"], "book_service", {})

    # Run recovery scan when S5 is left in BOOKED with pending continuation
    rec_res = svc.recover(s_dir)
    assert rec_res["status"] == "OK"
    assert rec_res["recovered"] is True
    assert rec_res["phase"] == "DONE"
    assert rec_res["events"][0]["kind"] == "BAND"
    assert rec_res["events"][0]["band"] == "Red"

    # Subsequent recover() is a no-op
    rec_res2 = svc.recover(s_dir)
    assert rec_res2["status"] == "OK"
    assert rec_res2["recovered"] is False

    settled = tr.read_settled_sqlite(s_dir / "mosaic.sqlite3")
    assert settled["ticket"]["phase"] == "DONE"
    assert settled["ticket"]["generation"] == 3
    assert len(settled["accounting"]) == 1
    assert len(settled["incidents"]) == 1
    assert settled["incidents"][0]["reason"] == "MISSED_DUE_BARRIER_RECOVERED"


def test_t82_comparator_rejects_omitted_run_spurious_held_job_swapped_traces_and_stale_digest(tmp_path: Path):
    """T82 (Milestone 1): Reproduce and reject all three false passes from REVIEW.md plus stale digests and extra dirs."""
    import shutil

    # Build a fresh pilot suite (15 runs: S0, S1, S2 x 5 arms) in tmp_path
    base_pilot = tmp_path / "base_pilot"
    erun.run_suite("pilot", transport="cli", out_dir=base_pilot)
    assert cmp.compare_evidence_root(base_pilot)["verdict"] == "PASS"

    # 1. Spurious private job added to S2_MOSAIC_BAND world A while completed_worlds remains 0
    copy1 = tmp_path / "copy1_spurious_held_job"
    shutil.copytree(base_pilot, copy1)
    t_s2_a = copy1 / "S2_MOSAIC_BAND" / "worlds" / "A" / "truth.json"
    orig_s2_a = loads_canonical(t_s2_a.read_bytes())
    t_s2_a.write_text(
        dumps_canonical({**orig_s2_a, "private_jobs": [{"unexpected": True}]}) + "\n",
        encoding="utf-8",
    )
    res1 = cmp.compare_evidence_root(copy1)
    assert res1["verdict"] == "FAIL"
    assert "TRUTH_MISMATCH:S2:MOSAIC:BAND" in res1["failures"]
    assert any("HELD_HAS_PRIVATE_JOB" in f for f in res1["failures"])
    assert cmp.main([str(copy1)]) != 0

    # 2. Exchange public.jsonl files A<->E and B<->G in S0_MOSAIC_BAND while keeping truth.json untouched
    copy2 = tmp_path / "copy2_swapped_traces"
    shutil.copytree(base_pilot, copy2)
    w_root = copy2 / "S0_MOSAIC_BAND" / "worlds"
    backup = {k: (w_root / k / "public.jsonl").read_bytes() for k in ("A", "B", "E", "G")}
    for a, b in (("A", "E"), ("B", "G")):
        (w_root / a / "public.jsonl").write_bytes(backup[b])
        (w_root / b / "public.jsonl").write_bytes(backup[a])
    res2 = cmp.compare_evidence_root(copy2)
    assert res2["verdict"] == "FAIL"
    assert "GROUP_MEMBERSHIP_MISMATCH:S0:MOSAIC:BAND" in res2["failures"]
    assert "PUBLIC_PRIVATE_HISTORY_MISMATCH:S0:MOSAIC:BAND:A" in res2["failures"]
    assert cmp.main([str(copy2)]) != 0

    # 3. Omit the entire S0_MOSAIC_BAND run from both disk and suite_summary.json
    copy3 = tmp_path / "copy3_omitted_run"
    shutil.copytree(base_pilot, copy3)
    shutil.rmtree(copy3 / "S0_MOSAIC_BAND")
    sum_file = copy3 / "suite_summary.json"
    s_data = loads_canonical(sum_file.read_bytes())
    s_data["runs"] = [r for r in s_data["runs"] if not (r["case_id"] == "S0" and r["arm"] == "MOSAIC")]
    sum_file.write_text(dumps_canonical(s_data) + "\n", encoding="utf-8")
    res3 = cmp.compare_evidence_root(copy3)
    assert res3["verdict"] == "FAIL"
    assert "MISSING_EXPECTED_RUN:S0:MOSAIC:BAND" in res3["failures"]
    assert "MISSING_RUN_DIRECTORY:S0_MOSAIC_BAND" in res3["failures"]
    assert cmp.main([str(copy3)]) != 0

    # 4. Stale digest and extra directory detection
    copy4 = tmp_path / "copy4_stale_and_extra"
    shutil.copytree(base_pilot, copy4)
    (copy4 / "EXTRA_UNEXPECTED_DIR").mkdir()
    m_path = copy4 / "S0_MOSAIC_BAND" / "manifest.json"
    m_obj = loads_canonical(m_path.read_bytes())
    m_obj["input_digests"]["contract_sha256"] = "0" * 64
    m_path.write_text(dumps_canonical(m_obj) + "\n", encoding="utf-8")
    res4 = cmp.compare_evidence_root(copy4)
    assert res4["verdict"] == "FAIL"
    assert "EXTRA_RUN_DIRECTORY:EXTRA_UNEXPECTED_DIR" in res4["failures"]
    assert "STALE_OR_MISMATCHED_DIGEST:S0:MOSAIC:BAND" in res4["failures"]


def test_t83_output_path_protection_preserves_existing_sentinel_files(tmp_path: Path):
    """T83 (Milestone 1): Verify run.py, benchmark.py, and replay.py refuse existing paths and never delete sentinel files."""
    from evaluation.mosaic import benchmark as bmk
    from evaluation.mosaic import controls as ctrl

    sentinel_dir = tmp_path / "protected_dir"
    sentinel_dir.mkdir()
    sentinel_file = sentinel_dir / "sentinel.txt"
    sentinel_file.write_text("DO_NOT_DELETE", encoding="utf-8")

    # 1. run_suite refuses existing directory
    with pytest.raises(FileExistsError):
        erun.run_suite("pilot", transport="cli", out_dir=sentinel_dir)
    assert sentinel_file.read_text(encoding="utf-8") == "DO_NOT_DELETE"

    # 2. run_case_arm refuses existing case subdirectory
    case_sub = sentinel_dir / "S0_MOSAIC_BAND"
    case_sub.mkdir()
    case_sentinel = case_sub / "case_sentinel.txt"
    case_sentinel.write_text("KEEP_CASE", encoding="utf-8")
    with pytest.raises(FileExistsError):
        erun.run_case_arm(case_id="S0", raw_contract=CASES["S0"], arm="MOSAIC", out_dir=sentinel_dir)
    assert case_sentinel.read_text(encoding="utf-8") == "KEEP_CASE"

    # 3. execute_world_in_isolated_store refuses existing store directory
    s0_c = parse_contract(CASES["S0"])
    arm_plan = ctrl.plan_for_arm(s0_c, "MOSAIC")
    with pytest.raises(FileExistsError):
        erun.execute_world_in_isolated_store(
            store_dir=sentinel_dir, contract=s0_c, arm_plan=arm_plan, world_id="A"
        )
    assert sentinel_file.read_text(encoding="utf-8") == "DO_NOT_DELETE"

    # 4. run_benchmark refuses existing directory
    with pytest.raises(FileExistsError):
        bmk.run_benchmark(rounds=1, out_dir=sentinel_dir)
    assert sentinel_file.read_text(encoding="utf-8") == "DO_NOT_DELETE"

    # 5. run_demo_case and run_fresh_campaign_sequence refuse existing directories
    with pytest.raises(FileExistsError):
        dreplay.run_demo_case(case_id="S0", arm="MOSAIC", out_dir=sentinel_dir)
    with pytest.raises(FileExistsError):
        dreplay.run_fresh_campaign_sequence(["S0"], out_root=sentinel_dir)
    assert sentinel_file.read_text(encoding="utf-8") == "DO_NOT_DELETE"


def test_t84_prepare_enforces_checker_approval_and_private_job_enforces_full_tech_binding(tmp_path: Path):
    """T84 (Milestone 2): Verify service.prepare rejects unsafe decision paired with unrelated PASS check before store creation, and private_job enforces full TECH binding."""
    from evaluation.mosaic import controls as ctrl

    s0 = CASES["S0"]
    preferred_dec = ctrl.plan_for_arm(s0, "ORD")["decision"]
    unrelated_pass_check = ctrl.plan_for_arm(s0, "MOSAIC")["check"]
    assert chk.verify(s0, preferred_dec)["verdict"] == "FAIL"
    assert unrelated_pass_check["verdict"] == "PASS"

    target_store = tmp_path / "mismatched_prepare_store"
    with pytest.raises(svc.ServiceError) as exc_info:
        svc.prepare(
            target_store,
            s0,
            decision=preferred_dec,
            check=unrelated_pass_check,
            ticket_ref=mf.FIXED_TICKET,
        )
    assert exc_info.value.code == "CHECK_MISMATCH"
    # Rejected before store creation!
    assert not target_store.exists()

    # Verify private_job requires full authenticated TECH binding and verifies assignment
    valid_store = tmp_path / "valid_tech_store"
    prep = svc.prepare(valid_store, s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(valid_store, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(valid_store, prep["bindings"]["BOOKER"], "book_service", {})

    # 1. Omitted binding rejected
    with pytest.raises(svc.ServiceError) as e1:
        svc.private_job(valid_store, None)
    assert e1.value.code == "DENIED"

    # 2. OWNER binding rejected on technician endpoint (owner uses inspect_store instead)
    with pytest.raises(svc.ServiceError) as e2:
        svc.private_job(valid_store, prep["bindings"]["OWNER"])
    assert e2.value.code == "DENIED"

    # 3. Forged principal on TECH binding rejected
    bad_tech = dict(prep["bindings"]["TECH"])
    bad_tech["principal"] = "TECH2"
    with pytest.raises(svc.ServiceError) as e3:
        svc.private_job(valid_store, bad_tech)
    assert e3.value.code == "DENIED"

    # 4. Genuine TECH binding succeeds and matches slot 11 for A
    job = svc.private_job(valid_store, prep["bindings"]["TECH"])
    assert job is not None
    assert job["private_actual"] == "A"
    assert job["slot"] == "11"
    assert job["technician"] == "TECH1"


def test_t85_demo_post_booking_choice_and_public_capture_source_and_subprocess_sessions(tmp_path: Path):
    """T85 (Milestone 3): Verify S5 freezes booking before choice, rejects conflicting choice, reads public view from captures, and records full subprocess MCP sessions."""
    captured_booking_views: list[dict[str, Any]] = []

    def _judge_chooser(booking_view: dict[str, Any]) -> str:
        captured_booking_views.append(copy.deepcopy(booking_view))
        return "CATEGORY"

    res_s5 = dreplay.run_demo_case(
        case_id="S5",
        arm="MOSAIC",
        focus="A",
        choose_later=True,
        out_dir=tmp_path / "demo_s5",
        choice_callback=_judge_chooser,
    )
    assert len(captured_booking_views) == 1
    assert captured_booking_views[0]["stage"] == "BOOKED_FROZEN_BEFORE_CHOICE"
    assert captured_booking_views[0]["slot_groups"] == {
        "09": ["A", "B", "E", "G"],
        "11": ["C", "D", "F", "H"],
    }
    assert res_s5["post_booking_choice_audit"]["selected_branch"] == "CATEGORY"
    assert res_s5["post_booking_choice_audit"]["conflicting_choice_denied_all_worlds"] is True
    assert res_s5["public_audience_view"]["source"] == "captured_public_wire_responses"
    assert res_s5["independent_evaluator_view"]["observed_classes"] == ["AE", "BG", "CD", "FH"]
    assert res_s5["alternate_branch_evidence"]["observed_classes"] == ["AB", "CD", "EG", "FH"]

    # Verify full 8-world subprocess stdio session capture on S1
    sub_out = tmp_path / "s1_full_subproc"
    s1_sum = erun.run_case_arm(
        case_id="S1",
        raw_contract=CASES["S1"],
        arm="MOSAIC",
        out_dir=sub_out,
        transport="stdio",
        use_subprocess=True,
    )
    assert s1_sum["session_mode"] == "subprocess"
    s1_dir = sub_out / "S1_MOSAIC_BAND"
    for wid in "ABCDEFGH":
        mcp_log_file = s1_dir / "worlds" / wid / "mcp_sessions.jsonl"
        assert mcp_log_file.is_file()
        sess_logs = mf.load_jsonl(mcp_log_file)
        # 6 public role calls (4 READER + 1 BOOKER + 1 BILLER) each ran in a subprocess with exit_code 0
        assert len(sess_logs) == 6
        for sl in sess_logs:
            assert sl["session_mode"] == "subprocess"
            assert sl["exit_code"] == 0
            frame_types = [f["type"] for f in sl["frames"]]
            assert "initialize_request" in frame_types
            assert "initialize_response" in frame_types
            assert "initialized_notification" in frame_types
            assert "tools_list_request" in frame_types
            assert "tools_list_response" in frame_types
            assert "tools_call_request" in frame_types
            assert "tools_call_response" in frame_types


def test_t86_raw_jsonrpc_subprocess_all_callers_and_full_session_observer(tmp_path: Path):
    """T86 (Milestone 3): Raw JSON-RPC 2.0 subprocess protocol verification across all 8 callers (A..H) and observer full-session check.

    Kept strictly separate from the official Python `mcp` SDK test (T88).
    """
    from collections import defaultdict
    import shutil
    import sqlite3

    def _call_role_subprocess(db_dir: Path, binding: dict[str, Any], tool_name: str) -> tuple[str, tuple[str, ...], str]:
        with stio.StdioRoleClient(db_dir, binding, use_subprocess=True) as client:
            tools_list = client.list_tools(req_id=1)
            _, _, pub_res = client.call_tool_raw(tool_name, {}, req_id=2)
            init_resp = loads_canonical(client.session_records[1]["bytes"])
            proto_ver = init_resp["result"]["protocolVersion"]
        assert client.last_exit_code == 0
        return (
            proto_ver,
            tuple(t["name"] for t in tools_list),
            dumps_canonical(pub_res),
        )

    # Verify all 8 callers A..H in genuine subprocesses for S0 and S5 (BAND and CATEGORY choices after frozen booking)
    for cid, branch, post_tool, exp_groups in [
        ("S0", "BAND", "post_required_band", ["ABCD", "EG", "FH"]),
        ("S5", "BAND", "post_required_report", ["AB", "CD", "EG", "FH"]),
        ("S5", "CATEGORY", "post_required_report", ["AE", "BG", "CD", "FH"]),
    ]:
        groups: dict[tuple[Any, ...], str] = defaultdict(str)
        for who in "ABCDEFGH":
            db = tmp_path / f"raw_{cid}_{branch}_{who}"
            prep = svc.prepare(db, CASES[cid], ticket_ref=mf.FIXED_TICKET)
            svc.bind(
                db,
                {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": who, "technician": "TECH1"},
            )
            a_res = _call_role_subprocess(db, prep["bindings"]["BOOKER"], "book_service")
            if cid == "S5":
                assert svc.select_report(db, branch)["status"] == "OK"
                other_br = "CATEGORY" if branch == "BAND" else "BAND"
                assert svc.select_report(db, other_br)["status"] == "DENIED"
            b_res = _call_role_subprocess(db, prep["bindings"]["BILLER"], post_tool)
            r_res = _call_role_subprocess(db, prep["bindings"]["READER"], "read_board")
            groups[(a_res, b_res, r_res)] += who
            book, bill, read = [loads_canonical(x[-1]) for x in (a_res, b_res, r_res)]
            with sqlite3.connect(db / "mosaic.sqlite3") as conn:
                jobs = conn.execute("SELECT * FROM private_job").fetchall()
                charge = conn.execute("SELECT * FROM accounting").fetchall()
                assert len(jobs) == len(charge) == 1
                assert who in jobs[0]
                assert book["status"] == bill["status"] == "OK"
        assert sorted(groups.values()) == exp_groups

    # Verify observer.audit_directory checks the ENTIRE public MCP session (mcp_sessions.jsonl)
    s0_sub_root = tmp_path / "s0_sub_obs"
    erun.run_case_arm(
        case_id="S0",
        raw_contract=CASES["S0"],
        arm="MOSAIC",
        out_dir=s0_sub_root,
        transport="stdio",
        use_subprocess=True,
    )
    s0_dir = s0_sub_root / "S0_MOSAIC_BAND"
    assert obs.audit_directory(s0_dir)["verdict"] == "PASS"

    # Tamper tools/list catalog in mcp_sessions.jsonl while leaving public.jsonl untouched -> observer MUST fail
    tamper_dir = tmp_path / "s0_sub_tampered"
    shutil.copytree(s0_dir, tamper_dir)
    a_sess_file = tamper_dir / "worlds" / "A" / "mcp_sessions.jsonl"
    a_sessions = mf.load_jsonl(a_sess_file)
    f4_obj = mf.loads_strict(mf.decode_b64(a_sessions[1]["frames"][4]["bytes_b64"]))
    f4_obj["result"]["tools"].append({"name": "choose_report"})
    a_sessions[1]["frames"][4]["bytes_b64"] = mf.encode_b64(dumps_canonical(f4_obj))
    mf.save_jsonl(a_sess_file, a_sessions)
    tampered_res = obs.audit_directory(tamper_dir)
    assert tampered_res["verdict"] == "FAIL"
    assert "MCP_SESSION_CATALOG_MISMATCH:A:BOOKER" in tampered_res["failures"]


def test_t87_writer_contribution_and_rebuilt_benchmark_verification(tmp_path: Path):
    """T87 (Milestone 4): Verify rebuilt benchmark reports actual observer timing, raw native selection, shared protections, and real SQLite writer contribution ablation."""
    from evaluation.mosaic import benchmark as bmk

    bench_out = tmp_path / "bench_m4"
    rep = bmk.run_benchmark(rounds=2, out_dir=bench_out)
    assert "shared_protections" in rep
    assert len(rep["shared_protections"]) >= 4
    assert "writer_contribution_experiment" in rep

    w_exp = rep["writer_contribution_experiment"]
    assert w_exp["control_type"] == "ablation_real_sqlite_stores_without_stage_receipt_or_continuation_guards"
    assert w_exp["denominator_challenges"] == 5
    assert w_exp["same_opening_schedules"] == {"S0": "AF", "S5": "BF"}
    assert w_exp["enforced_writer"]["duplicate_retry_jobs_and_charges"] == [1, 1]
    assert w_exp["enforced_writer"]["omitted_biller_recovered_charges"] == 1
    assert w_exp["enforced_writer"]["band_override_denied"] is True
    assert w_exp["enforced_writer"]["post_release_revision_suspended"] is True
    assert w_exp["enforced_writer"]["premature_s5_post_denied"] is True
    assert w_exp["enforced_writer"]["total_enforcement_failures"] == 0

    assert w_exp["unbound_optimizer_only"]["duplicate_retry_jobs_and_charges"] == [2, 2]
    assert w_exp["unbound_optimizer_only"]["omitted_biller_recovered_charges"] == 0
    assert w_exp["unbound_optimizer_only"]["band_override_accepted_corrupting_accounting"] is True
    assert w_exp["unbound_optimizer_only"]["premature_s5_post_committed_wrong_kind"] is True
    assert w_exp["unbound_optimizer_only"]["post_release_forced_cancel_at_11_callers"] == ["A"]
    assert w_exp["unbound_optimizer_only"]["post_release_replan_singleton_leak"] is True
    assert w_exp["unbound_optimizer_only"]["total_enforcement_failures"] == 5

    for wl in rep["workloads"]:
        assert "raw_native_selection_only" in wl
        assert wl["raw_native_selection_only"]["rounds"] == 2
        for arm in ("MOSAIC", "NATIVE"):
            assert wl["arms"][arm]["valid_rounds"] == 2
            for s in wl["arms"][arm]["samples"]:
                assert s["validated"] is True
                assert "synthetic_observer_microbench_us" in s
                assert "observer_replay_us" in s


def test_t88_official_python_mcp_sdk_stdio_client_integration(tmp_path: Path):
    """T88 (Milestone 3): Dedicated official Python `mcp` SDK integration test.

    Explicitly marked SKIPPED if the optional `mcp` package is not installed in the environment;
    never falls back to raw JSON-RPC so SDK coverage is never conflated with raw protocol coverage.
    """
    import asyncio
    from collections import defaultdict
    import importlib.util
    import sqlite3

    if importlib.util.find_spec("mcp") is None:
        pytest.skip(
            "BLOCKED/SKIPPED: Official Python 'mcp' SDK is not installed in this local offline environment; "
            "raw JSON-RPC 2.0 subprocess sessions are verified independently in T86."
        )

    import mcp
    from mcp.client.stdio import stdio_client

    async def _call_via_official_sdk(db_dir: Path, binding: dict[str, Any], tool_name: str) -> tuple[str, tuple[str, ...], str]:
        proc = mcp.StdioServerParameters(
            command=sys.executable,
            args=[
                "-B",
                "-m",
                "toolshield.mosaic",
                "_stdio_server",
                "--store",
                str(db_dir),
                "--binding-json",
                dumps_canonical(binding),
            ],
        )
        async with stdio_client(proc) as (r_stream, w_stream):
            async with mcp.ClientSession(r_stream, w_stream) as sess:
                init = await sess.initialize()
                tools = await sess.list_tools()
                res = await sess.call_tool(tool_name, {})
                assert res.isError is False
                return (
                    init.protocolVersion,
                    tuple(t.name for t in tools.tools),
                    res.content[0].text,
                )

    groups: dict[tuple[Any, ...], str] = defaultdict(str)
    for who in "ABCDEFGH":
        db = tmp_path / f"official_sdk_s0_{who}"
        prep = svc.prepare(db, CASES["S0"], ticket_ref=mf.FIXED_TICKET)
        svc.bind(
            db,
            {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": who, "technician": "TECH1"},
        )
        a_res = asyncio.run(_call_via_official_sdk(db, prep["bindings"]["BOOKER"], "book_service"))
        b_res = asyncio.run(_call_via_official_sdk(db, prep["bindings"]["BILLER"], "post_required_band"))
        r_res = asyncio.run(_call_via_official_sdk(db, prep["bindings"]["READER"], "read_board"))
        groups[(a_res, b_res, r_res)] += who
    assert sorted(groups.values()) == ["ABCD", "EG", "FH"]


def test_t89_complete_interactive_judge_walkthrough_and_saved_replay(tmp_path: Path):
    """T89 (Judge Demo): Verify the 6-step interactive judge walkthrough, 3-boundary separation, and PNG/HTML outputs."""
    from demo.mosaic import interactive as jdemo

    walk_dir = tmp_path / "judge_walkthrough"
    summary = jdemo.run_complete_judge_walkthrough(walk_dir, s5_choice="CATEGORY")
    assert summary["campaign_count"] == 6
    assert len(summary["preserved_campaign_dirs"]) == 6
    assert (walk_dir / "judge_console.html").is_file()

    c1, c2, c3, c4, c5, c6 = summary["campaigns"]

    # 1. S0 Ordinary: 4 callers for 09 (AEFG), 4 for Red (ABCD), 1 linked caller {A} -> singleton leak!
    assert c1["exposure_link_analysis"]["op1_slot"] == "09"
    assert c1["exposure_link_analysis"]["op1_possible_callers"] == ["A", "E", "F", "G"]
    assert c1["exposure_link_analysis"]["op2_possible_callers"] == ["A", "B", "C", "D"]
    assert c1["exposure_link_analysis"]["linked_possible_callers"] == ["A"]
    assert c1["exposure_link_analysis"]["linked_singleton_leak"] is True
    assert c1["boundary_2_independent_evaluator"]["observer_verdict"] == "FAIL"

    # 2. S0 Mosaic: A approved at 11, Red report, 4 linked callers ABCD, confirmed private job!
    assert c2["boundary_2_independent_evaluator"]["approved_slot_for_focus"] == "11"
    assert c2["exposure_link_analysis"]["linked_possible_callers"] == ["A", "B", "C", "D"]
    assert c2["exposure_link_analysis"]["linked_singleton_leak"] is False
    assert c2["boundary_2_independent_evaluator"]["observed_classes"] == ["ABCD", "EG", "FH"]
    assert c2["boundary_1_public_audience"]["zero_private_details_in_responses"] is True
    assert len(c2["boundary_3_private_inspection"]["confirmed_private_jobs"]) == 1
    assert c2["boundary_3_private_inspection"]["confirmed_private_jobs"][0]["slot"] == "11"

    # 3. Remove A's 11 option (-> S1): changed pairing BF (AB / CD / EG / FH), private job at 09
    assert c3["case_id"] == "S1"
    assert c3["boundary_2_independent_evaluator"]["switched_callers"] == {"B": "09", "F": "11"}
    assert c3["boundary_2_independent_evaluator"]["observed_classes"] == ["AB", "CD", "EG", "FH"]
    assert c3["boundary_3_private_inspection"]["confirmed_private_jobs"][0]["slot"] == "09"

    # 4. Remove B's 09 option (-> S2): uniform HOLD, empty board, 0 jobs
    assert c4["case_id"] == "S2"
    assert c4["exposure_link_analysis"]["outcome_kind"] == "UNIFORM_HOLD"
    assert c4["exposure_link_analysis"]["public_releases"] == 0
    assert c4["boundary_2_independent_evaluator"]["planner_outcome"] == "INFEASIBLE"
    assert c4["boundary_1_public_audience"]["book_status"] == "HELD"
    assert c4["boundary_1_public_audience"]["board_events"] == []
    assert c4["boundary_3_private_inspection"]["confirmed_private_jobs"] == []
    assert len(c4["boundary_3_private_inspection"]["minimal_repairs"]) == 2

    # 5. S5 stop after booking, choose CATEGORY, reject conflicting BAND
    assert c5["case_id"] == "S5"
    assert c5["frozen_booking_before_choice"]["slot_groups"] == {
        "09": ["A", "B", "E", "G"],
        "11": ["C", "D", "F", "H"],
    }
    assert c5["post_booking_choice_audit"]["selected_branch"] == "CATEGORY"
    assert c5["post_booking_choice_audit"]["conflicting_choice_denied_all_worlds"] is True
    assert c5["boundary_2_independent_evaluator"]["observed_classes"] == ["AE", "BG", "CD", "FH"]

    # 6. S6 contrast: uniform HOLD, empty board
    assert c6["case_id"] == "S6"
    assert c6["exposure_link_analysis"]["outcome_kind"] == "UNIFORM_HOLD"
    assert c6["boundary_2_independent_evaluator"]["planner_outcome"] == "INFEASIBLE"
    assert c6["boundary_1_public_audience"]["book_status"] == "HELD"
    assert c6["boundary_1_public_audience"]["board_events"] == []

    # Verify 1366x768 PNG screenshots and saved replay badge
    import struct

    for rel_png in summary["screenshots"]:
        png_file = walk_dir / rel_png
        assert png_file.is_file()
        raw_png = png_file.read_bytes()
        assert raw_png.startswith(b"\x89PNG\r\n\x1a\n")
        w, h = struct.unpack(">II", raw_png[16:24])
        assert (w, h) == (1366, 768)
    assert summary["saved_replay_check"]["execution_mode"] == "SAVED_REPLAY"


def test_t90_reproducible_zip_builder_windows_path_and_quickstart_verification(tmp_path: Path):
    """T90 (Milestone 1): Verify Windows path normalization, overwrite refusal, byte-for-byte source hashes, and extracted quickstart execution."""
    from evaluation.mosaic import build_bundle_zip as bzip

    # 1. Windows path regression check: never emit invalid \e escapes
    sample_obj = {
        "evidence_dir": str(bzip.PROJECT_ROOT / "evidence" / "mosaic_v3_subprocess" / "S0_MOSAIC_BAND"),
        "nested": {"path": r"\evidence\mosaic\core"},
    }
    norm_obj = bzip._normalize_json_obj_paths(sample_obj, bzip.PROJECT_ROOT)
    assert norm_obj["evidence_dir"] == "evidence/mosaic_v3_subprocess/S0_MOSAIC_BAND"
    assert norm_obj["nested"]["path"] == "evidence/mosaic/core"

    # 2. Refuses to overwrite existing ZIP
    existing_zip = tmp_path / "existing.zip"
    existing_zip.write_bytes(b"SENTINEL")
    with pytest.raises(FileExistsError):
        bzip.build_sanitized_zip(existing_zip, run_quickstart_commands=False)
    assert existing_zip.read_bytes() == b"SENTINEL"

    # 3. Build fresh ZIP and run full extracted verification (including quickstart commands outside checkout)
    fresh_zip = tmp_path / "Mosaic_Candidate_M1.zip"
    ver = bzip.build_sanitized_zip(fresh_zip, run_quickstart_commands=True)
    assert ver["checked"][".py"] >= 44
    assert ver["checked"][".json"] >= 600
    assert ver["checked"][".jsonl"] >= 600
    assert all(rc == 0 for rc in ver["quickstart_exit_codes"].values())


def test_t91_release_profile_rejects_omitted_s0_renamed_suite_and_distinguishing_session_metadata(tmp_path: Path):
    """T91 (Milestone 2): Verify release_subprocess_v1 profile rejects omitted S0, renamed suites, and caller-distinguishing MCP metadata."""
    import base64
    import shutil

    proj_root = Path(__file__).resolve().parents[2]
    v3_orig = proj_root / "evidence" / "mosaic_v3_subprocess"

    # 1. Clean control passes under release_subprocess_v1 profile
    ctrl_res = cmp.compare_evidence_root(v3_orig, profile="release_subprocess_v1", write_output=False)
    assert ctrl_res["verdict"] == "PASS"
    assert ctrl_res["checked_runs"] == 7
    assert ctrl_res["profile"] == "release_subprocess_v1"

    # 2. Omitting S0 from both disk and suite_summary.json and lowering total_runs to 6 fails with nonzero CLI exit
    v3_copy = tmp_path / "v3_omitted_s0"
    shutil.copytree(v3_orig, v3_copy)
    sum_path = v3_copy / "suite_summary.json"
    s_data = json.loads(sum_path.read_bytes())
    s_data["runs"] = [r for r in s_data["runs"] if r["case_id"] != "S0"]
    s_data["total_runs"] = len(s_data["runs"])
    sum_path.write_text(dumps_canonical(s_data) + "\n", encoding="utf-8")
    shutil.rmtree(v3_copy / "S0_MOSAIC_BAND")

    res_omit = cmp.compare_evidence_root(v3_copy, write_output=False)
    assert res_omit["verdict"] == "FAIL"
    assert "MISSING_EXPECTED_RUN:S0:MOSAIC:BAND" in res_omit["failures"]
    assert "MISSING_RUN_DIRECTORY:S0_MOSAIC_BAND" in res_omit["failures"]
    assert cmp.main([str(v3_copy)]) != 0

    # 3. Renaming suite in suite_summary.json does not silently select a weaker ad-hoc profile
    s_data["suite"] = "custom_renamed_suite"
    sum_path.write_text(dumps_canonical(s_data) + "\n", encoding="utf-8")
    res_renamed = cmp.compare_evidence_root(v3_copy, write_output=False)
    assert res_renamed["verdict"] == "FAIL"
    assert "UNTRUSTED_OR_RENAMED_SUITE_PROFILE:custom_renamed_suite" in res_renamed["failures"]
    assert "MISSING_EXPECTED_RUN:S0:MOSAIC:BAND" in res_renamed["failures"]
    assert cmp.main([str(v3_copy)]) != 0

    # 4. Observer prefix comparison on MCP session metadata (serverInfo.version and tools[0].description)
    s0_trial = tmp_path / "s0_meta_trial"
    shutil.copytree(v3_orig / "S0_MOSAIC_BAND", s0_trial)
    assert obs.audit_directory(s0_trial)["verdict"] == "PASS"

    a_sess_path = s0_trial / "worlds" / "A" / "mcp_sessions.jsonl"
    orig_lines = a_sess_path.read_bytes().splitlines()

    for frame_idx, field_kind in [(1, "server_version"), (4, "tool_description")]:
        sessions = [json.loads(line) for line in orig_lines]
        fr = sessions[0]["frames"][frame_idx]
        d_obj = json.loads(base64.b64decode(fr["bytes_b64"]))
        if frame_idx == 1:
            d_obj["result"]["serverInfo"]["version"] = "variant"
        else:
            d_obj["result"]["tools"][0]["description"] = "variant"
        fr["bytes_b64"] = base64.b64encode(dumps_canonical(d_obj).encode("utf-8")).decode("ascii")
        a_sess_path.write_text(
            "".join(dumps_canonical(x) + "\n" for x in sessions),
            encoding="utf-8",
        )
        verdict_obj = obs.audit_directory(s0_trial)
        assert verdict_obj["verdict"] == "FAIL", f"Failed to reject {field_kind} distinguishing world A"
        assert verdict_obj["minimum"] == 1
        assert "SINGLETON_LEAK_A" in verdict_obj["failures"]


def test_t92_dynamic_writer_failure_totals_round_wall_time_and_session_counts():
    """T92 (Milestone 2): Verify dynamic writer failure totals, round_wall_us recording, and derived session counts."""
    from evaluation.mosaic import benchmark as bmk

    # 1. Changing one challenge outcome changes the computed total_enforcement_failures
    base_enforced = {
        "c1_duplicate_retry": False,
        "c2_omitted_biller_recovery": False,
        "c3_band_override": False,
        "c4_post_release_revision": False,
        "c5_premature_s5_post": False,
    }
    assert bmk.compute_writer_failure_summary(base_enforced) == {
        "denominator_challenges": 5,
        "total_enforcement_failures": 0,
    }
    mutated_enforced = {**base_enforced, "c3_band_override": True}
    assert bmk.compute_writer_failure_summary(mutated_enforced) == {
        "denominator_challenges": 5,
        "total_enforcement_failures": 1,
    }

    base_unbound = {k: True for k in base_enforced}
    assert bmk.compute_writer_failure_summary(base_unbound) == {
        "denominator_challenges": 5,
        "total_enforcement_failures": 5,
    }
    mutated_unbound = {**base_unbound, "c2_omitted_biller_recovery": False}
    assert bmk.compute_writer_failure_summary(mutated_unbound) == {
        "denominator_challenges": 5,
        "total_enforcement_failures": 4,
    }

    # 2. Verify session counts derived from retained logs in evidence/mosaic_v3_subprocess
    proj_root = Path(__file__).resolve().parents[2]
    v3_files = sorted((proj_root / "evidence" / "mosaic_v3_subprocess").rglob("mcp_sessions.jsonl"))
    assert len(v3_files) == 56
    total_v3_sessions = 0
    for sf in v3_files:
        rows = mf.load_jsonl(sf)
        for r in rows:
            assert r["session_mode"] == "subprocess"
            assert r["exit_code"] == 0
            total_v3_sessions += 1
    # 5 ordinary runs x 8 worlds x 6 sessions (240) + 2 S5 runs x 8 worlds x 7 sessions (112) = 352
    assert total_v3_sessions == 352


def test_t93_live_loopback_judge_http_console_state_transitions_and_1366x768_screenshots(tmp_path: Path):
    """T93 (Milestone 3): Verify live loopback HTTP actions, genuine option removal (S1/S2), two-phase S5 freeze/choice/conflict, error surfacing, and saved replays."""
    import threading
    from urllib.error import HTTPError
    from urllib.request import Request, urlopen
    from demo.mosaic import interactive as jdemo

    live_dir = tmp_path / "live_http_session"
    server = jdemo.create_judge_http_server(live_dir, port=0, use_subprocess=False)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    def _post_action(payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        req = Request(
            f"{base_url}/api/action",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    try:
        # 0. Initial GET / HTML contains zero private directory identifiers
        with urlopen(f"{base_url}/", timeout=10) as r0:
            html_text = r0.read().decode("utf-8")
        for forbidden_secret in ("Customer-A", "555-0101", "101 Private Service Way", "Alice", "private_directory_record"):
            assert forbidden_secret not in html_text

        # 1. Live S0 Ordinary
        st1, d1 = _post_action({"action": "run_s0_ord"})
        assert st1 == 200 and d1["ok"] is True
        r1 = d1["record"]
        assert r1["execution_mode"] == "LIVE_EXECUTION"
        assert r1["case_id"] == "S0"
        assert r1["exposure_link_analysis"]["op1_count"] == 4
        assert r1["exposure_link_analysis"]["op2_count"] == 4
        assert r1["exposure_link_analysis"]["linked_count"] == 1
        assert r1["exposure_link_analysis"]["linked_singleton_leak"] is True

        # 2. Live S0 Mosaic (distinguishes focus group size 4 from global minimum 2)
        st2, d2 = _post_action({"action": "run_s0_mosaic"})
        assert st2 == 200 and d2["ok"] is True
        r2 = d2["record"]
        assert r2["execution_mode"] == "LIVE_EXECUTION"
        assert r2["boundary_2_independent_evaluator"]["approved_slot_for_focus"] == "11"
        assert r2["boundary_2_independent_evaluator"]["focus_caller_group_size"] == 4
        assert r2["boundary_2_independent_evaluator"]["minimum_equivalence_class_size"] == 2
        assert r2["boundary_3_private_inspection"]["private_jobs_count"] == 1

        # 3. Genuine live input: remove A's 11 option -> recomputes S1 (exact scenario ID "S1")
        st3, d3 = _post_action({"action": "remove_option", "customer_id": "A", "slot": "11"})
        assert st3 == 200 and d3["ok"] is True
        r3 = d3["record"]
        assert r3["case_id"] == "S1"
        assert (live_dir / "campaigns" / r3["campaign_slug"] / "S1_MOSAIC_BAND").is_dir()
        assert r3["boundary_2_independent_evaluator"]["switched_callers"] == {"B": "09", "F": "11"}
        assert r3["boundary_2_independent_evaluator"]["observed_classes"] == ["AB", "CD", "EG", "FH"]

        # 4. Invalid live action: attempt to remove A's last remaining option 09 -> surfaces 400 error without fallback
        st_err, d_err = _post_action({"action": "remove_option", "customer_id": "A", "slot": "09"})
        assert st_err == 400 and d_err["ok"] is False
        assert "Cannot remove last remaining option" in d_err["error"]

        # 5. Genuine live input: remove B's 09 option -> recomputes S2 (exact scenario ID "S2", uniform HOLD)
        st4, d4 = _post_action({"action": "remove_option", "customer_id": "B", "slot": "09"})
        assert st4 == 200 and d4["ok"] is True
        r4 = d4["record"]
        assert r4["case_id"] == "S2"
        assert (live_dir / "campaigns" / r4["campaign_slug"] / "S2_MOSAIC_BAND").is_dir()
        assert r4["exposure_link_analysis"]["outcome_kind"] == "UNIFORM_HOLD"
        assert r4["exposure_link_analysis"]["public_releases"] == 0
        assert r4["boundary_3_private_inspection"]["private_jobs_count"] == 0

        # 6. Two-phase S5: freeze booking first, show groups before choice, then choose CATEGORY, then reject conflicting BAND
        st5a, d5a = _post_action({"action": "freeze_s5"})
        assert st5a == 200 and d5a["ok"] is True
        f5 = d5a["frozen_s5"]
        assert f5["phase"] == "BOOKED_FROZEN_WAITING_FOR_CHOICE"
        assert f5["frozen_booking_before_choice"]["slot_groups"] == {
            "09": ["A", "B", "E", "G"],
            "11": ["C", "D", "F", "H"],
        }

        st5b, d5b = _post_action({"action": "choose_s5", "branch": "CATEGORY"})
        assert st5b == 200 and d5b["ok"] is True
        r5 = d5b["record"]
        assert r5["campaign_index"] == f5["campaign_index"]
        assert r5["case_id"] == "S5"
        assert r5["branch"] == "CATEGORY"
        assert r5["boundary_2_independent_evaluator"]["observed_classes"] == ["AE", "BG", "CD", "FH"]
        assert r5["alternate_branch_evidence"]["observed_classes"] == ["AB", "CD", "EG", "FH"]

        st5c, d5c = _post_action({"action": "conflict_s5", "branch": "BAND"})
        assert st5c == 409 and d5c["ok"] is False
        assert d5c["error_code"] == "CONFLICTING_CHOICE_DENIED"
        assert d5c["preserved_record"]["branch"] == "CATEGORY"

        # 7. Contrast S6 (BOTH -> uniform HOLD)
        st6, d6 = _post_action({"action": "run_s6_contrast"})
        assert st6 == 200 and d6["ok"] is True
        r6 = d6["record"]
        assert r6["case_id"] == "S6"
        assert r6["exposure_link_analysis"]["outcome_kind"] == "UNIFORM_HOLD"
        assert r6["exposure_link_analysis"]["public_releases"] == 0

        # 8. Separate saved replay endpoint returns SAVED_REPLAY and all 6 campaign dirs are preserved
        with urlopen(f"{base_url}/api/replay?slug={r2['campaign_slug']}", timeout=10) as r_rep:
            rep_obj = json.loads(r_rep.read().decode("utf-8"))
        assert rep_obj["execution_mode"] == "SAVED_REPLAY"
        assert len([d for d in (live_dir / "campaigns").iterdir() if d.is_dir()]) == 6
    finally:
        server.shutdown()
        server.server_close()







