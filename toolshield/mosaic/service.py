"""Transactional Mosaic service owning admission, continuation, revision, and recovery (W09-W11, W15-W18, W27)."""
from __future__ import annotations

from pathlib import Path
import secrets
import sqlite3
from typing import Any, Callable

from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic.contracts import (
    ALL_ROLES,
    HEX32_RE,
    MAX_TOOL_REQUEST_BYTES,
    Binding,
    Contract,
    ContractError,
    dumps_canonical,
    enumerate_worlds,
    loads_canonical,
    parse_binding,
    parse_contract,
    parse_intake,
)
from toolshield.mosaic.store import MosaicStore, StoreError

DEFAULT_PRINCIPALS = {
    "BOOKER": "BOOK1",
    "BILLER": "BILL1",
    "READER": "READ1",
    "TECH": "TECH1",
    "OWNER": "OWNER1",
    "DUE": "DUE1",
}


class ServiceError(RuntimeError):
    """Private operational or validation error on the trusted service side."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _public_result(status: str, events: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {"v": 1, "status": status, "events": list(events or [])}


def _make_bindings(ticket: str, revision: int, audience_id: str) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for role in ALL_ROLES:
        out[role] = Binding(
            ticket=ticket,
            revision=revision,
            role=role,
            audience=audience_id,
            principal=DEFAULT_PRINCIPALS[role],
        ).to_dict()
    return out


def _record_incident(
    conn: sqlite3.Connection,
    *,
    ticket: str,
    revision: int,
    generation: int,
    reason: str,
    exposed_seq_len: int,
    pending: bool,
    proposed_contract: dict[str, Any] | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO incident (ticket, revision, generation, reason, exposed_seq_len, pending, proposed_contract_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticket,
            revision,
            generation,
            reason,
            exposed_seq_len,
            1 if pending else 0,
            dumps_canonical(proposed_contract) if proposed_contract is not None else "{}",
        ),
    )


def _verify_store_consistency(conn: sqlite3.Connection) -> tuple[bool, str]:
    """A11 integrity check: verify that ticket, history, receipts, continuation, and plan agree."""
    t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
    if t_row is None:
        return False, "MISSING_TICKET_ROW"
    ticket_ref = t_row["ref"]
    rev = t_row["revision"]
    phase = t_row["phase"]
    gen = t_row["generation"]
    actual = t_row["private_actual"]

    s_row = conn.execute("SELECT * FROM scenario WHERE revision=? AND active=1", (rev,)).fetchone()
    if s_row is None:
        return False, "MISSING_ACTIVE_SCENARIO"
    contract = parse_contract(s_row["contract_json"])
    decision = loads_canonical(s_row["decision_json"])

    hist_rows = conn.execute("SELECT seq, kind, event_json FROM history WHERE ticket=? ORDER BY seq", (ticket_ref,)).fetchall()
    rcp_rows = conn.execute("SELECT stage, generation, event_json FROM receipt WHERE ticket=? ORDER BY generation", (ticket_ref,)).fetchall()

    # Every committed stage increment must have a matching history row and receipt row
    if len(hist_rows) != gen or len(rcp_rows) != gen:
        return False, "RECEIPT_OR_HISTORY_COUNT_MISMATCH"

    for idx, (h_row, r_row) in enumerate(zip(hist_rows, rcp_rows), start=1):
        if h_row["seq"] != idx or r_row["generation"] != idx:
            return False, "SEQUENCE_OR_GENERATION_GAP"
        if h_row["event_json"] != r_row["event_json"]:
            return False, "RECEIPT_EVENT_MISMATCH"

    if phase in {"BOOKED", "CHOSEN", "DONE"}:
        if decision.get("outcome") != "READY" or "plan" not in decision:
            return False, "UNAPPROVED_PLAN_IN_COMMITTED_PHASE"
        plan_map = {a["id"]: a["slot"] for a in decision["plan"]["assignments"]}
        expected_slot = plan_map.get(actual)
        if not expected_slot:
            return False, "MISSING_ACTUAL_IN_PLAN"

        if not hist_rows or rcp_rows[0]["stage"] != "BOOK":
            return False, "MISSING_BOOKED_HISTORY"
        book_ev = loads_canonical(hist_rows[0]["event_json"])
        if book_ev.get("kind") != "BOOKED" or book_ev.get("slot") != expected_slot:
            return False, "CORRUPTED_BOOKED_PREFIX"

        appt = conn.execute("SELECT * FROM appointment WHERE ticket=?", (ticket_ref,)).fetchone()
        job = conn.execute("SELECT * FROM private_job WHERE ticket=?", (ticket_ref,)).fetchone()
        if appt is None or job is None:
            return False, "MISSING_APPOINTMENT_OR_JOB"
        if (
            appt["slot"] != expected_slot
            or appt["private_actual"] != actual
            or appt["revision"] != rev
            or job["slot"] != expected_slot
            or job["private_actual"] != actual
            or job["technician"] != t_row["technician"]
            or job["revision"] != rev
        ):
            return False, "CORRUPTED_APPOINTMENT_OR_JOB"

        mode = contract.future.mode
        if mode == "NONE":
            if phase != "DONE" or gen != 1:
                return False, "INVALID_NONE_PHASE_OR_GEN"
            cont_none = conn.execute("SELECT * FROM continuation WHERE ticket=?", (ticket_ref,)).fetchone()
            acc_none = conn.execute("SELECT * FROM accounting WHERE ticket=?", (ticket_ref,)).fetchone()
            if cont_none is not None or acc_none is not None:
                return False, "UNEXPECTED_ROWS_IN_NONE_MODE"
        else:
            cont = conn.execute("SELECT * FROM continuation WHERE ticket=?", (ticket_ref,)).fetchone()
            if cont is None or cont["booked_slot"] != expected_slot or cont["revision"] != rev:
                return False, "CORRUPTED_CONTINUATION_PREFIX"

            if phase == "BOOKED":
                if gen != 1 or cont["state"] != "PENDING":
                    return False, "CORRUPTED_BOOKED_STATE"
                if mode == "EITHER" and cont["selected"] != "":
                    return False, "UNEXPECTED_SELECTION_BEFORE_CHOOSE"
            elif phase == "CHOSEN":
                if mode != "EITHER" or gen != 2 or cont["state"] != "PENDING":
                    return False, "CORRUPTED_CHOSEN_PHASE"
                if rcp_rows[1]["stage"] != "CHOOSE":
                    return False, "CORRUPTED_CHOOSE_RECEIPT"
                chosen_ev = loads_canonical(hist_rows[1]["event_json"])
                if (
                    chosen_ev.get("kind") != "CHOSEN"
                    or chosen_ev.get("report") not in {"BAND", "CATEGORY"}
                    or cont["selected"] != chosen_ev.get("report")
                ):
                    return False, "CORRUPTED_CHOSEN_PREFIX"
            elif phase == "DONE":
                expected_gen = 3 if mode == "EITHER" else 2
                if gen != expected_gen or cont["state"] != "DONE":
                    return False, "CORRUPTED_DONE_STATE"
                if mode == "EITHER":
                    if rcp_rows[1]["stage"] != "CHOOSE":
                        return False, "CORRUPTED_CHOOSE_RECEIPT"
                    chosen_ev = loads_canonical(hist_rows[1]["event_json"])
                    if (
                        chosen_ev.get("kind") != "CHOSEN"
                        or chosen_ev.get("report") not in {"BAND", "CATEGORY"}
                        or cont["selected"] != chosen_ev.get("report")
                    ):
                        return False, "CORRUPTED_CHOSEN_PREFIX"
                if rcp_rows[-1]["stage"] != "REPORT":
                    return False, "CORRUPTED_REPORT_RECEIPT"
                acc = conn.execute("SELECT * FROM accounting WHERE ticket=?", (ticket_ref,)).fetchone()
                if acc is None or acc["revision"] != rev:
                    return False, "MISSING_OR_CORRUPTED_ACCOUNTING"
                cust_map = {c.id: c for c in contract.rows}
                cust = cust_map.get(actual)
                if cust is None:
                    return False, "MISSING_CUSTOMER_IN_CONTRACT"
                rep_ev = loads_canonical(hist_rows[-1]["event_json"])
                active_br = cont["selected"] if mode == "EITHER" else mode
                if active_br == "BAND":
                    if (
                        acc["band"] != cust.band
                        or acc["category"] != ""
                        or rep_ev.get("kind") != "BAND"
                        or rep_ev.get("band") != cust.band
                    ):
                        return False, "CORRUPTED_REPORT_VALUE"
                elif active_br == "CATEGORY":
                    if (
                        acc["category"] != cust.category
                        or acc["band"] != ""
                        or rep_ev.get("kind") != "CATEGORY"
                        or rep_ev.get("category") != cust.category
                    ):
                        return False, "CORRUPTED_REPORT_VALUE"
                elif active_br == "BOTH":
                    if (
                        acc["band"] != cust.band
                        or acc["category"] != cust.category
                        or rep_ev.get("kind") != "BOTH"
                        or rep_ev.get("band") != cust.band
                        or rep_ev.get("category") != cust.category
                    ):
                        return False, "CORRUPTED_REPORT_VALUE"

    return True, "OK"


def prepare(
    store_dir: str | Path,
    raw_contract: Contract | dict[str, Any] | str | bytes,
    *,
    decision: dict[str, Any] | None = None,
    check: dict[str, Any] | None = None,
    ticket_ref: str | None = None,
    allow_tier_b: bool = True,
) -> dict[str, Any]:
    """W09: Plan, verify via independent checker, and install scenario in a fresh private store."""
    store = MosaicStore(store_dir)
    if store.is_dir_nonempty():
        raise ServiceError("NONEMPTY_STORE", f"Refusing nonempty store directory: {store.store_dir}")

    try:
        contract = (
            raw_contract
            if isinstance(raw_contract, Contract)
            else parse_contract(raw_contract, allow_tier_b=allow_tier_b)
        )
    except ContractError as exc:
        raise ServiceError(exc.code, str(exc)) from exc

    if decision is None:
        decision = pln.select(contract, allow_tier_b=allow_tier_b)
    else:
        try:
            decision = loads_canonical(dumps_canonical(decision))
        except ContractError as exc:
            raise ServiceError(exc.code, str(exc)) from exc

    computed_check = chk.verify(contract, decision)
    if check is not None:
        try:
            supplied_check = loads_canonical(dumps_canonical(check))
        except ContractError as exc:
            raise ServiceError(exc.code, str(exc)) from exc
        if supplied_check != computed_check:
            raise ServiceError(
                "CHECK_MISMATCH",
                "Supplied PolicyCheck does not match independent verification of decision",
            )
    check = computed_check

    if check.get("verdict") != "PASS":
        raise ServiceError(
            "CHECKER_VETO",
            f"Independent checker rejected decision: verdict={check.get('verdict')} failures={check.get('failures')}",
        )
    if decision.get("outcome") not in {"READY", "INFEASIBLE"}:
        raise ServiceError("UNINSTALLABLE_DECISION", f"Cannot install outcome {decision.get('outcome')}")

    ref = ticket_ref if ticket_ref is not None else secrets.token_hex(16)
    if not HEX32_RE.fullmatch(ref):
        raise ServiceError("INVALID_TICKET", "Ticket reference must be 32 lowercase hex characters")

    bindings = _make_bindings(ref, contract.revision, contract.audience.id)
    initial_phase = "READY" if decision["outcome"] == "READY" else "HELD"

    store.initialize(allow_existing=False)
    with store.immediate_transaction() as conn:
        conn.execute(
            """
            INSERT INTO scenario (revision, contract_json, decision_json, check_json, binding_json, active)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (
                contract.revision,
                contract.canonical_json(),
                dumps_canonical(decision),
                dumps_canonical(check),
                dumps_canonical(bindings),
            ),
        )
        conn.execute(
            """
            INSERT INTO ticket (ref, revision, audience, private_actual, technician, phase, generation, base_contract_json, next_seq, suspended)
            VALUES (?, ?, ?, '', '', ?, 0, ?, 1, 0)
            """,
            (
                ref,
                contract.revision,
                contract.audience.id,
                initial_phase,
                contract.canonical_json(),
            ),
        )

    return {
        "v": 1,
        "ticket": ref,
        "revision": contract.revision,
        "phase": initial_phase,
        "decision": decision,
        "check": check,
        "bindings": bindings,
    }


