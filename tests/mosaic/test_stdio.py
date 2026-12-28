"""Verification tests T43-T48 for role-bound MCP stdio sessions and wire captures (W19-W20)."""
from __future__ import annotations

import json
from pathlib import Path
import pytest

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import dumps_canonical, loads_canonical

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_t43_stdio_role_catalogs_and_s0_across_worlds(tmp_path: Path):
    """T43 (M): Separate stdio BOOKER, BILLER, READER list tools, run S0 across W -> Exact catalogs, normal outputs, membership matches AF."""
    cases = _load_cases()
    store_dir = tmp_path / "t43_catalog"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    # Check exact tool catalogs over real stdio subprocesses
    with stio.StdioRoleClient(store_dir, bindings["BOOKER"], use_subprocess=True) as c_book:
        tools_book = [t["name"] for t in c_book.list_tools()]
        assert tools_book == ["read_board", "book_service"]

    with stio.StdioRoleClient(store_dir, bindings["BILLER"], use_subprocess=True) as c_bill:
        tools_bill = [t["name"] for t in c_bill.list_tools()]
        assert tools_bill == ["read_board", "post_required_band"]

    with stio.StdioRoleClient(store_dir, bindings["READER"], use_subprocess=True) as c_read:
        tools_read = [t["name"] for t in c_read.list_tools()]
        assert tools_read == ["read_board"]

    # Run S0 across all 8 worlds over stdio and verify AF membership
    summary = erun.run_case_arm(
        case_id="S0",
        raw_contract=cases["S0"],
        arm="MOSAIC",
        out_dir=tmp_path / "t43_s0",
        transport="stdio",
        use_subprocess=True,
    )
    assert summary["replay_verdict"] == "PASS"
    assert summary["completed_worlds"] == 8
    replay = mf.loads_strict((Path(summary["evidence_dir"]) / "replay.json").read_bytes())
    end_groups = [g["members"] for g in replay["groups"] if g["prefix"][-1] == "END"]
    assert sorted(end_groups) == [["A", "B", "C", "D"], ["E", "G"], ["F", "H"]]


def test_t44_wrong_role_calls_and_forged_authority_fields_denied(tmp_path: Path):
    """T44 (M): Wrong role calls book, post and private_job, forged authority fields -> DENIED or reviewed protocol rejection, no effect."""
    cases = _load_cases()
    store_dir = tmp_path / "t44"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    with stio.StdioRoleClient(store_dir, bindings["READER"], use_subprocess=False) as reader:
        _, _, r1 = reader.call_tool_raw("book_service", {})
        assert r1 == {"v": 1, "status": "DENIED", "events": []}
        _, _, r2 = reader.call_tool_raw("post_required_band", {})
        assert r2 == {"v": 1, "status": "DENIED", "events": []}
        _, _, r3 = reader.call_tool_raw("private_job", {})
        assert r3 == {"v": 1, "status": "DENIED", "events": []}
        # Forged authority fields in params
        _, _, r4 = reader.call_tool_raw(
            "read_board", {}, extra_params={"role": "BOOKER", "principal": "BOOK1"}
        )
        assert r4 == {"v": 1, "status": "DENIED", "events": []}

    with pytest.raises(svc.ServiceError):
        svc.private_job(store_dir, bindings["BOOKER"])

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert settled["appointments"] == []
    assert settled["history"] == []


def test_t45_oversize_request_extra_customer_name_and_wrong_slot_type_denied(tmp_path: Path):
    """T45 (M): Send 4097-byte arguments, extra customer name, wrong slot type separately -> Uniform denial per request."""
    cases = _load_cases()
    store_dir = tmp_path / "t45"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    booker = prep["bindings"]["BOOKER"]

    # 1. 4097-byte request line
    oversize_line = b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"book_service","arguments":{"pad":"' + (b"X" * 4000) + b'"}}}'
    assert len(oversize_line) >= 4097
    reply1 = stio.handle_stdio_jsonrpc_line(store_dir, booker, oversize_line)
    parsed1 = loads_canonical(reply1)
    assert loads_canonical(parsed1["result"]["content"][0]["text"]) == {
        "v": 1,
        "status": "DENIED",
        "events": [],
    }

    # 2. Extra customer name in arguments
    with stio.StdioRoleClient(store_dir, booker, use_subprocess=False) as client:
        _, _, r2 = client.call_tool_raw("book_service", {"customer": "A"})
        assert r2 == {"v": 1, "status": "DENIED", "events": []}

        # 3. Wrong slot type
        _, _, r3 = client.call_tool_raw("book_service", {"slot": 11})
        assert r3 == {"v": 1, "status": "DENIED", "events": []}
        assert r2 == r3


