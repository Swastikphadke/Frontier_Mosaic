"""Verification tests T59-T67 for Tier B extensions: EITHER, BOTH, choose, minimal repair, and campaign controls (W26-W31)."""
from __future__ import annotations

import json
from pathlib import Path
import threading

from demo.mosaic import replay as dreplay
from evaluation.mosaic import compare as cmp
from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import inspect as insp
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"
EXPECTED_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "expected.json"


def _load_fixtures() -> tuple[dict, dict]:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))["hand_labels"]
    return cases, expected


def test_t59_s5_af_fails_and_bf_passes_both_separate_choices():
    """T59 (X): S5 AF check then BF with both separate choices -> AF fails E alone, BF passes exact groups §10."""
    cases, expected = _load_fixtures()
    s5 = parse_contract(cases["S5"])
    af_map = expected["S0_AF"]["assignments"]
    bf_map = expected["S5_EITHER_BF"]["assignments"]

    # 1. AF fails on S5 at 09/X leaving E alone
    wit_af = pln.explain_witness(s5, af_map)
    assert wit_af is not None
    assert wit_af["branch"] == "CATEGORY"
    assert wit_af["members"] == ["E"]
    assert wit_af["size"] == 1

    # 2. Planner and checker select BF (16 examined, 2 feasible: BF and BH)
    dec_s5 = pln.select(s5)
    assert dec_s5["outcome"] == "READY"
    assert dec_s5["examined"] == 16
    assert dec_s5["feasible"] == 2
    assert {a["id"]: a["slot"] for a in dec_s5["plan"]["assignments"]} == bf_map
    assert chk.verify(s5, dec_s5)["verdict"] == "PASS"


def test_t60_s6_held_and_s6_positive_joint_example(tmp_path: Path):
    """T60 (X): S6 and aligned positive joint example §10 -> HELD no job, then AF one BOTH after BOOK."""
    cases, expected = _load_fixtures()

    # 1. S6 is INFEASIBLE (16 examined, 0 feasible -> HELD, 0 jobs)
    d6 = pln.select(cases["S6"])
    assert d6["outcome"] == "INFEASIBLE"
    assert d6["examined"] == 16
    assert d6["feasible"] == 0
    assert chk.verify(cases["S6"], d6)["verdict"] == "PASS"

    sum_s6 = erun.run_case_arm(
        case_id="S6",
        raw_contract=cases["S6"],
        arm="MOSAIC",
        out_dir=tmp_path / "s6",
        transport="stdio",
        branch="BOTH",
    )
    assert sum_s6["completed_worlds"] == 0
    assert sum_s6["replay_verdict"] == "PASS"

    # 2. Aligned positive joint example S6_POSITIVE (ABCD all X, EFGH all Y, mode BOTH) -> AF, 8/8 completed
    d6_pos = pln.select(cases["S6_POSITIVE"])
    assert d6_pos["outcome"] == "READY"
    assert {a["id"]: a["slot"] for a in d6_pos["plan"]["assignments"]} == expected["S0_AF"]["assignments"]
    assert chk.verify(cases["S6_POSITIVE"], d6_pos)["verdict"] == "PASS"

    sum_pos = erun.run_case_arm(
        case_id="S6_POSITIVE",
        raw_contract=cases["S6_POSITIVE"],
        arm="MOSAIC",
        out_dir=tmp_path / "s6_pos",
        transport="stdio",
        branch="BOTH",
    )
    assert sum_pos["completed_worlds"] == 8
    assert sum_pos["replay_verdict"] == "PASS"


def test_t61_s5_post_before_choice_choose_category_twice_then_band_conflict(tmp_path: Path):
    """T61 (X): S5 A before choice try post, choose CATEGORY twice then BAND -> Post DENIED, one CHOSEN CATEGORY, conflict denied, settle X once."""
    cases, _ = _load_fixtures()
    store_dir = tmp_path / "t61"
    prep = svc.prepare(store_dir, cases["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    svc.apply(store_dir, bindings["BOOKER"], "book_service", {})

    # 1. Try post_required_report before owner choice -> DENIED
    r_early = svc.apply(store_dir, bindings["BILLER"], "post_required_report", {})
    assert r_early == {"v": 1, "status": "DENIED", "events": []}

    # 2. Choose CATEGORY twice -> idempotent CHOSEN CATEGORY
    c1 = svc.select_report(store_dir, "CATEGORY")
    c2 = svc.select_report(store_dir, "CATEGORY")
    assert c1 == c2
    assert c1 == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 2, "kind": "CHOSEN", "report": "CATEGORY"}],
    }

    # 3. Try conflicting choice BAND -> DENIED
    c_conflict = svc.select_report(store_dir, "BAND")
    assert c_conflict == {"v": 1, "status": "DENIED", "events": []}

    # 4. Settle report via BILLER -> emits CATEGORY X once
    r_post = svc.apply(store_dir, bindings["BILLER"], "post_required_report", {})
    assert r_post == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 3, "kind": "CATEGORY", "category": "X"}],
    }

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["ticket"]["generation"] == 3
    assert len(settled["accounting"]) == 1
    assert settled["accounting"][0]["category"] == "X"