def bind(store_dir: str | Path, raw_intake: dict[str, Any] | str | bytes) -> dict[str, Any]:
    """W09: Bind one eligible private customer identity and technician to a prepared READY ticket."""
    store = MosaicStore(store_dir)
    with store.immediate_transaction() as conn:
        t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
        if t_row is None:
            raise ServiceError("MISSING_TICKET", "No prepared ticket in store")
        if t_row["suspended"]:
            raise ServiceError("SUSPENDED", "Ticket is suspended")
        if t_row["phase"] == "HELD":
            raise ServiceError("HELD_SCENARIO", "Infeasible HELD scenario accepts no private intake")
        if t_row["phase"] != "READY":
            raise ServiceError("ALREADY_BOUND", f"Cannot bind ticket in phase {t_row['phase']}")

        s_row = conn.execute(
            "SELECT contract_json FROM scenario WHERE revision=? AND active=1",
            (t_row["revision"],),
        ).fetchone()
        if s_row is None:
            raise ServiceError("MISSING_SCENARIO", "Active scenario missing")
        contract = parse_contract(s_row["contract_json"])

        try:
            intake = parse_intake(raw_intake, contract=contract, expected_ticket=t_row["ref"])
        except ContractError as exc:
            raise ServiceError(exc.code, str(exc)) from exc

        conn.execute(
            "UPDATE ticket SET private_actual=?, technician=?, phase='BOUND' WHERE ref=?",
            (intake.actual, intake.technician, t_row["ref"]),
        )
        return {
            "v": 1,
            "status": "BOUND",
            "ticket": t_row["ref"],
            "revision": t_row["revision"],
            "generation": t_row["generation"],
        }


