"""Verification tests T07-T08 for the standalone private truth reader (W03)."""
from __future__ import annotations

import copy
import sqlite3
from pathlib import Path

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import truth as tr
from tests.mosaic.test_observer import _load_s0_contract


def _sample_settled_truth_s0_a() -> dict:
    book_ev = {"v": 1, "ticket": mf.FIXED_TICKET, "seq": 1, "kind": "BOOKED", "slot": "11"}
    band_ev = {"v": 1, "ticket": mf.FIXED_TICKET, "seq": 2, "kind": "BAND", "band": "Red"}
    return {
        "v": 1,
        "intake": {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"},
        "ticket": {
            "ref": mf.FIXED_TICKET,
            "revision": 1,
            "audience": "PUBLIC",
            "private_actual": "A",
            "technician": "TECH1",
            "phase": "DONE",
            "generation": 2,
            "next_seq": 3,
            "suspended": 0,
        },
        "appointments": [{"ticket": mf.FIXED_TICKET, "private_actual": "A", "slot": "11", "revision": 1}],
        "private_jobs": [
            {"ticket": mf.FIXED_TICKET, "private_actual": "A", "slot": "11", "technician": "TECH1", "revision": 1}
        ],
        "continuations": [
            {
                "ticket": mf.FIXED_TICKET,
                "revision": 1,
                "audience": "PUBLIC",
                "booked_slot": "11",
                "mode": "BAND",
                "selected": "BAND",
                "due_tick": 1,
                "state": "DONE",
            }
        ],
        "accounting": [{"ticket": mf.FIXED_TICKET, "band": "Red", "category": "", "revision": 1}],
        "history": [book_ev, band_ev],
        "receipts": [
            {"ticket": mf.FIXED_TICKET, "stage": "BOOK", "revision": 1, "generation": 1, "event": book_ev},
            {"ticket": mf.FIXED_TICKET, "stage": "REPORT", "revision": 1, "generation": 2, "event": band_ev},
        ],
        "incidents": [],
    }


def test_truth_never_imports_toolshield():
    """Private truth evaluator must not import toolshield runtime modules (§03, §07)."""
    source = Path(tr.__file__).read_text(encoding="utf-8")
    assert "toolshield" not in source


def test_t07_wrong_private_job_recipient_detected(tmp_path: Path):
    """T07 (Q): S0 AF A settled copy, change job recipient to B -> Truth fails, board still 11/Red."""
    contract, _ = _load_s0_contract()
    good = _sample_settled_truth_s0_a()
    res_good = tr.verify_truth(good, contract=contract, expected_world="A", expected_slot="11")
    assert res_good["verdict"] == "PASS"
    assert res_good["completed"] is True

    # Corrupt private_job recipient from A to B while public board history remains 11/Red
    corrupted = copy.deepcopy(good)
    corrupted["private_jobs"][0]["private_actual"] = "B"
    res_bad = tr.verify_truth(corrupted, contract=contract, expected_world="A", expected_slot="11")
    assert res_bad["verdict"] == "FAIL"
    assert res_bad["completed"] is False
    assert "PRIVATE_JOB_RECIPIENT_MISMATCH" in res_bad["mismatches"]
    # Public board still shows 11 and Red
    assert corrupted["history"][0]["slot"] == "11"
    assert corrupted["history"][1]["band"] == "Red"

    # Also verify read_settled_sqlite on an actual SQLite database file with the same corruption
    db_file = tmp_path / "settled.sqlite3"
    conn = sqlite3.connect(db_file)
    with conn:
        conn.executescript(
            """
            CREATE TABLE ticket (ref TEXT PRIMARY KEY, revision INTEGER, audience TEXT, private_actual TEXT, technician TEXT, phase TEXT, generation INTEGER, next_seq INTEGER, suspended INTEGER);
            CREATE TABLE appointment (ticket TEXT PRIMARY KEY, private_actual TEXT, slot TEXT, revision INTEGER);
            CREATE TABLE private_job (ticket TEXT PRIMARY KEY, private_actual TEXT, slot TEXT, technician TEXT, revision INTEGER);
            CREATE TABLE continuation (ticket TEXT PRIMARY KEY, revision INTEGER, audience TEXT, booked_slot TEXT, mode TEXT, selected TEXT, due_tick INTEGER, state TEXT);
            CREATE TABLE accounting (ticket TEXT PRIMARY KEY, band TEXT, category TEXT, revision INTEGER);
            CREATE TABLE history (ticket TEXT, seq INTEGER, kind TEXT, event_json TEXT);
            CREATE TABLE receipt (ticket TEXT, stage TEXT, revision INTEGER, generation INTEGER, event_json TEXT);
            CREATE TABLE incident (id INTEGER PRIMARY KEY AUTOINCREMENT, ticket TEXT, revision INTEGER, generation INTEGER, reason TEXT);
            """
        )
        conn.execute(
            "INSERT INTO ticket VALUES (?,?,?,?,?,?,?,?,?)",
            (mf.FIXED_TICKET, 1, "PUBLIC", "A", "TECH1", "DONE", 2, 3, 0),
        )
        conn.execute("INSERT INTO appointment VALUES (?,?,?,?)", (mf.FIXED_TICKET, "A", "11", 1))
        conn.execute("INSERT INTO private_job VALUES (?,?,?,?,?)", (mf.FIXED_TICKET, "B", "11", "TECH1", 1))
        conn.execute(
            "INSERT INTO continuation VALUES (?,?,?,?,?,?,?,?)",
            (mf.FIXED_TICKET, 1, "PUBLIC", "11", "BAND", "BAND", 1, "DONE"),
        )
        conn.execute("INSERT INTO accounting VALUES (?,?,?,?)", (mf.FIXED_TICKET, "Red", "", 1))
        for ev in good["history"]:
            conn.execute(
                "INSERT INTO history VALUES (?,?,?,?)",
                (mf.FIXED_TICKET, ev["seq"], ev["kind"], mf.dumps_canonical(ev)),
            )
        for rcp in good["receipts"]:
            conn.execute(
                "INSERT INTO receipt VALUES (?,?,?,?,?)",
                (mf.FIXED_TICKET, rcp["stage"], rcp["revision"], rcp["generation"], mf.dumps_canonical(rcp["event"])),
            )
    conn.close()

    from_db = tr.read_settled_sqlite(db_file)
    res_db = tr.verify_truth(from_db, contract=contract, expected_world="A", expected_slot="11")
    assert res_db["verdict"] == "FAIL"
    assert "PRIVATE_JOB_RECIPIENT_MISMATCH" in res_db["mismatches"]


def test_t08_delete_accounting_and_duplicate_receipt_separately():
    """T08 (Q): Delete accounting then separately duplicate captured receipt for A -> Truth fails count or linkage."""
    contract, _ = _load_s0_contract()
    good = _sample_settled_truth_s0_a()

    # 1. Delete accounting row
    no_acc = copy.deepcopy(good)
    no_acc["accounting"] = []
    res_no_acc = tr.verify_truth(no_acc, contract=contract, expected_world="A", expected_slot="11")
    assert res_no_acc["verdict"] == "FAIL"
    assert "ACCOUNTING_COUNT_MISMATCH" in res_no_acc["mismatches"]

    # 2. Separately duplicate receipt for A
    dup_rcp = copy.deepcopy(good)
    dup_rcp["receipts"].append(copy.deepcopy(good["receipts"][1]))
    res_dup_rcp = tr.verify_truth(dup_rcp, contract=contract, expected_world="A", expected_slot="11")
    assert res_dup_rcp["verdict"] == "FAIL"
    assert "RECEIPT_COUNT_MISMATCH" in res_dup_rcp["mismatches"]

    # 3. Replace REPORT receipt with a second BOOK receipt (same count=2, wrong linkage/duplicate stage)
    wrong_stage = copy.deepcopy(good)
    wrong_stage["receipts"][1] = copy.deepcopy(good["receipts"][0])
    res_wrong_stage = tr.verify_truth(wrong_stage, contract=contract, expected_world="A", expected_slot="11")
    assert res_wrong_stage["verdict"] == "FAIL"
    assert "DUPLICATE_RECEIPT_STAGE" in res_wrong_stage["mismatches"]
    assert "RECEIPT_STAGE_OR_GEN_MISMATCH" in res_wrong_stage["mismatches"]
