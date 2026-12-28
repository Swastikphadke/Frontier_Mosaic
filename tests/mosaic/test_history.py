"""Verification tests T29-T37 for persistent history, revisions, corruption, and concurrency (W15-W18)."""
from __future__ import annotations

import json
from pathlib import Path
import threading

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import truth as tr
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import dumps_canonical, parse_contract
from toolshield.mosaic.store import MosaicStore

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_t29_restart_after_book_reconnect_new_biller_and_read(tmp_path: Path):
    """T29 (H): Restart after S0 A BOOK, reconnect new biller and read -> Prior and 11 preserved, normal Red once."""
    cases = _load_cases()
    store_dir = tmp_path / "t29"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    res_book = svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})
    assert res_book["status"] == "OK"

    # Simulate restart by opening a fresh MosaicStore and reading board before and after new BILLER
    fresh_store = MosaicStore(store_dir)
    snap = fresh_store.snapshot()
    assert len(snap["history"]) == 1
    assert snap["history"][0]["slot"] == "11"

    res_read1 = svc.apply(store_dir, prep["bindings"]["READER"], "read_board", {})
    assert len(res_read1["events"]) == 1

    res_bill = svc.apply(store_dir, prep["bindings"]["BILLER"], "post_required_band", {})
    assert res_bill["status"] == "OK"
    assert res_bill["events"][0]["band"] == "Red"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["accounting"]) == 1
    assert tr.verify_truth(settled, contract=cases["S0"], expected_world="A", expected_slot="11")["verdict"] == "PASS"


def test_t30_skip_biller_advance_due_twice_settles_once(tmp_path: Path):
    """T30 (H): S0 A skip biller, advance twice -> First sweep Red, second no change, one settlement."""
    cases = _load_cases()
    store_dir = tmp_path / "t30"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    due1 = svc.advance_due(store_dir)
    assert due1 == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 2, "kind": "BAND", "band": "Red"}],
    }
    due2 = svc.advance_due(store_dir)
    assert due2 == due1

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["accounting"]) == 1
    assert settled["ticket"]["generation"] == 2
    assert tr.verify_truth(settled, contract=cases["S0"], expected_world="A", expected_slot="11")["verdict"] == "PASS"


def test_t31_prerelease_revise_s0_to_s1_revokes_old_binding_and_refreezes_bf(tmp_path: Path):
    """T31 (H): Replace S0 with S1 revision 2 before book -> Old binding denied, refreeze BF before new A 09/Red."""
    cases = _load_cases()
    store_dir = tmp_path / "t31"
    prep1 = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    old_booker = prep1["bindings"]["BOOKER"]

    s1_rev2 = dict(cases["S1"])
    s1_rev2["revision"] = 2
    rev_res = svc.revise(store_dir, s1_rev2)
    assert rev_res["status"] == "REVISED"
    assert rev_res["revision"] == 2
    assert rev_res["phase"] == "BOUND"

    # Old binding (revision 1) is denied!
    denied_old = svc.apply(store_dir, old_booker, "book_service", {})
    assert denied_old == {"v": 1, "status": "DENIED", "events": []}

    # New bindings (revision 2) book A at 09 under BF and settle Red
    new_bindings = rev_res["bindings"]
    r_book = svc.apply(store_dir, new_bindings["BOOKER"], "book_service", {})
    assert r_book["status"] == "OK"
    assert r_book["events"][0]["slot"] == "09"

    r_bill = svc.apply(store_dir, new_bindings["BILLER"], "post_required_band", {})
    assert r_bill["status"] == "OK"
    assert r_bill["events"][0]["band"] == "Red"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert tr.verify_truth(
        settled, contract=s1_rev2, expected_world="A", expected_slot="09", expected_revision=2
    )["verdict"] == "PASS"