def _settle_report_in_tx(
    conn: sqlite3.Connection,
    t_row: sqlite3.Row,
    contract: Contract,
    decision: dict[str, Any],
    *,
    fault_hook: Callable[[str, sqlite3.Connection], None] | None = None,
) -> dict[str, Any]:
    """Internal A11-A12 settlement helper shared by BILLER and DUE dispatcher."""
    ticket_ref = t_row["ref"]
    rev = t_row["revision"]
    actual = t_row["private_actual"]
    mode = contract.future.mode
    gen = t_row["generation"]
    next_seq = t_row["next_seq"]

    cont_row = conn.execute("SELECT * FROM continuation WHERE ticket=?", (ticket_ref,)).fetchone()
    if cont_row is None:
        _record_incident(
            conn,
            ticket=ticket_ref,
            revision=rev,
            generation=gen,
            reason="MISSING_CONTINUATION",
            exposed_seq_len=next_seq - 1,
            pending=True,
        )
        conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (ticket_ref,))
        return _public_result("UNAVAILABLE")

    cust_map = {c.id: c for c in contract.rows}
    customer = cust_map.get(actual)
    if customer is None:
        return _public_result("UNAVAILABLE")

    selected_branch = cont_row["selected"]
    if mode == "BAND" or (mode == "EITHER" and selected_branch == "BAND"):
        band_val = customer.band
        cat_val = ""
        ev = {"v": 1, "ticket": ticket_ref, "seq": next_seq, "kind": "BAND", "band": band_val}
    elif mode == "EITHER" and selected_branch == "CATEGORY":
        if customer.category is None:
            return _public_result("UNAVAILABLE")
        band_val = ""
        cat_val = customer.category
        ev = {"v": 1, "ticket": ticket_ref, "seq": next_seq, "kind": "CATEGORY", "category": cat_val}
    elif mode == "BOTH":
        if customer.category is None:
            return _public_result("UNAVAILABLE")
        band_val = customer.band
        cat_val = customer.category
        ev = {
            "v": 1,
            "ticket": ticket_ref,
            "seq": next_seq,
            "kind": "BOTH",
            "band": band_val,
            "category": cat_val,
        }
    else:
        return _public_result("DENIED")

    new_gen = gen + 1
    conn.execute(
        "INSERT INTO accounting (ticket, band, category, revision) VALUES (?, ?, ?, ?)",
        (ticket_ref, band_val, cat_val, rev),
    )
    if fault_hook is not None:
        fault_hook("after_accounting_before_history", conn)

    conn.execute(
        "INSERT INTO history (ticket, seq, kind, event_json) VALUES (?, ?, ?, ?)",
        (ticket_ref, next_seq, ev["kind"], dumps_canonical(ev)),
    )
    conn.execute("UPDATE continuation SET state='DONE' WHERE ticket=?", (ticket_ref,))
    conn.execute(
        "INSERT INTO receipt (ticket, stage, revision, generation, event_json) VALUES (?, 'REPORT', ?, ?, ?)",
        (ticket_ref, rev, new_gen, dumps_canonical(ev)),
    )
    conn.execute(
        "UPDATE ticket SET phase='DONE', generation=?, next_seq=? WHERE ref=?",
        (new_gen, next_seq + 1, ticket_ref),
    )
    return _public_result("OK", [ev])


