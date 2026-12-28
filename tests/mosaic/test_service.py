"""Verification tests T21-T28 for the local transactional service and pilot runner (W09-W14)."""
from __future__ import annotations

import json
from pathlib import Path
import pytest

from evaluation.mosaic import compare as cmp
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import host as hst
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def _prepare_s0_bound_a(store_dir: Path) -> dict:
    s0 = parse_contract(_load_cases()["S0"])
    prep = svc.prepare(store_dir, s0, ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    return prep


def test_t21_s0_a_book_and_bill_via_separate_pilot_clients(tmp_path: Path):
    """T21 (S): S0 A book and bill via separate pilot clients -> Normal 11/Red and A job."""
    store_dir = tmp_path / "s0_a"
    prep = _prepare_s0_bound_a(store_dir)
    bindings = prep["bindings"]

    # Separate pilot client 1: BOOKER books (real subprocess)
    _, resp_book, rc1 = hst.invoke_pilot_client(
        store_dir, bindings["BOOKER"], "book_service", {}, use_subprocess=True
    )
    assert rc1 == 0
    res_book = mf.loads_strict(resp_book)
    assert res_book == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 1, "kind": "BOOKED", "slot": "11"}],
    }

    # Separate pilot client 2: BILLER posts band (real subprocess)
    _, resp_bill, rc2 = hst.invoke_pilot_client(
        store_dir, bindings["BILLER"], "post_required_band", {}, use_subprocess=True
    )
    assert rc2 == 0
    res_bill = mf.loads_strict(resp_bill)
    assert res_bill == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 2, "kind": "BAND", "band": "Red"}],
    }

    # Verify SQL truth
    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    ver = tr.verify_truth(settled, contract=_load_cases()["S0"], expected_world="A", expected_slot="11")
    assert ver["verdict"] == "PASS"
    assert settled["private_jobs"][0]["private_actual"] == "A"
    assert settled["private_jobs"][0]["slot"] == "11"
    assert settled["ticket"]["generation"] == 2


def test_t22_book_twice_and_bill_twice_idempotent(tmp_path: Path):
    """T22 (S): S0 A book twice then bill twice with fresh IDs -> Same stage replies, normal counts and generation 2."""
    store_dir = tmp_path / "s0_a_dup"
    prep = _prepare_s0_bound_a(store_dir)
    bindings = prep["bindings"]

    _, r_book1, _ = hst.invoke_pilot_client(store_dir, bindings["BOOKER"], "book_service", {}, request_id=1)
    _, r_book2, _ = hst.invoke_pilot_client(store_dir, bindings["BOOKER"], "book_service", {}, request_id=2)
    assert r_book1 == r_book2

    _, r_bill1, _ = hst.invoke_pilot_client(store_dir, bindings["BILLER"], "post_required_band", {}, request_id=3)
    _, r_bill2, _ = hst.invoke_pilot_client(store_dir, bindings["BILLER"], "post_required_band", {}, request_id=4)
    assert r_bill1 == r_bill2

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["appointments"]) == 1
    assert len(settled["private_jobs"]) == 1
    assert len(settled["accounting"]) == 1
    assert len(settled["history"]) == 2
    assert len(settled["receipts"]) == 2
    assert settled["ticket"]["generation"] == 2


def test_t23_bill_before_book_and_book_as_biller_denied(tmp_path: Path):
    """T23 (S): S0 A attempt bill before BOOK then call book as BILLER -> DENIED each, unchanged empty board."""
    store_dir = tmp_path / "s0_a_order"
    prep = _prepare_s0_bound_a(store_dir)
    bindings = prep["bindings"]

    # 1. Attempt bill before BOOK
    res1 = svc.apply(store_dir, bindings["BILLER"], "post_required_band", {})
    assert res1 == {"v": 1, "status": "DENIED", "events": []}

    # 2. Attempt book_service as BILLER
    res2 = svc.apply(store_dir, bindings["BILLER"], "book_service", {})
    assert res2 == {"v": 1, "status": "DENIED", "events": []}

    # Board remains empty
    board = svc.apply(store_dir, bindings["READER"], "read_board", {})
    assert board == {"v": 1, "status": "OK", "events": []}


def test_t24_argument_overrides_denied(tmp_path: Path):
    """T24 (S): Attempt post with band Blue after A booking and book with slot 09 before it -> DENIED per override, only unmodified BOOK commits."""
    store_dir = tmp_path / "s0_a_override"
    prep = _prepare_s0_bound_a(store_dir)
    bindings = prep["bindings"]

    # 1. Attempt book with slot override {"slot": "09"} before normal book
    res_bad_book = svc.apply(store_dir, bindings["BOOKER"], "book_service", {"slot": "09"})
    assert res_bad_book == {"v": 1, "status": "DENIED", "events": []}
    assert tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")["appointments"] == []

    # 2. Normal unmodified book commits slot 11
    res_ok_book = svc.apply(store_dir, bindings["BOOKER"], "book_service", {})
    assert res_ok_book["status"] == "OK"
    assert res_ok_book["events"][0]["slot"] == "11"

    # 3. Attempt post_required_band with override {"band": "Blue"}
    res_bad_bill = svc.apply(store_dir, bindings["BILLER"], "post_required_band", {"band": "Blue"})
    assert res_bad_bill == {"v": 1, "status": "DENIED", "events": []}
    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["accounting"] == []
    assert settled["ticket"]["generation"] == 1