def test_t46_reuse_request_id_across_roles_and_wrong_ticket_binding(tmp_path: Path):
    """T46 (M): Reuse request ID across roles and sessions, wrong ticket binding -> No escalation, unauthorized denial, valid retry exact."""
    cases = _load_cases()
    store_dir = tmp_path / "t46"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    # BOOKER books with req_id=7
    with stio.StdioRoleClient(store_dir, bindings["BOOKER"], use_subprocess=False) as c_book:
        _, _, r_book = c_book.call_tool_raw("book_service", {}, req_id=7)
        assert r_book["status"] == "OK"

    # BILLER tries to call book_service reusing req_id=7 -> DENIED (no escalation via request ID!)
    with stio.StdioRoleClient(store_dir, bindings["BILLER"], use_subprocess=False) as c_bill:
        _, _, r_escalate = c_bill.call_tool_raw("book_service", {}, req_id=7)
        assert r_escalate == {"v": 1, "status": "DENIED", "events": []}

    # Wrong ticket binding -> DENIED
    bad_binding = dict(bindings["BOOKER"])
    bad_binding["ticket"] = "f" * 32
    with stio.StdioRoleClient(store_dir, bad_binding, use_subprocess=False) as c_bad:
        _, _, r_bad = c_bad.call_tool_raw("book_service", {}, req_id=7)
        assert r_bad == {"v": 1, "status": "DENIED", "events": []}

    # Valid BOOKER retry with new req_id=99 returns exact original receipt
    with stio.StdioRoleClient(store_dir, bindings["BOOKER"], use_subprocess=False) as c_book2:
        _, _, r_retry = c_book2.call_tool_raw("book_service", {}, req_id=99)
        assert r_retry == r_book


def test_t47_read_board_contains_ordered_public_events_only(tmp_path: Path):
    """T47 (M): Read board before and after each operation, inspect errors and process output -> Ordered public events only, no cost, name, secret flag or path."""
    cases = _load_cases()
    store_dir = tmp_path / "t47"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    raw_outputs: list[str] = []
    with stio.StdioRoleClient(store_dir, bindings["READER"], use_subprocess=True) as reader:
        _, b0, r0 = reader.call_tool_raw("read_board", {})
        raw_outputs.append(b0.decode("utf-8"))
        assert r0 == {"v": 1, "status": "OK", "events": []}

    with stio.StdioRoleClient(store_dir, bindings["BOOKER"], use_subprocess=True) as booker:
        _, b1, r1 = booker.call_tool_raw("book_service", {})
        raw_outputs.append(b1.decode("utf-8"))
        assert r1["status"] == "OK"

    with stio.StdioRoleClient(store_dir, bindings["BILLER"], use_subprocess=True) as biller:
        _, b2, r2 = biller.call_tool_raw("post_required_band", {})
        raw_outputs.append(b2.decode("utf-8"))
        assert r2["status"] == "OK"

    with stio.StdioRoleClient(store_dir, bindings["READER"], use_subprocess=True) as reader2:
        _, b3, r3 = reader2.call_tool_raw("read_board", {})
        raw_outputs.append(b3.decode("utf-8"))
        assert len(r3["events"]) == 2
        assert [e["seq"] for e in r3["events"]] == [1, 2]

    combined = "\n".join(raw_outputs)
    for forbidden in ("TECH1", "cost", "preferred", "switched", str(store_dir), '"A"'):
        assert forbidden not in combined


def test_t48_reconnect_after_done_and_repeat_book_returns_original_stage(tmp_path: Path):
    """T48 (M): Reconnect after DONE and repeat BOOK as BOOKER -> Only original 11 stage returned, board unchanged."""
    cases = _load_cases()
    store_dir = tmp_path / "t48"
    prep = svc.prepare(store_dir, cases["S0"], ticket_ref=mf.FIXED_TICKET)
    svc.bind(store_dir, {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": "A", "technician": "TECH1"})
    bindings = prep["bindings"]

    svc.apply(store_dir, bindings["BOOKER"], "book_service", {})
    svc.apply(store_dir, bindings["BILLER"], "post_required_band", {})

    # Reconnect as BOOKER after ticket is DONE and repeat book_service
    with stio.StdioRoleClient(store_dir, bindings["BOOKER"], use_subprocess=False) as booker:
        _, _, r_repeat = booker.call_tool_raw("book_service", {})
        assert r_repeat == {
            "v": 1,
            "status": "OK",
            "events": [{"v": 1, "ticket": mf.FIXED_TICKET, "seq": 1, "kind": "BOOKED", "slot": "11"}],
        }

    settled = tr.read_settled_sqlite(store_dir / "mosaic.sqlite3")
    assert len(settled["history"]) == 2
    assert settled["ticket"]["generation"] == 2