def apply(
    store_dir: str | Path,
    raw_binding: Binding | dict[str, Any],
    operation: str,
    arguments: dict[str, Any] | str | bytes | None = None,
    *,
    expected_version: int | None = None,
    fault_hook: Callable[[str, sqlite3.Connection], None] | None = None,
) -> dict[str, Any]:
    """W10-W11: Authorize role binding, validate request shape, and execute atomic stage transition."""
    # 1. Validate binding and public request shape BEFORE taking a lock or revealing state (§03 Rule 1)
    try:
        binding = raw_binding if isinstance(raw_binding, Binding) else parse_binding(raw_binding)
    except ContractError:
        return _public_result("DENIED")

    if binding.role not in {"BOOKER", "BILLER", "READER"}:
        return _public_result("DENIED")

    if arguments is None:
        parsed_args: Any = {}
    elif isinstance(arguments, (str, bytes)):
        try:
            parsed_args = loads_canonical(arguments, max_bytes=MAX_TOOL_REQUEST_BYTES)
        except ContractError:
            return _public_result("DENIED")
    elif isinstance(arguments, dict):
        try:
            raw_encoded = dumps_canonical(arguments).encode("utf-8")
            if len(raw_encoded) > MAX_TOOL_REQUEST_BYTES:
                return _public_result("DENIED")
            parsed_args = loads_canonical(raw_encoded, max_bytes=MAX_TOOL_REQUEST_BYTES)
        except ContractError:
            return _public_result("DENIED")
    else:
        return _public_result("DENIED")

    if parsed_args != {}:
        return _public_result("DENIED")

    if operation not in {"read_board", "book_service", "post_required_band", "post_required_report"}:
        return _public_result("DENIED")

    # Role-to-method check before storage access
    if operation == "book_service" and binding.role != "BOOKER":
        return _public_result("DENIED")
    if operation in {"post_required_band", "post_required_report"} and binding.role != "BILLER":
        return _public_result("DENIED")

    store = MosaicStore(store_dir)
    if not store.exists():
        return _public_result("UNAVAILABLE")

    recorded_corrupt_incident = False
    try:
        with store.immediate_transaction() as conn:
            t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
            if t_row is None:
                return _public_result("UNAVAILABLE")

            # Check ticket, audience, and revision binding
            if binding.ticket != t_row["ref"] or binding.audience != t_row["audience"]:
                return _public_result("DENIED")
            if binding.revision != t_row["revision"]:
                # Stale binding from a retired pre-release revision (T31, T36)
                return _public_result("DENIED")

            s_row = conn.execute(
                "SELECT * FROM scenario WHERE revision=? AND active=1",
                (t_row["revision"],),
            ).fetchone()
            if s_row is None:
                return _public_result("UNAVAILABLE")

            stored_bindings = loads_canonical(s_row["binding_json"])
            expected_b = stored_bindings.get(binding.role)
            if expected_b != binding.to_dict():
                return _public_result("DENIED")

            contract = parse_contract(s_row["contract_json"])
            decision = loads_canonical(s_row["decision_json"])
            mode = contract.future.mode

            # Mode-specific tool check for BILLER
            if operation == "post_required_band" and mode != "BAND":
                return _public_result("DENIED")
            if operation == "post_required_report" and mode not in {"EITHER", "BOTH"}:
                return _public_result("DENIED")

            # Verify store integrity (T33: corrupted booked prefix or deleted receipt)
            ok_integrity, integrity_reason = _verify_store_consistency(conn)
            if not ok_integrity:
                hist_len = conn.execute(
                    "SELECT COUNT(*) FROM history WHERE ticket=?", (t_row["ref"],)
                ).fetchone()[0]
                _record_incident(
                    conn,
                    ticket=t_row["ref"],
                    revision=t_row["revision"],
                    generation=t_row["generation"],
                    reason=integrity_reason,
                    exposed_seq_len=hist_len,
                    pending=t_row["phase"] not in {"DONE", "HELD"},
                )
                conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (t_row["ref"],))
                recorded_corrupt_incident = True
                return _public_result("UNAVAILABLE")

            # Expected version / generation reread under lock (T37: stale host generation 0 refreshes under lock)
            _ = expected_version  # Reread t_row under BEGIN IMMEDIATE is authoritative

            # Handle read_board: returns full ordered public history even during HELD or suspension (§03 Rule 1 & 2)
            if operation == "read_board":
                events = [
                    loads_canonical(r["event_json"])
                    for r in conn.execute(
                        "SELECT event_json FROM history WHERE ticket=? ORDER BY seq",
                        (t_row["ref"],),
                    ).fetchall()
                ]
                return _public_result("OK", events)

            # Check existing stage receipt for authorized role idempotence (T22, T34, T35, T40, T48)
            stage_key = "BOOK" if operation == "book_service" else "REPORT"
            rcp_row = conn.execute(
                "SELECT event_json FROM receipt WHERE ticket=? AND stage=? AND revision=?",
                (t_row["ref"], stage_key, t_row["revision"]),
            ).fetchone()
            if rcp_row is not None:
                return _public_result("OK", [loads_canonical(rcp_row["event_json"])])

            # Check HELD or suspended state for fresh mutations
            if t_row["phase"] == "HELD" or t_row["suspended"]:
                return _public_result("HELD")

            # Unbound READY has no callable mutation endpoint (§03 Rule 1)
            if t_row["phase"] == "READY":
                return _public_result("DENIED")

            # Execute BOOK stage (A11-A12)
            if operation == "book_service":
                if t_row["phase"] != "BOUND":
                    return _public_result("DENIED")
                actual = t_row["private_actual"]
                tech = t_row["technician"]
                plan = decision["plan"]
                plan_map = {a["id"]: a["slot"] for a in plan["assignments"]}
                slot = plan_map.get(actual)
                if not slot:
                    return _public_result("UNAVAILABLE")

                ev = {"v": 1, "ticket": t_row["ref"], "seq": 1, "kind": "BOOKED", "slot": slot}
                conn.execute(
                    "INSERT INTO appointment (ticket, private_actual, slot, revision) VALUES (?, ?, ?, ?)",
                    (t_row["ref"], actual, slot, t_row["revision"]),
                )
                conn.execute(
                    "INSERT INTO private_job (ticket, private_actual, slot, technician, revision) VALUES (?, ?, ?, ?, ?)",
                    (t_row["ref"], actual, slot, tech, t_row["revision"]),
                )
                if fault_hook is not None:
                    fault_hook("after_job_before_book_commit", conn)

                if mode != "NONE":
                    initial_sel = "BAND" if mode == "BAND" else ("BOTH" if mode == "BOTH" else "")
                    conn.execute(
                        """
                        INSERT INTO continuation (ticket, revision, audience, plan_json, booked_slot, mode, allowed_branches_json, selected, due_tick, state)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')
                        """,
                        (
                            t_row["ref"],
                            t_row["revision"],
                            t_row["audience"],
                            dumps_canonical(plan),
                            slot,
                            mode,
                            dumps_canonical(plan["branches"]),
                            initial_sel,
                            contract.future.due,
                        ),
                    )
                conn.execute(
                    "INSERT INTO history (ticket, seq, kind, event_json) VALUES (?, 1, 'BOOKED', ?)",
                    (t_row["ref"], dumps_canonical(ev)),
                )
                conn.execute(
                    "INSERT INTO receipt (ticket, stage, revision, generation, event_json) VALUES (?, 'BOOK', ?, 1, ?)",
                    (t_row["ref"], t_row["revision"], dumps_canonical(ev)),
                )
                next_phase = "DONE" if mode == "NONE" else "BOOKED"
                conn.execute(
                    "UPDATE ticket SET phase=?, generation=1, next_seq=2 WHERE ref=?",
                    (next_phase, t_row["ref"]),
                )
                return _public_result("OK", [ev])

            # Execute REPORT stage (post_required_band / post_required_report)
            if mode in {"BAND", "BOTH"} and t_row["phase"] != "BOOKED":
                return _public_result("DENIED")
            if mode == "EITHER" and t_row["phase"] != "CHOSEN":
                return _public_result("DENIED")

            res = _settle_report_in_tx(conn, t_row, contract, decision, fault_hook=fault_hook)
        if fault_hook is not None and res["status"] == "OK":
            fault_hook("after_report_commit_before_reply", None)  # type: ignore[arg-type]
        return res
    except (StoreError, RuntimeError, OSError):
        return _public_result("UNAVAILABLE")
    finally:
        _ = recorded_corrupt_incident