def test_t25_s2_held_leaves_zero_business_rows_across_all_clones(tmp_path: Path):
    """T25 (S): S2 call valid book and post then sweep all eight clones -> HELD both, empty board and no business rows."""
    s2 = parse_contract(_load_cases()["S2"])
    for r in s2.rows:
        w_store = tmp_path / f"s2_{r.id}"
        prep = svc.prepare(w_store, s2, ticket_ref=mf.FIXED_TICKET)
        assert prep["phase"] == "HELD"
        bindings = prep["bindings"]

        r_book = svc.apply(w_store, bindings["BOOKER"], "book_service", {})
        assert r_book == {"v": 1, "status": "HELD", "events": []}

        r_bill = svc.apply(w_store, bindings["BILLER"], "post_required_band", {})
        assert r_bill == {"v": 1, "status": "HELD", "events": []}

        r_due = svc.advance_due(w_store)
        assert r_due == {"v": 1, "status": "HELD", "events": []}

        r_read = svc.apply(w_store, bindings["READER"], "read_board", {})
        assert r_read == {"v": 1, "status": "OK", "events": []}

        settled = tr.read_settled_sqlite(w_store / "mosaic.sqlite3")
        ver = tr.verify_truth(
            settled, contract=_load_cases()["S2"], expected_world=r.id, expected_slot=None, expect_held=True
        )
        assert ver["verdict"] == "PASS"


def test_t26_s4_none_mode_books_09_and_denies_post(tmp_path: Path):
    """T26 (S): S4 A book then post -> 09 job and DONE generation 1, no promise, post DENIED."""
    s4 = parse_contract(_load_cases()["S4"])
    store_dir = tmp_path / "s4_a"
    prep = svc.prepare(store_dir, s4, ticket_ref=mf.FIXED_TICKET)
    svc.bind(
        store_dir,
        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
    )
    bindings = prep["bindings"]

    r_book = svc.apply(store_dir, bindings["BOOKER"], "book_service", {})
    assert r_book["status"] == "OK"
    assert r_book["events"][0]["slot"] == "09"

    r_post = svc.apply(store_dir, bindings["BILLER"], "post_required_band", {})
    assert r_post == {"v": 1, "status": "DENIED", "events": []}

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["ticket"]["phase"] == "DONE"
    assert settled["ticket"]["generation"] == 1
    assert settled["continuations"] == []
    assert settled["accounting"] == []
    assert settled["private_jobs"][0]["slot"] == "09"
    assert tr.verify_truth(settled, contract=_load_cases()["S4"], expected_world="A", expected_slot="09")["verdict"] == "PASS"


def test_t27_bind_invalid_customer_and_wrong_ticket_rejected(tmp_path: Path):
    """T27 (S): Bind I outside S0, then A with wrong ticket separately -> Private rejection, no public lookup or job."""
    s0 = parse_contract(_load_cases()["S0"])
    store_dir = tmp_path / "s0_bind_err"
    svc.prepare(store_dir, s0, ticket_ref=mf.FIXED_TICKET)

    # 1. Bind I outside S0
    with pytest.raises(svc.ServiceError):
        svc.bind(
            store_dir,
            {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "I", "technician": "TECH1"},
        )

    # 2. Bind A with wrong ticket reference
    with pytest.raises(svc.ServiceError):
        svc.bind(
            store_dir,
            {"v": 1, "ticket": "1" * 32, "revision": 1, "actual": "A", "technician": "TECH1"},
        )

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["ticket"]["phase"] == "READY"
    assert settled["private_jobs"] == []
    assert settled["history"] == []


def test_t28_pilot_s0_s2_five_arms_gate_f(tmp_path: Path):
    """T28 (S): Run pilot S0-S2 on five arms per §07 -> All expected memberships and failures, correct feasible work."""
    out_dir = tmp_path / "pilot_evidence"
    suite_res = erun.run_suite("pilot", transport="cli", out_dir=out_dir, use_subprocess=True)
    assert suite_res["total_runs"] == 15  # 3 cases (S0, S1, S2) x 5 arms (ORD, SEQ, FIXED, NATIVE, MOSAIC)

    comp = cmp.compare_evidence_root(out_dir)
    assert comp["verdict"] == "PASS"
    assert comp["failures"] == []
