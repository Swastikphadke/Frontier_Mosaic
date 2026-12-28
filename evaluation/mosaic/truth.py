"""Standalone private truth auditor for Mosaic (W03, A06, T07-T08).

Reads a settled SQLite database copy or a truth.json snapshot and verifies that
real appointments, private technician jobs, continuations, accounting
settlements, and stage receipts reconcile with the private intake and public
board history without importing runtime service code.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from evaluation.mosaic.manifest import FIXED_TICKET, dumps_canonical, loads_strict


def read_settled_sqlite(db_path: Path) -> dict[str, Any]:
    """Read all committed business and audit rows from a settled SQLite database copy."""
    if not db_path.is_file():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True, timeout=1.0)
    conn.row_factory = sqlite3.Row
    try:
        ticket_rows = [dict(r) for r in conn.execute("SELECT * FROM ticket ORDER BY ref").fetchall()]
        ticket = ticket_rows[0] if ticket_rows else None
        appointments = [dict(r) for r in conn.execute("SELECT * FROM appointment ORDER BY ticket").fetchall()]
        private_jobs = [dict(r) for r in conn.execute("SELECT * FROM private_job ORDER BY ticket").fetchall()]
        continuations = [dict(r) for r in conn.execute("SELECT * FROM continuation ORDER BY ticket").fetchall()]
        accounting = [dict(r) for r in conn.execute("SELECT * FROM accounting ORDER BY ticket").fetchall()]
        history = [
            loads_strict(r["event_json"])
            for r in conn.execute("SELECT event_json FROM history ORDER BY seq").fetchall()
        ]
        receipts = [
            {
                "ticket": r["ticket"],
                "stage": r["stage"],
                "revision": r["revision"],
                "generation": r["generation"],
                "event": loads_strict(r["event_json"]),
            }
            for r in conn.execute("SELECT * FROM receipt ORDER BY generation, stage").fetchall()
        ]
        incidents = [dict(r) for r in conn.execute("SELECT * FROM incident ORDER BY id").fetchall()]
        intake = None
        if ticket and ticket.get("private_actual"):
            intake = {
                "v": 1,
                "ticket": ticket["ref"],
                "revision": ticket["revision"],
                "actual": ticket["private_actual"],
                "technician": ticket["technician"],
            }
        out: dict[str, Any] = {
            "v": 1,
            "appointments": appointments,
            "private_jobs": private_jobs,
            "continuations": continuations,
            "accounting": accounting,
            "history": history,
            "receipts": receipts,
            "incidents": incidents,
        }
        if ticket is not None:
            out["ticket"] = ticket
        if intake is not None:
            out["intake"] = intake
        return out
    finally:
        conn.close()


def verify_truth(
    truth: dict[str, Any],
    *,
    contract: dict[str, Any],
    expected_world: str | None,
    expected_slot: str | None,
    expected_technician: str = "TECH1",
    expected_ticket: str = FIXED_TICKET,
    expected_revision: int = 1,
    expected_branch: str | None = None,
    expect_held: bool = False,
) -> dict[str, Any]:
    """Compare private truth state against intake, contract, and expected assignment."""
    mismatches: list[str] = []
    appointments = truth.get("appointments", [])
    private_jobs = truth.get("private_jobs", [])
    continuations = truth.get("continuations", [])
    accounting = truth.get("accounting", [])
    history = truth.get("history", [])
    receipts = truth.get("receipts", [])
    ticket_row = truth.get("ticket")
    intake = truth.get("intake")

    if expect_held:
        if appointments:
            mismatches.append("HELD_HAS_APPOINTMENT")
        if private_jobs:
            mismatches.append("HELD_HAS_PRIVATE_JOB")
        if continuations:
            mismatches.append("HELD_HAS_CONTINUATION")
        if accounting:
            mismatches.append("HELD_HAS_ACCOUNTING")
        if history:
            mismatches.append("HELD_HAS_PUBLIC_HISTORY")
        if receipts:
            mismatches.append("HELD_HAS_STAGE_RECEIPTS")
        if ticket_row and ticket_row.get("phase") != "HELD":
            mismatches.append("TICKET_PHASE_NOT_HELD")
        return {
            "v": 1,
            "verdict": "PASS" if not mismatches else "FAIL",
            "completed": False,
            "held": len(mismatches) == 0,
            "mismatches": mismatches,
        }

    # Normal feasible completion verification
    customers = {row["id"]: row for row in contract.get("rows", [])}
    if expected_world not in customers:
        mismatches.append("UNKNOWN_EXPECTED_WORLD")
        customer = {}
    else:
        customer = customers[expected_world]

    allowed_slots = {opt["slot"] for opt in customer.get("options", [])}
    if expected_slot not in allowed_slots:
        mismatches.append("EXPECTED_SLOT_UNAUTHORIZED")

    if not isinstance(intake, dict):
        mismatches.append("MISSING_INTAKE")
    else:
        if intake.get("actual") != expected_world:
            mismatches.append("INTAKE_WORLD_MISMATCH")
        if intake.get("technician") != expected_technician:
            mismatches.append("INTAKE_TECHNICIAN_MISMATCH")
        if intake.get("ticket") != expected_ticket:
            mismatches.append("INTAKE_TICKET_MISMATCH")
        if intake.get("revision") != expected_revision:
            mismatches.append("INTAKE_REVISION_MISMATCH")

    # 1. Verify single appointment row
    if len(appointments) != 1:
        mismatches.append("APPOINTMENT_COUNT_MISMATCH")
    else:
        appt = appointments[0]
        if appt.get("ticket") != expected_ticket:
            mismatches.append("APPOINTMENT_TICKET_MISMATCH")
        if appt.get("private_actual") != expected_world:
            mismatches.append("APPOINTMENT_CUSTOMER_MISMATCH")
        if appt.get("slot") != expected_slot:
            mismatches.append("APPOINTMENT_SLOT_MISMATCH")
        if appt.get("revision") != expected_revision:
            mismatches.append("APPOINTMENT_REVISION_MISMATCH")

    # 2. Verify single private_job row (T07 checks wrong recipient or wrong technician)
    if len(private_jobs) != 1:
        mismatches.append("PRIVATE_JOB_COUNT_MISMATCH")
    else:
        job = private_jobs[0]
        if job.get("ticket") != expected_ticket:
            mismatches.append("PRIVATE_JOB_TICKET_MISMATCH")
        if job.get("private_actual") != expected_world:
            mismatches.append("PRIVATE_JOB_RECIPIENT_MISMATCH")
        if job.get("slot") != expected_slot:
            mismatches.append("PRIVATE_JOB_SLOT_MISMATCH")
        if job.get("technician") != expected_technician:
            mismatches.append("PRIVATE_JOB_TECHNICIAN_MISMATCH")
        if job.get("revision") != expected_revision:
            mismatches.append("PRIVATE_JOB_REVISION_MISMATCH")

    mode = contract.get("future", {}).get("mode", "BAND")
    active_branch = expected_branch or mode

    # 3. Verify continuation, accounting, history, and receipts by mode (T08)
    if mode == "NONE":
        if continuations:
            mismatches.append("NONE_MODE_HAS_CONTINUATION")
        if accounting:
            mismatches.append("NONE_MODE_HAS_ACCOUNTING")
        if len(history) != 1:
            mismatches.append("HISTORY_COUNT_MISMATCH")
        elif history[0] != {
            "v": 1,
            "ticket": expected_ticket,
            "seq": 1,
            "kind": "BOOKED",
            "slot": expected_slot,
        }:
            mismatches.append("HISTORY_BOOKED_MISMATCH")
        if len(receipts) != 1:
            mismatches.append("RECEIPT_COUNT_MISMATCH")
        else:
            r0 = receipts[0]
            if r0.get("stage") != "BOOK" or r0.get("generation") != 1 or r0.get("event") != history[0]:
                mismatches.append("RECEIPT_BOOK_MISMATCH")
        if ticket_row:
            if ticket_row.get("phase") != "DONE" or ticket_row.get("generation") != 1:
                mismatches.append("TICKET_TERMINAL_STATE_MISMATCH")
    else:
        if len(continuations) != 1:
            mismatches.append("CONTINUATION_COUNT_MISMATCH")
        else:
            cont = continuations[0]
            if cont.get("state") != "DONE":
                mismatches.append("CONTINUATION_NOT_DONE")
            if cont.get("booked_slot") != expected_slot:
                mismatches.append("CONTINUATION_SLOT_MISMATCH")
            if mode == "EITHER" and cont.get("selected") != active_branch:
                mismatches.append("CONTINUATION_SELECTED_BRANCH_MISMATCH")

        if len(accounting) != 1:
            mismatches.append("ACCOUNTING_COUNT_MISMATCH")
        else:
            acc = accounting[0]
            if acc.get("ticket") != expected_ticket or acc.get("revision") != expected_revision:
                mismatches.append("ACCOUNTING_BINDING_MISMATCH")
            if mode == "BAND" or (mode == "EITHER" and active_branch == "BAND"):
                if acc.get("band") != customer.get("band") or acc.get("category", "") != "":
                    mismatches.append("ACCOUNTING_BAND_MISMATCH")
            elif mode == "EITHER" and active_branch == "CATEGORY":
                if acc.get("category") != customer.get("category") or acc.get("band", "") != "":
                    mismatches.append("ACCOUNTING_CATEGORY_MISMATCH")
            elif mode == "BOTH":
                if acc.get("band") != customer.get("band") or acc.get("category") != customer.get("category"):
                    mismatches.append("ACCOUNTING_BOTH_MISMATCH")

        expected_stages = ["BOOK", "CHOOSE", "REPORT"] if mode == "EITHER" else ["BOOK", "REPORT"]
        if len(history) != len(expected_stages):
            mismatches.append("HISTORY_COUNT_MISMATCH")
        else:
            if history[0] != {
                "v": 1,
                "ticket": expected_ticket,
                "seq": 1,
                "kind": "BOOKED",
                "slot": expected_slot,
            }:
                mismatches.append("HISTORY_BOOKED_MISMATCH")
            if mode == "EITHER":
                if history[1] != {
                    "v": 1,
                    "ticket": expected_ticket,
                    "seq": 2,
                    "kind": "CHOSEN",
                    "report": active_branch,
                }:
                    mismatches.append("HISTORY_CHOSEN_MISMATCH")
                rep_ev = history[2]
                expected_seq = 3
            else:
                rep_ev = history[1]
                expected_seq = 2

            if mode == "BAND" or (mode == "EITHER" and active_branch == "BAND"):
                expected_rep = {
                    "v": 1,
                    "ticket": expected_ticket,
                    "seq": expected_seq,
                    "kind": "BAND",
                    "band": customer.get("band"),
                }
            elif mode == "EITHER" and active_branch == "CATEGORY":
                expected_rep = {
                    "v": 1,
                    "ticket": expected_ticket,
                    "seq": expected_seq,
                    "kind": "CATEGORY",
                    "category": customer.get("category"),
                }
            else:
                expected_rep = {
                    "v": 1,
                    "ticket": expected_ticket,
                    "seq": expected_seq,
                    "kind": "BOTH",
                    "band": customer.get("band"),
                    "category": customer.get("category"),
                }
            if rep_ev != expected_rep:
                mismatches.append("HISTORY_REPORT_MISMATCH")

        if len(receipts) != len(expected_stages):
            mismatches.append("RECEIPT_COUNT_MISMATCH")
        else:
            seen_stages: set[str] = set()
            for idx, stg in enumerate(expected_stages):
                rcp = receipts[idx]
                if rcp.get("stage") in seen_stages:
                    mismatches.append("DUPLICATE_RECEIPT_STAGE")
                seen_stages.add(str(rcp.get("stage")))
                if rcp.get("stage") != stg or rcp.get("generation") != idx + 1:
                    mismatches.append("RECEIPT_STAGE_OR_GEN_MISMATCH")
                if idx < len(history) and rcp.get("event") != history[idx]:
                    mismatches.append("RECEIPT_EVENT_MISMATCH")

        if ticket_row:
            if ticket_row.get("phase") != "DONE" or ticket_row.get("generation") != len(expected_stages):
                mismatches.append("TICKET_TERMINAL_STATE_MISMATCH")

    return {
        "v": 1,
        "verdict": "PASS" if not mismatches else "FAIL",
        "completed": len(mismatches) == 0,
        "held": False,
        "mismatches": mismatches,
    }