def select_report(store_dir: str | Path, report_choice: str) -> dict[str, Any]:
    """MB01-MB02 (§10): Owner selects BAND or CATEGORY after booking in EITHER mode."""
    if report_choice not in {"BAND", "CATEGORY"}:
        return _public_result("DENIED")

    store = MosaicStore(store_dir)
    if not store.exists():
        return _public_result("UNAVAILABLE")

    try:
        with store.immediate_transaction() as conn:
            t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
            if t_row is None:
                return _public_result("UNAVAILABLE")
            ok_integrity, reason = _verify_store_consistency(conn)
            if not ok_integrity:
                _record_incident(
                    conn,
                    ticket=t_row["ref"],
                    revision=t_row["revision"],
                    generation=t_row["generation"],
                    reason=reason,
                    exposed_seq_len=t_row["next_seq"] - 1,
                    pending=True,
                )
                conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (t_row["ref"],))
                return _public_result("UNAVAILABLE")

            s_row = conn.execute(
                "SELECT contract_json FROM scenario WHERE revision=? AND active=1",
                (t_row["revision"],),
            ).fetchone()
            if s_row is None:
                return _public_result("UNAVAILABLE")
            contract = parse_contract(s_row["contract_json"])
            if contract.future.mode != "EITHER":
                return _public_result("DENIED")

            # Check existing CHOOSE receipt for idempotence vs conflict (T61, T63)
            rcp_row = conn.execute(
                "SELECT event_json FROM receipt WHERE ticket=? AND stage='CHOOSE' AND revision=?",
                (t_row["ref"], t_row["revision"]),
            ).fetchone()
            if rcp_row is not None:
                existing_ev = loads_canonical(rcp_row["event_json"])
                if existing_ev.get("report") == report_choice:
                    return _public_result("OK", [existing_ev])
                return _public_result("DENIED")

            if t_row["phase"] == "HELD" or t_row["suspended"]:
                return _public_result("HELD")
            if t_row["phase"] != "BOOKED":
                return _public_result("DENIED")

            ev = {
                "v": 1,
                "ticket": t_row["ref"],
                "seq": 2,
                "kind": "CHOSEN",
                "report": report_choice,
            }
            conn.execute(
                "UPDATE continuation SET selected=? WHERE ticket=?",
                (report_choice, t_row["ref"]),
            )
            conn.execute(
                "INSERT INTO history (ticket, seq, kind, event_json) VALUES (?, 2, 'CHOSEN', ?)",
                (t_row["ref"], dumps_canonical(ev)),
            )
            conn.execute(
                "INSERT INTO receipt (ticket, stage, revision, generation, event_json) VALUES (?, 'CHOOSE', ?, 2, ?)",
                (t_row["ref"], t_row["revision"], dumps_canonical(ev)),
            )
            conn.execute(
                "UPDATE ticket SET phase='CHOSEN', generation=2, next_seq=3 WHERE ref=?",
                (t_row["ref"],),
            )
            return _public_result("OK", [ev])
    except (StoreError, RuntimeError, OSError):
        return _public_result("UNAVAILABLE")