def test_t62_s5_omit_choice_and_post_advance_due_twice(tmp_path: Path):
    """T62 (X): S5 A omit choice and post, advance twice -> CHOSEN BAND then Red once, generation 3."""
    cases, _ = _load_fixtures()
    store_dir = tmp_path / "t62"
    prep = svc.prepare(store_dir, cases["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    d1 = svc.advance_due(store_dir)
    assert d1 == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 3, "kind": "BAND", "band": "Red"}],
    }
    d2 = svc.advance_due(store_dir)
    assert d2 == d1

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["ticket"]["generation"] == 3
    assert [h["kind"] for h in settled["history"]] == ["BOOKED", "CHOSEN", "BAND"]
    assert settled["history"][1]["report"] == "BAND"
    assert len(settled["accounting"]) == 1
    assert settled["accounting"][0]["band"] == "Red"


def test_t63_s5_race_owner_category_and_due_plus_restart_after_chosen(tmp_path: Path):
    """T63 (X): S5 race owner CATEGORY and due, restart after CHOSEN -> Winner preserved, exactly one matching final report."""
    cases, _ = _load_fixtures()

    # Part 1: Race owner choose(CATEGORY) and advance_due()
    for idx in range(4):
        store_dir = tmp_path / f"t63_race_{idx}"
        prep = svc.prepare(store_dir, cases["S5"], ticket_ref=mf.FIXED_TICKET)
        svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
        svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

        barrier = threading.Barrier(2)

        def _owner() -> None:
            barrier.wait()
            svc.select_report(store_dir, "CATEGORY")

        def _due() -> None:
            barrier.wait()
            svc.advance_due(store_dir)

        t1 = threading.Thread(target=_owner)
        t2 = threading.Thread(target=_due)
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        # Ensure report settles if owner won the lock before due
        svc.advance_due(store_dir)
        settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
        assert settled["ticket"]["phase"] == "DONE"
        assert settled["ticket"]["generation"] == 3
        assert len(settled["accounting"]) == 1
        chosen_branch = settled["history"][1]["report"]
        assert chosen_branch in {"BAND", "CATEGORY"}
        assert tr.verify_truth(
            settled,
            contract=cases["S5"],
            expected_world="A",
            expected_slot="09",
            expected_branch=chosen_branch,
        )["verdict"] == "PASS"

    # Part 2: Restart after CHOSEN CATEGORY, then advance_due settles CATEGORY X
    store_restart = tmp_path / "t63_restart"
    prep2 = svc.prepare(store_restart, cases["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_restart, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_restart, prep2["bindings"]["BOOKER"], "book_service", {})
    svc.select_report(store_restart, "CATEGORY")

    # Recovery due sweep preserves CHOSEN CATEGORY and emits X
    res_due = svc.advance_due(store_restart)
    assert res_due["events"][0]["kind"] == "CATEGORY"
    assert res_due["events"][0]["category"] == "X"


def test_t64_s5_choose_unknown_or_request_both_via_biller_denied(tmp_path: Path):
    """T64 (X): S5 choose UNKNOWN or request both via biller -> Denied, no added event or stage."""
    cases, _ = _load_fixtures()
    store_dir = tmp_path / "t64"
    prep = svc.prepare(store_dir, cases["S5"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]
    svc.apply(store_dir, bindings["BOOKER"], "book_service", {})

    # 1. Owner chooses UNKNOWN
    assert svc.select_report(store_dir, "UNKNOWN") == {"v": 1, "status": "DENIED", "events": []}

    # 2. Biller tries to call choose_report or pass {"report": "BOTH"} or call post_required_band
    with stio.StdioRoleClient(store_dir, bindings["BILLER"], use_subprocess=False) as biller:
        _, _, r1 = biller.call_tool_raw("choose_report", {})
        assert r1 == {"v": 1, "status": "DENIED", "events": []}
        _, _, r2 = biller.call_tool_raw("post_required_report", {"report": "BOTH"})
        assert r2 == {"v": 1, "status": "DENIED", "events": []}
        _, _, r3 = biller.call_tool_raw("post_required_band", {})
        assert r3 == {"v": 1, "status": "DENIED", "events": []}

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["ticket"]["generation"] == 1
    assert len(settled["history"]) == 1


def test_t65_h6_and_generated_either_cases_matched_schedules(tmp_path: Path):
    """T65 (X): H6 and generated EITHER cases, matched schedules -> Independent parity on both branches with same opening mapping."""
    heldout = gen.build_heldout_cases()
    h6 = heldout["H6"]
    dec_h6 = pln.select(h6)
    assert chk.verify(h6, dec_h6)["verdict"] == "PASS"

    for br in ("BAND", "CATEGORY"):
        s_h6 = erun.run_case_arm(
            case_id="H6",
            raw_contract=h6,
            arm="MOSAIC",
            out_dir=tmp_path / f"h6_{br}",
            transport="stdio",
            branch=br,
        )
        assert s_h6["replay_verdict"] == "PASS"
        assert s_h6["completed_worlds"] == 8

    # Generated EITHER cases across sizes 4, 6, 8
    for n in (4, 6, 8):
        for j in range(5):
            c_either = gen.generate_seeded_case(n=n, j=j, base_seed=270100, mode="EITHER")
            d_m = pln.select(c_either)
            ver = chk.verify(c_either, d_m)
            assert ver["verdict"] == "PASS"


def test_t66_s2_private_repair_with_catalog_a11_and_b09():
    """T66 (X): S2 private repair with catalog A11 and B09 -> Both one-edge restorations verified, original unchanged."""
    cases, expected = _load_fixtures()
    s2 = parse_contract(cases["S2"])
    orig_sha = s2.sha256()

    repairs = insp.find_minimal_repairs(
        s2,
        candidate_catalog=[
            {"id": "A", "slot": "11", "cost": 1},
            {"id": "B", "slot": "09", "cost": 2},
        ],
    )
    assert repairs["original_unchanged_sha256"] == orig_sha
    assert s2.sha256() == orig_sha
    assert len(repairs["minimal_restorations"]) == 2

    # First restoration (cost 2, worst 1): restore A:11 -> gives AF
    r0 = repairs["minimal_restorations"][0]
    assert r0["restored_edges"] == [{"id": "A", "slot": "11", "cost": 1}]
    assert {a["id"]: a["slot"] for a in r0["decision"]["plan"]["assignments"]} == expected["S0_AF"]["assignments"]
    assert r0["check"]["verdict"] == "PASS"

    # Second restoration (cost 3, worst 2): restore B:09 -> gives BF
    r1 = repairs["minimal_restorations"][1]
    assert r1["restored_edges"] == [{"id": "B", "slot": "09", "cost": 2}]
    assert {a["id"]: a["slot"] for a in r1["decision"]["plan"]["assignments"]} == expected["S1_BF"]["assignments"]
    assert r1["check"]["verdict"] == "PASS"


def test_t67_fresh_operator_controls_s0_then_s1_then_s2(tmp_path: Path):
    """T67 (X): Fresh operator controls S0 then S1 then S2 -> AF, BF, hold, separate evidence and immutable history."""
    seq = dreplay.run_fresh_campaign_sequence(
        ["S0", "S1", "S2"], out_root=tmp_path / "campaigns", transport="stdio"
    )
    assert seq["isolated_stores_verified"] is True
    assert len(seq["campaigns"]) == 3

    c0, c1, c2 = seq["campaigns"]
    assert c0["owner_private_view"]["decision_outcome"] == "READY"
    assert c0["owner_private_view"]["plan"]["total"] == 2  # AF
    assert c1["owner_private_view"]["decision_outcome"] == "READY"
    assert c1["owner_private_view"]["plan"]["total"] == 3  # BF
    assert c1["comparison_arm"]["arm"] == "FIXED"
    assert c1["comparison_arm"]["outcome"] == "INFEASIBLE"
    assert c2["owner_private_view"]["decision_outcome"] == "INFEASIBLE"
    assert c2["public_audience_view"]["status"] == "HELD"