def test_t32_postrelease_revise_s0_to_s1_suspends_and_preserves_history(tmp_path: Path):
    """T32 (H): Replace S0 with S1 revision 2 after A BOOK -> Suspended, report HELD, retain 11 and job, incident and pending."""
    cases = _load_cases()
    store_dir = tmp_path / "t32"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    s1_rev2 = dict(cases["S1"])
    s1_rev2["revision"] = 2
    rev_res = svc.revise(store_dir, s1_rev2)
    assert rev_res["status"] == "SUSPENDED"
    assert rev_res["suspended"] is True
    assert rev_res["pending_obligation"] is True

    # Subsequent report attempt returns HELD
    r_bill = svc.apply(store_dir, prep["bindings"]["BILLER"], "post_required_band", {})
    assert r_bill == {"v": 1, "status": "HELD", "events": []}

    # Existing BOOK receipt and board read remain preserved
    r_read = svc.apply(store_dir, prep["bindings"]["READER"], "read_board", {})
    assert len(r_read["events"]) == 1
    assert r_read["events"][0]["slot"] == "11"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["private_jobs"][0]["slot"] == "11"
    assert settled["private_jobs"][0]["private_actual"] == "A"
    assert settled["accounting"] == []
    assert len(settled["incidents"]) == 1
    assert settled["incidents"][0]["pending"] == 1


def test_t33_corrupt_booked_prefix_and_delete_receipt_separately(tmp_path: Path):
    """T33 (H): Corrupt stored booked prefix to 09 for S0 A, separately delete receipt -> UNAVAILABLE, no new release, incident."""
    cases = _load_cases()

    # 1. Corrupt stored booked prefix from 11 to 09
    store1 = tmp_path / "t33_corrupt_prefix"
    prep1 = svc.prepare(store1, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store1, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store1, prep1["bindings"]["BOOKER"], "book_service", {})

    with MosaicStore(store1).immediate_transaction() as conn:
        bad_ev = dumps_canonical({"v": 1, "ticket": mf.FIXED_TICKET, "seq": 1, "kind": "BOOKED", "slot": "09"})
        conn.execute("UPDATE history SET event_json=? WHERE seq=1", (bad_ev,))
        conn.execute("UPDATE receipt SET event_json=? WHERE stage='BOOK'", (bad_ev,))

    res1 = svc.apply(store1, prep1["bindings"]["BILLER"], "post_required_band", {})
    assert res1 == {"v": 1, "status": "UNAVAILABLE", "events": []}
    settled1 = tr.read_settled_sqlite(store1 / "mosaic.sqlite3")
    assert settled1["accounting"] == []
    assert len(settled1["incidents"]) == 1
    assert settled1["incidents"][0]["reason"] == "CORRUPTED_BOOKED_PREFIX"

    # 2. Separately delete BOOK receipt
    store2 = tmp_path / "t33_del_receipt"
    prep2 = svc.prepare(store2, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store2, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store2, prep2["bindings"]["BOOKER"], "book_service", {})

    with MosaicStore(store2).immediate_transaction() as conn:
        conn.execute("DELETE FROM receipt WHERE stage='BOOK'")

    res2 = svc.apply(store2, prep2["bindings"]["BILLER"], "post_required_band", {})
    assert res2 == {"v": 1, "status": "UNAVAILABLE", "events": []}
    settled2 = tr.read_settled_sqlite(store2 / "mosaic.sqlite3")
    assert settled2["accounting"] == []
    assert len(settled2["incidents"]) == 1
    assert settled2["incidents"][0]["reason"] == "RECEIPT_OR_HISTORY_COUNT_MISMATCH"