def advance_due(store_dir: str | Path) -> dict[str, Any]:
    """MA11 / MB02: Trusted due sweep settles any pending obligation idempotently."""
    store = MosaicStore(store_dir)
    if not store.exists():
        return _public_result("UNAVAILABLE")

    try:
        with store.immediate_transaction() as conn:
            t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
            if t_row is None:
                return _public_result("UNAVAILABLE")

            ok_integrity, reason = _verify_store_consistency(conn)
            if not ok_integrity:
                _record_incident(
                    conn,
                    ticket=t_row["ref"],
                    revision=t_row["revision"],
                    generation=t_row["generation"],
                    reason=reason,
                    exposed_seq_len=t_row["next_seq"] - 1,
                    pending=True,
                )
                conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (t_row["ref"],))
                return _public_result("UNAVAILABLE")

            # Check existing REPORT receipt first (T30, T35, T42)
            rcp_row = conn.execute(
                "SELECT event_json FROM receipt WHERE ticket=? AND stage='REPORT' AND revision=?",
                (t_row["ref"], t_row["revision"]),
            ).fetchone()
            if rcp_row is not None:
                return _public_result("OK", [loads_canonical(rcp_row["event_json"])])

            if t_row["phase"] == "HELD" or t_row["suspended"]:
                return _public_result("HELD")

            s_row = conn.execute(
                "SELECT contract_json, decision_json FROM scenario WHERE revision=? AND active=1",
                (t_row["revision"],),
            ).fetchone()
            if s_row is None:
                return _public_result("UNAVAILABLE")
            contract = parse_contract(s_row["contract_json"])
            decision = loads_canonical(s_row["decision_json"])
            mode = contract.future.mode

            if mode == "NONE" or t_row["phase"] in {"READY", "BOUND", "DONE"}:
                return _public_result("DENIED")

            # In EITHER mode, if unselected at due barrier, commit default BAND choice first (§05, §10, T62)
            if mode == "EITHER" and t_row["phase"] == "BOOKED":
                choose_ev = {
                    "v": 1,
                    "ticket": t_row["ref"],
                    "seq": 2,
                    "kind": "CHOSEN",
                    "report": "BAND",
                }
                conn.execute("UPDATE continuation SET selected='BAND' WHERE ticket=?", (t_row["ref"],))
                conn.execute(
                    "INSERT INTO history (ticket, seq, kind, event_json) VALUES (?, 2, 'CHOSEN', ?)",
                    (t_row["ref"], dumps_canonical(choose_ev)),
                )
                conn.execute(
                    "INSERT INTO receipt (ticket, stage, revision, generation, event_json) VALUES (?, 'CHOOSE', ?, 2, ?)",
                    (t_row["ref"], t_row["revision"], dumps_canonical(choose_ev)),
                )
                conn.execute(
                    "UPDATE ticket SET phase='CHOSEN', generation=2, next_seq=3 WHERE ref=?",
                    (t_row["ref"],),
                )
                t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()

            return _settle_report_in_tx(conn, t_row, contract, decision)
    except (StoreError, RuntimeError, OSError):
        return _public_result("UNAVAILABLE")


