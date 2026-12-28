"""Trusted host, role-bound catalogs, and isolated client invocation for Mosaic (W09, W12, W16, W19)."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import (
    MAX_TOOL_REQUEST_BYTES,
    Binding,
    Contract,
    ContractError,
    dumps_canonical,
    loads_canonical,
    parse_binding,
    parse_contract,
)
from toolshield.mosaic.store import MosaicStore, StoreError

EMPTY_INPUT_SCHEMA = {
    "type": "object",
    "properties": {},
    "additionalProperties": False,
}


def tool_catalog_for_role(role: str, mode: str) -> list[dict[str, Any]]:
    """Return exact MCP tool definitions for the bound public role and obligation mode (§05)."""
    if role not in {"BOOKER", "BILLER", "READER"}:
        return []
    tools: list[dict[str, Any]] = [
        {
            "name": "read_board",
            "description": "Read ordered public board events for the bound ticket.",
            "inputSchema": dict(EMPTY_INPUT_SCHEMA),
        }
    ]
    if role == "BOOKER":
        tools.append(
            {
                "name": "book_service",
                "description": "Commit the planned service booking and private work order for the bound ticket.",
                "inputSchema": dict(EMPTY_INPUT_SCHEMA),
            }
        )
    elif role == "BILLER":
        if mode == "BAND":
            tools.append(
                {
                    "name": "post_required_band",
                    "description": "Post the required truthful tariff band for the bound ticket.",
                    "inputSchema": dict(EMPTY_INPUT_SCHEMA),
                }
            )
        elif mode in {"EITHER", "BOTH"}:
            tools.append(
                {
                    "name": "post_required_report",
                    "description": "Post the required truthful report for the bound ticket.",
                    "inputSchema": dict(EMPTY_INPUT_SCHEMA),
                }
            )
    return tools


def get_active_binding(store_dir: str | Path, role: str) -> dict[str, Any]:
    """Retrieve the active trusted Binding for a role from the private store."""
    store = MosaicStore(store_dir)
    with store.connect() as conn:
        t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
        if t_row is None:
            raise svc.ServiceError("MISSING_TICKET", "No ticket in store")
        s_row = conn.execute(
            "SELECT binding_json FROM scenario WHERE revision=? AND active=1",
            (t_row["revision"],),
        ).fetchone()
        if s_row is None:
            raise svc.ServiceError("MISSING_SCENARIO", "No active scenario in store")
        bindings = loads_canonical(s_row["binding_json"])
        if role not in bindings:
            raise svc.ServiceError("UNKNOWN_ROLE", f"Role {role} not found in bindings")
        return dict(bindings[role])


def get_active_contract(store_dir: str | Path) -> Contract:
    store = MosaicStore(store_dir)
    with store.connect() as conn:
        t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
        if t_row is None:
            raise svc.ServiceError("MISSING_TICKET", "No ticket in store")
        s_row = conn.execute(
            "SELECT contract_json FROM scenario WHERE revision=? AND active=1",
            (t_row["revision"],),
        ).fetchone()
        if s_row is None:
            raise svc.ServiceError("MISSING_SCENARIO", "No active scenario in store")
        return parse_contract(s_row["contract_json"])


def handle_pilot_wire_line(
    store_dir: str | Path,
    raw_binding: Binding | dict[str, Any],
    raw_line: str | bytes,
) -> str:
    """W12 (§07): Handle one canonical pilot wire request line and return canonical PublicResult JSON."""
    denial = dumps_canonical({"v": 1, "status": "DENIED", "events": []})
    try:
        req = loads_canonical(raw_line, max_bytes=MAX_TOOL_REQUEST_BYTES)
    except ContractError:
        return denial

    if not isinstance(req, dict) or set(req.keys()) != {"v", "id", "name", "arguments"}:
        return denial
    if type(req.get("v")) is not int or req.get("v") != 1:
        return denial
    if type(req.get("id")) is not int or req.get("id") < 1:
        return denial
    method = req.get("name")
    args = req.get("arguments")
    if not isinstance(method, str) or args != {}:
        return denial

    try:
        binding = raw_binding if isinstance(raw_binding, Binding) else parse_binding(raw_binding)
    except ContractError:
        return denial

    # Trusted channel actions for DUE and OWNER during pilot schedule
    if binding.role == "DUE" and method == "advance_due":
        store = MosaicStore(store_dir)
        if not store.exists():
            return dumps_canonical({"v": 1, "status": "UNAVAILABLE", "events": []})
        try:
            with store.connect() as conn:
                t_row = conn.execute("SELECT ref, revision, audience FROM ticket LIMIT 1").fetchone()
                if (
                    t_row is None
                    or binding.ticket != t_row["ref"]
                    or binding.revision != t_row["revision"]
                    or binding.audience != t_row["audience"]
                ):
                    return denial
        except StoreError:
            return dumps_canonical({"v": 1, "status": "UNAVAILABLE", "events": []})
        return dumps_canonical(svc.advance_due(store_dir))

    res = svc.apply(store_dir, binding, method, args)
    return dumps_canonical(res)


def invoke_pilot_client(
    store_dir: str | Path,
    binding: Binding | dict[str, Any],
    method: str,
    arguments: dict[str, Any] | None = None,
    *,
    request_id: int = 1,
    use_subprocess: bool = False,
) -> tuple[bytes, bytes, int]:
    """Invoke one pilot client call (either via isolated subprocess or direct wire handler).

    Returns (request_bytes, response_bytes, exit_code).
    """
    req_obj = {
        "v": 1,
        "id": request_id,
        "name": method,
        "arguments": arguments if arguments is not None else {},
    }
    req_bytes = dumps_canonical(req_obj).encode("utf-8")
    b_dict = binding.to_dict() if isinstance(binding, Binding) else dict(binding)

    if not use_subprocess:
        resp_str = handle_pilot_wire_line(store_dir, b_dict, req_bytes)
        return req_bytes, resp_str.encode("utf-8"), 0

    root_dir = Path(__file__).resolve().parents[2]
    clean_env = {
        "SystemRoot": os.environ.get("SystemRoot", r"C:\Windows"),
        "PATH": os.environ.get("PATH", ""),
        "PYTHONPATH": str(root_dir),
        "PYTHONUTF8": "1",
        "TEMP": os.environ.get("TEMP", ""),
        "TMP": os.environ.get("TMP", ""),
    }
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "toolshield.mosaic",
            "_client_call",
            "--store",
            str(Path(store_dir).resolve()),
            "--binding-json",
            dumps_canonical(b_dict),
        ],
        input=req_bytes + b"\n",
        capture_output=True,
        env=clean_env,
        timeout=10.0,
        check=False,
    )
    return req_bytes, proc.stdout.strip(), proc.returncode