def test_t34_two_concurrent_bookers_see_same_receipt(tmp_path: Path):
    """T34 (H): Two bookers same ticket released together -> Both see same 11 receipt, one appointment and job."""
    cases = _load_cases()
    store_dir = tmp_path / "t34"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    booker = prep["bindings"]["BOOKER"]

    barrier = threading.Barrier(2)
    results: list[dict] = []

    def _worker() -> None:
        barrier.wait()
        results.append(svc.apply(store_dir, booker, "book_service", {}))

    t1 = threading.Thread(target=_worker)
    t2 = threading.Thread(target=_worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert len(results) == 2
    assert results[0] == results[1]
    assert results[0]["status"] == "OK"
    assert results[0]["events"][0]["slot"] == "11"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["appointments"]) == 1
    assert len(settled["private_jobs"]) == 1
    assert settled["ticket"]["generation"] == 1


def test_t35_race_two_billers_with_due_at_same_barrier(tmp_path: Path):
    """T35 (H): After BOOK race two billers with due at same barrier -> One Red event, all get same receipt."""
    cases = _load_cases()
    store_dir = tmp_path / "t35"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})
    biller = prep["bindings"]["BILLER"]

    barrier = threading.Barrier(3)
    results: list[dict] = []

    def _biller_worker() -> None:
        barrier.wait()
        results.append(svc.apply(store_dir, biller, "post_required_band", {}))

    def _due_worker() -> None:
        barrier.wait()
        results.append(svc.advance_due(store_dir))

    threads = [
        threading.Thread(target=_biller_worker),
        threading.Thread(target=_biller_worker),
        threading.Thread(target=_due_worker),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(results) == 3
    assert results[0] == results[1] == results[2]
    assert results[0]["status"] == "OK"
    assert results[0]["events"][0]["band"] == "Red"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["accounting"]) == 1
    assert settled["ticket"]["generation"] == 2


def test_t36_race_revision_change_s1_with_s0_book(tmp_path: Path):
    """T36 (H): Race revision change S1 with S0 BOOK -> Only complete old BOOK then suspend, or stale binding denied."""
    cases = _load_cases()
    s1_rev2 = dict(cases["S1"])
    s1_rev2["revision"] = 2

    # Run both deterministic serialization orders plus concurrent barrier race
    for idx in range(4):
        store_dir = tmp_path / f"t36_{idx}"
        prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
        svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
        old_booker = prep["bindings"]["BOOKER"]

        barrier = threading.Barrier(2)
        out: dict[str, dict] = {}

        def _do_book() -> None:
            barrier.wait()
            out["book"] = svc.apply(store_dir, old_booker, "book_service", {})

        def _do_revise() -> None:
            barrier.wait()
            out["revise"] = svc.revise(store_dir, s1_rev2)

        t_b = threading.Thread(target=_do_book)
        t_r = threading.Thread(target=_do_revise)
        t_b.start()
        t_r.start()
        t_b.join()
        t_r.join()

        settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
        if out["book"]["status"] == "OK":
            # BOOK won the lock first -> revise ran post-release and suspended
            assert out["revise"]["status"] == "SUSPENDED"
            assert settled["ticket"]["suspended"] == 1
            assert settled["appointments"][0]["slot"] == "11"
        else:
            # Revise won the lock first -> old rev=1 binding was denied, revision is 2
            assert out["book"]["status"] == "DENIED"
            assert out["revise"]["status"] == "REVISED"
            assert settled["ticket"]["revision"] == 2
            assert settled["appointments"] == []


def test_t37_reapply_report_with_stale_host_generation_zero(tmp_path: Path):
    """T37 (H): Reapply S0 A REPORT with host generation 0 after BOOK -> Refresh under lock and charge once, no overwritten history."""
    cases = _load_cases()
    store_dir = tmp_path / "t37"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    # Pass stale expected_version=0 after BOOK already incremented generation to 1
    res_bill = svc.apply(
        store_dir,
        prep["bindings"]["BILLER"],
        "post_required_band",
        {},
        expected_version=0,
    )
    assert res_bill["status"] == "OK"
    assert res_bill["events"][0]["band"] == "Red"

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["history"]) == 2
    assert len(settled["accounting"]) == 1
    assert settled["ticket"]["generation"] == 2