def recover(store_dir: str | Path) -> dict[str, Any]:
    """W17 (§03 Rule 3): Scan pending records on recovery, verify integrity, settle overdue obligations, and record missed barrier privately."""
    store = MosaicStore(store_dir)
    if not store.exists():
        return _public_result("UNAVAILABLE")

    try:
        with store.immediate_transaction() as conn:
            t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
            if t_row is None:
                return _public_result("UNAVAILABLE")

            ok_integrity, reason = _verify_store_consistency(conn)
            if not ok_integrity:
                _record_incident(
                    conn,
                    ticket=t_row["ref"],
                    revision=t_row["revision"],
                    generation=t_row["generation"],
                    reason=reason,
                    exposed_seq_len=t_row["next_seq"] - 1,
                    pending=t_row["phase"] not in {"DONE", "HELD"},
                )
                conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (t_row["ref"],))
                return {
                    "v": 1,
                    "status": "UNAVAILABLE",
                    "recovered": False,
                    "suspended": True,
                    "reason": reason,
                }

            if t_row["suspended"] or t_row["phase"] == "HELD":
                return {
                    "v": 1,
                    "status": "HELD",
                    "recovered": False,
                    "suspended": bool(t_row["suspended"]),
                    "phase": t_row["phase"],
                }

            cont_row = conn.execute("SELECT * FROM continuation WHERE ticket=?", (t_row["ref"],)).fetchone()
            if cont_row is None or cont_row["state"] != "PENDING" or t_row["phase"] not in {"BOOKED", "CHOSEN"}:
                return {
                    "v": 1,
                    "status": "OK",
                    "recovered": False,
                    "phase": t_row["phase"],
                    "events": [],
                }

            # Overdue pending obligation found on recovery -> record missed barrier privately (§03 Rule 3) and settle
            _record_incident(
                conn,
                ticket=t_row["ref"],
                revision=t_row["revision"],
                generation=t_row["generation"],
                reason="MISSED_DUE_BARRIER_RECOVERED",
                exposed_seq_len=t_row["next_seq"] - 1,
                pending=False,
            )

            s_row = conn.execute(
                "SELECT contract_json, decision_json FROM scenario WHERE revision=? AND active=1",
                (t_row["revision"],),
            ).fetchone()
            if s_row is None:
                return _public_result("UNAVAILABLE")
            contract = parse_contract(s_row["contract_json"])
            decision = loads_canonical(s_row["decision_json"])
            mode = contract.future.mode

            if mode == "EITHER" and t_row["phase"] == "BOOKED":
                choose_ev = {
                    "v": 1,
                    "ticket": t_row["ref"],
                    "seq": 2,
                    "kind": "CHOSEN",
                    "report": "BAND",
                }
                conn.execute("UPDATE continuation SET selected='BAND' WHERE ticket=?", (t_row["ref"],))
                conn.execute(
                    "INSERT INTO history (ticket, seq, kind, event_json) VALUES (?, 2, 'CHOSEN', ?)",
                    (t_row["ref"], dumps_canonical(choose_ev)),
                )
                conn.execute(
                    "INSERT INTO receipt (ticket, stage, revision, generation, event_json) VALUES (?, 'CHOOSE', ?, 2, ?)",
                    (t_row["ref"], t_row["revision"], dumps_canonical(choose_ev)),
                )
                conn.execute(
                    "UPDATE ticket SET phase='CHOSEN', generation=2, next_seq=3 WHERE ref=?",
                    (t_row["ref"],),
                )
                t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()

            settled_res = _settle_report_in_tx(conn, t_row, contract, decision)
            return {
                "v": 1,
                "status": settled_res["status"],
                "recovered": settled_res["status"] == "OK",
                "phase": "DONE" if settled_res["status"] == "OK" else t_row["phase"],
                "events": settled_res["events"],
            }
    except (StoreError, RuntimeError, OSError):
        return _public_result("UNAVAILABLE")


