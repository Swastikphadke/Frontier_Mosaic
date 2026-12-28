"""Verification tests T38-T42 for fault injection, rollback, lock contention, and recovery (W17)."""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import threading
import time

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import truth as tr
from toolshield.mosaic import service as svc
from toolshield.mosaic.store import MosaicStore

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_t38_inject_exception_after_job_insert_before_book_commit(tmp_path: Path):
    """T38 (F): Inject exception after job insert before BOOK commit -> UNAVAILABLE, no job, promise or board event."""
    cases = _load_cases()
    store_dir = tmp_path / "t38"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})

    def _boom(hook_name: str, _conn: sqlite3.Connection) -> None:
        if hook_name == "after_job_before_book_commit":
            raise RuntimeError("injected pre-commit fault")

    res = svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {}, fault_hook=_boom)
    assert res == {"v": 1, "status": "UNAVAILABLE", "events": []}

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["appointments"] == []
    assert settled["private_jobs"] == []
    assert settled["continuations"] == []
    assert settled["history"] == []
    assert settled["receipts"] == []
    assert settled["ticket"]["phase"] == "BOUND"
    assert settled["ticket"]["generation"] == 0


def test_t39_fail_history_append_after_accounting_insert_rolls_back_and_retries_once(tmp_path: Path):
    """T39 (F): Fail history append after accounting insert -> UNAVAILABLE, keep BOOK only, retry settles once."""
    cases = _load_cases()
    store_dir = tmp_path / "t39"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    def _fail_history(hook_name: str, _conn: sqlite3.Connection) -> None:
        if hook_name == "after_accounting_before_history":
            raise RuntimeError("injected history append fault")

    res_fail = svc.apply(
        store_dir, prep["bindings"]["BILLER"], "post_required_band", {}, fault_hook=_fail_history
    )
    assert res_fail == {"v": 1, "status": "UNAVAILABLE", "events": []}

    mid = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert mid["accounting"] == []
    assert len(mid["history"]) == 1
    assert mid["ticket"]["phase"] == "BOOKED"
    assert mid["ticket"]["generation"] == 1

    # Retry without fault settles once
    res_ok = svc.apply(store_dir, prep["bindings"]["BILLER"], "post_required_band", {})
    assert res_ok["status"] == "OK"
    assert res_ok["events"][0]["band"] == "Red"

    final = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(final["accounting"]) == 1
    assert len(final["history"]) == 2
    assert final["ticket"]["generation"] == 2


def test_t40_terminate_adapter_after_report_commit_before_reply_reconnect_gets_receipt(tmp_path: Path):
    """T40 (F): Terminate adapter after REPORT commit before reply, reconnect -> ABSENT then Red receipt, no second accounting."""
    cases = _load_cases()
    store_dir = tmp_path / "t40"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    class AdapterTerminatedAfterCommit( BaseException ):
        pass

    def _kill_after_commit(hook_name: str, _conn: sqlite3.Connection) -> None:
        if hook_name == "after_report_commit_before_reply":
            raise AdapterTerminatedAfterCommit("adapter terminated after commit")

    absent_captured = False
    try:
        svc.apply(
            store_dir,
            prep["bindings"]["BILLER"],
            "post_required_band",
            {},
            fault_hook=_kill_after_commit,
        )
    except AdapterTerminatedAfterCommit:
        absent_captured = True

    assert absent_captured is True

    # Reconnect and retry -> returns stored Red receipt without creating a second accounting row
    res_retry = svc.apply(store_dir, prep["bindings"]["BILLER"], "post_required_band", {})
    assert res_retry == {
        "v": 1,
        "status": "OK",
        "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 2, "kind": "BAND", "band": "Red"}],
    }
    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["accounting"]) == 1
    assert len(settled["receipts"]) == 2
    assert settled["ticket"]["generation"] == 2


def test_t41_hold_competing_write_lock_over_timeout_then_release(tmp_path: Path):
    """T41 (F): Hold competing write lock over 1 s then release -> UNAVAILABLE, no partial stage, retry once."""
    cases = _load_cases()
    store_dir = tmp_path / "t41"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})

    lock_acquired = threading.Event()
    release_lock = threading.Event()

    def _hold_write_lock() -> None:
        conn = sqlite3.connect(store_dir / "mosaic.sqlite3", timeout=5.0, isolation_level=None)
        try:
            conn.execute("BEGIN IMMEDIATE")
            lock_acquired.set()
            release_lock.wait(timeout=3.0)
            conn.execute("ROLLBACK")
        finally:
            conn.close()

    holder = threading.Thread(target=_hold_write_lock)
    holder.start()
    lock_acquired.wait(timeout=2.0)

    # Attempt BOOK while competing write lock is held over the 1s busy timeout
    t0 = time.monotonic()
    res_locked = svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})
    elapsed = time.monotonic() - t0
    release_lock.set()
    holder.join()

    assert res_locked == {"v": 1, "status": "UNAVAILABLE", "events": []}
    assert elapsed >= 0.8  # Waited for busy timeout (~1s)

    mid = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert mid["appointments"] == []
    assert mid["private_jobs"] == []

    # After lock is released, retry succeeds once
    res_retry = svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})
    assert res_retry["status"] == "OK"
    assert res_retry["events"][0]["slot"] == "11"


def test_t42_stop_after_book_and_restart_due_dispatcher_at_tick_1(tmp_path: Path):
    """T42 (F): Stop after BOOK and restart due dispatcher at tick 1 -> One Red on recovery, pending cleared."""
    cases = _load_cases()
    store_dir = tmp_path / "t42"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    svc.apply(store_dir, prep["bindings"]["BOOKER"], "book_service", {})

    # Verify continuation is PENDING before recovery sweep
    before = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert before["continuations"][0]["state"] == "PENDING"

    # Restart due dispatcher at tick 1
    due_res = svc.advance_due(store_dir)
    assert due_res["status"] == "OK"
    assert due_res["events"][0] == {
        "v": 1,
        "ticket": mf.FIXED_TICKET,
        "seq": 2,
        "kind": "BAND",
        "band": "Red",
    }

    after = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert after["continuations"][0]["state"] == "DONE"
    assert len(after["accounting"]) == 1
    assert after["ticket"]["phase"] == "DONE"