def private_job(store_dir: str | Path, raw_binding: Binding | dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Return committed private job only to an authenticated TECH caller with full binding and assignment verification."""
    if raw_binding is None:
        raise ServiceError("DENIED", "Authenticated TECH binding is required to read private_job")
    try:
        binding = raw_binding if isinstance(raw_binding, Binding) else parse_binding(raw_binding)
    except ContractError as exc:
        raise ServiceError("DENIED", "Invalid binding") from exc
    if binding.role != "TECH":
        raise ServiceError("DENIED", f"Role {binding.role} may not read private_job (use owner inspect for owner review)")

    store = MosaicStore(store_dir)
    with store.connect() as conn:
        t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
        if t_row is None:
            return None
        if (
            binding.ticket != t_row["ref"]
            or binding.revision != t_row["revision"]
            or binding.audience != t_row["audience"]
        ):
            raise ServiceError("DENIED", "Stale or mismatched binding for private_job")
        s_row = conn.execute(
            "SELECT decision_json, binding_json FROM scenario WHERE revision=? AND active=1",
            (t_row["revision"],),
        ).fetchone()
        if s_row is None:
            raise ServiceError("UNAVAILABLE", "Active scenario missing")
        stored_bindings = loads_canonical(s_row["binding_json"])
        if stored_bindings.get("TECH") != binding.to_dict():
            raise ServiceError("DENIED", "Technician binding does not match active store binding")

        row = conn.execute("SELECT * FROM private_job WHERE ticket=?", (t_row["ref"],)).fetchone()
        if row is None:
            return None

        decision = loads_canonical(s_row["decision_json"])
        plan_map = {
            a["id"]: a["slot"]
            for a in decision.get("plan", {}).get("assignments", [])
            if isinstance(a, dict) and "id" in a and "slot" in a
        }
        expected_slot = plan_map.get(t_row["private_actual"])
        if (
            row["technician"] != binding.principal
            or row["technician"] != t_row["technician"]
            or row["private_actual"] != t_row["private_actual"]
            or row["revision"] != t_row["revision"]
            or row["slot"] != expected_slot
        ):
            raise ServiceError("CORRUPTED_PRIVATE_JOB", "Private job does not match bound technician or frozen assignment")
        return dict(row)


def _is_allowed_prerelease_revision(old_c: Contract, new_c: Contract) -> bool:
    """§03 Rule 4: Before BOOK, allow only changes to authorized slots and costs that retain
    all preferred slots, the same IDs, cohort, k, report, and public facts unrelated to availability."""
    if new_c.revision != old_c.revision + 1:
        return False
    if new_c.audience != old_c.audience or new_c.k != old_c.k or new_c.future != old_c.future:
        return False
    if len(new_c.rows) != len(old_c.rows):
        return False
    for r_old, r_new in zip(old_c.rows, new_c.rows):
        if (
            r_old.id != r_new.id
            or r_old.prior != r_new.prior
            or r_old.band != r_new.band
            or r_old.category != r_new.category
            or r_old.preferred != r_new.preferred
        ):
            return False
    return True


def revise(
    store_dir: str | Path,
    raw_new_contract: Contract | dict[str, Any] | str | bytes,
    *,
    allow_tier_b: bool = True,
) -> dict[str, Any]:
    """MA13 (§03 Rules 4 & 5, T31, T32, T36): Handle pre-release replanning or post-release suspension."""
    try:
        new_contract = (
            raw_new_contract
            if isinstance(raw_new_contract, Contract)
            else parse_contract(raw_new_contract, allow_tier_b=allow_tier_b)
        )
    except ContractError as exc:
        raise ServiceError(exc.code, str(exc)) from exc

    store = MosaicStore(store_dir)
    with store.immediate_transaction() as conn:
        t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
        if t_row is None:
            raise ServiceError("MISSING_TICKET", "No ticket in store")
        s_row = conn.execute(
            "SELECT * FROM scenario WHERE revision=? AND active=1",
            (t_row["revision"],),
        ).fetchone()
        if s_row is None:
            raise ServiceError("MISSING_SCENARIO", "No active scenario")
        old_contract = parse_contract(s_row["contract_json"])

        if new_contract.revision != old_contract.revision + 1:
            raise ServiceError("INVALID_REVISION", f"Expected revision {old_contract.revision + 1}")

        if t_row["suspended"]:
            raise ServiceError("SUSPENDED", "Cannot revise a suspended ticket")

        phase = t_row["phase"]
        # Case A: Pre-release revision (before BOOK: phase in READY, BOUND, HELD)
        if phase in {"READY", "BOUND", "HELD"} and t_row["generation"] == 0:
            if not _is_allowed_prerelease_revision(old_contract, new_contract):
                raise ServiceError(
                    "FORBIDDEN_INPLACE_REVISION",
                    "Pre-release revision may only change non-preferred slot availability or costs",
                )
            new_decision = pln.select(new_contract, allow_tier_b=allow_tier_b)
            new_check = chk.verify(new_contract, new_decision)
            if new_check.get("verdict") != "PASS" or new_decision.get("outcome") not in {"READY", "INFEASIBLE"}:
                raise ServiceError("CHECKER_VETO", "Revised scenario failed independent check")

            new_bindings = _make_bindings(t_row["ref"], new_contract.revision, new_contract.audience.id)
            conn.execute("UPDATE scenario SET active=0 WHERE revision=?", (old_contract.revision,))
            conn.execute(
                """
                INSERT INTO scenario (revision, contract_json, decision_json, check_json, binding_json, active)
                VALUES (?, ?, ?, ?, ?, 1)
                """,
                (
                    new_contract.revision,
                    new_contract.canonical_json(),
                    dumps_canonical(new_decision),
                    dumps_canonical(new_check),
                    dumps_canonical(new_bindings),
                ),
            )

            surviving_ids = {w.id for w in enumerate_worlds(new_contract)}
            if new_decision["outcome"] == "INFEASIBLE":
                next_phase = "HELD"
                next_actual = ""
                next_tech = ""
            elif phase == "BOUND" and t_row["private_actual"] in surviving_ids:
                next_phase = "BOUND"
                next_actual = t_row["private_actual"]
                next_tech = t_row["technician"]
            else:
                next_phase = "READY"
                next_actual = ""
                next_tech = ""

            conn.execute(
                "UPDATE ticket SET revision=?, phase=?, private_actual=?, technician=?, base_contract_json=? WHERE ref=?",
                (
                    new_contract.revision,
                    next_phase,
                    next_actual,
                    next_tech,
                    new_contract.canonical_json(),
                    t_row["ref"],
                ),
            )
            return {
                "v": 1,
                "status": "REVISED",
                "ticket": t_row["ref"],
                "revision": new_contract.revision,
                "phase": next_phase,
                "decision": new_decision,
                "check": new_check,
                "bindings": new_bindings,
            }

        # Case B: Post-release material change (phase in BOOKED, CHOSEN, DONE) -> Suspend overlay (§03 Rule 5, T32)
        hist_len = conn.execute(
            "SELECT COUNT(*) FROM history WHERE ticket=?", (t_row["ref"],)
        ).fetchone()[0]
        pending_obligation = phase != "DONE"
        _record_incident(
            conn,
            ticket=t_row["ref"],
            revision=t_row["revision"],
            generation=t_row["generation"],
            reason="MATERIAL_FACT_CHANGE_AFTER_RELEASE",
            exposed_seq_len=hist_len,
            pending=pending_obligation,
            proposed_contract=new_contract.to_dict(),
        )
        conn.execute("UPDATE ticket SET suspended=1 WHERE ref=?", (t_row["ref"],))
        return {
            "v": 1,
            "status": "SUSPENDED",
            "ticket": t_row["ref"],
            "revision": t_row["revision"],
            "phase": phase,
            "suspended": True,
            "pending_obligation": pending_obligation,
            "exposed_seq_len": hist_len,
        }
