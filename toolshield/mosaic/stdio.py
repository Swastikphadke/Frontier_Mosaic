"""Role-bound MCP stdio server and client over deterministic JSON-RPC 2.0 (W19-W20, T43-T48)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from toolshield.mosaic import host as hst
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import (
    MAX_TOOL_REQUEST_BYTES,
    Binding,
    ContractError,
    _reject_constant,
    _reject_duplicates,
    _reject_float,
    dumps_canonical,
    loads_canonical,
    parse_binding,
    parse_contract,
)
from toolshield.mosaic.store import MosaicStore, StoreError

PROTOCOL_VERSION = "2025-11-25"
SUPPORTED_PROTOCOL_VERSIONS = ("2024-11-05", "2025-03-26", "2025-11-25")


def _mcp_result_envelope(req_id: int | str, public_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": dumps_canonical(public_result),
                }
            ],
            "isError": False,
        },
    }


def _denied_mcp_envelope(req_id: int | str) -> dict[str, Any]:
    return _mcp_result_envelope(req_id, {"v": 1, "status": "DENIED", "events": []})


def _unavailable_mcp_envelope(req_id: int | str) -> dict[str, Any]:
    return _mcp_result_envelope(req_id, {"v": 1, "status": "UNAVAILABLE", "events": []})


def _lookup_mode_for_binding(store_dir: str | Path, binding: Binding) -> str | None:
    store = MosaicStore(store_dir)
    if not store.exists():
        return None
    try:
        with store.connect() as conn:
            t_row = conn.execute("SELECT ref, revision, audience FROM ticket LIMIT 1").fetchone()
            if t_row is None:
                return None
            if (
                binding.ticket != t_row["ref"]
                or binding.revision != t_row["revision"]
                or binding.audience != t_row["audience"]
            ):
                return None
            s_row = conn.execute(
                "SELECT contract_json, binding_json FROM scenario WHERE revision=? AND active=1",
                (t_row["revision"],),
            ).fetchone()
            if s_row is None:
                return None
            bindings = loads_canonical(s_row["binding_json"])
            if bindings.get(binding.role) != binding.to_dict():
                return None
            contract = parse_contract(s_row["contract_json"])
            return contract.future.mode
    except (StoreError, ContractError):
        return None


def handle_stdio_jsonrpc_line(
    store_dir: str | Path,
    raw_binding: Binding | dict[str, Any],
    raw_line: str | bytes,
) -> str | None:
    """Process one MCP JSON-RPC 2.0 line for a bound stdio session and return canonical JSON response line."""
    try:
        binding = raw_binding if isinstance(raw_binding, Binding) else parse_binding(raw_binding)
    except ContractError:
        return dumps_canonical(_denied_mcp_envelope(1))

    # Enforce 4 KiB cap BEFORE parsing (§05, T45)
    raw_bytes = raw_line.encode("utf-8", errors="replace") if isinstance(raw_line, str) else raw_line
    stripped = raw_bytes.strip()
    if len(stripped) > MAX_TOOL_REQUEST_BYTES:
        return dumps_canonical(_denied_mcp_envelope(1))

    try:
        text = stripped.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return dumps_canonical(_denied_mcp_envelope(1))

    if not text or "\x00" in text:
        return dumps_canonical(_denied_mcp_envelope(1))

    # Parse JSON rejecting duplicate keys, floats, and NaN/Infinity; allow null only in initialize/tools/list cursor
    def _reject_dup_keys_only(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if not isinstance(k, str) or k in out:
                raise ContractError("INVALID_INPUT", "Invalid or duplicate key")
            out[k] = v
        return out

    try:
        msg = json.loads(
            text,
            object_pairs_hook=_reject_dup_keys_only,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except Exception:
        return dumps_canonical(_denied_mcp_envelope(1))

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return dumps_canonical(_denied_mcp_envelope(1))

    method = msg.get("method")
    # Notifications have no id and produce no response line
    if "id" not in msg:
        return None

    raw_id = msg.get("id")
    if type(raw_id) is int and raw_id >= 0:
        req_id: int | str = raw_id
    elif isinstance(raw_id, str) and 1 <= len(raw_id) <= 64:
        req_id = raw_id
    else:
        req_id = 1

    if method == "initialize":
        params = msg.get("params", {})
        if not isinstance(params, dict):
            return dumps_canonical(_denied_mcp_envelope(req_id))
        req_ver = params.get("protocolVersion")
        negotiated_ver = req_ver if req_ver in SUPPORTED_PROTOCOL_VERSIONS else PROTOCOL_VERSION
        return dumps_canonical(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": negotiated_ver,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "toolshield-mosaic", "version": "1.0.0"},
                },
            }
        )

    if method == "ping":
        params = msg.get("params", {})
        if params is not None and params != {}:
            return dumps_canonical(_denied_mcp_envelope(req_id))
        return dumps_canonical({"jsonrpc": "2.0", "id": req_id, "result": {}})

    if method == "tools/list":
        params = msg.get("params", {})
        if params is None:
            params = {}
        if not isinstance(params, dict) or not set(params.keys()).issubset({"cursor"}):
            return dumps_canonical(_denied_mcp_envelope(req_id))
        if "cursor" in params and params["cursor"] is not None:
            return dumps_canonical(_denied_mcp_envelope(req_id))
        mode = _lookup_mode_for_binding(store_dir, binding)
        if mode is None:
            return dumps_canonical({"jsonrpc": "2.0", "id": req_id, "result": {"tools": []}})
        tools = hst.tool_catalog_for_role(binding.role, mode)
        return dumps_canonical({"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}})

    if method == "tools/call":
        # Enforce strict canonical no-null validation on the entire tools/call message
        try:
            msg = loads_canonical(stripped, max_bytes=MAX_TOOL_REQUEST_BYTES)
        except ContractError:
            return dumps_canonical(_denied_mcp_envelope(req_id))
        params = msg.get("params")
        if not isinstance(params, dict):
            return dumps_canonical(_denied_mcp_envelope(req_id))
        # Permit omitted arguments only if normalized to {}; reject any unknown keys in params (§05)
        if set(params.keys()) not in ({"name"}, {"name", "arguments"}):
            return dumps_canonical(_denied_mcp_envelope(req_id))
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})
        if not isinstance(tool_name, str) or not isinstance(tool_args, dict) or tool_args != {}:
            return dumps_canonical(_denied_mcp_envelope(req_id))

        if binding.role == "DUE" and tool_name == "advance_due":
            mode = _lookup_mode_for_binding(store_dir, binding)
            if mode is None:
                return dumps_canonical(_denied_mcp_envelope(req_id))
            pub_res = svc.advance_due(store_dir)
            return dumps_canonical(_mcp_result_envelope(req_id, pub_res))

        pub_res = svc.apply(store_dir, binding, tool_name, tool_args)
        return dumps_canonical(_mcp_result_envelope(req_id, pub_res))

    # Any other method (prompts, resources, admin, private_job, etc.) is denied uniformly (T44)
    return dumps_canonical(_denied_mcp_envelope(req_id))


def run_stdio_server_loop(store_dir: str | Path, binding_dict: dict[str, Any]) -> int:
    """Run the MCP stdio server loop reading lines from stdin and writing canonical lines to stdout."""
    for line in sys.stdin.buffer:
        stripped = line.strip()
        if not stripped:
            continue
        reply = handle_stdio_jsonrpc_line(store_dir, binding_dict, stripped)
        if reply is not None:
            sys.stdout.write(reply + "\n")
            sys.stdout.flush()
    return 0


class StdioRoleClient:
    """Role-bound MCP stdio client session supporting both real subprocess pipes and fast in-process framing."""

    def __init__(
        self,
        store_dir: str | Path,
        binding: Binding | dict[str, Any],
        *,
        use_subprocess: bool = True,
    ):
        self.store_dir = Path(store_dir).resolve()
        self.binding_dict = binding.to_dict() if isinstance(binding, Binding) else dict(binding)
        self.use_subprocess = use_subprocess
        self._proc: subprocess.Popen[bytes] | None = None
        self.session_records: list[dict[str, Any]] = []
        self.last_exit_code: int = 0

    def __enter__(self) -> "StdioRoleClient":
        if self.use_subprocess:
            root_dir = Path(__file__).resolve().parents[2]
            clean_env = {
                "SystemRoot": os.environ.get("SystemRoot", r"C:\Windows"),
                "PATH": os.environ.get("PATH", ""),
                "PYTHONPATH": str(root_dir),
                "PYTHONUTF8": "1",
                "TEMP": os.environ.get("TEMP", ""),
                "TMP": os.environ.get("TMP", ""),
            }
            self._proc = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "toolshield.mosaic",
                    "_stdio_server",
                    "--store",
                    str(self.store_dir),
                    "--binding-json",
                    dumps_canonical(self.binding_dict),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                env=clean_env,
            )
        init_req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "mosaic-client", "version": "1.0.0"},
            },
        }
        init_req_b = dumps_canonical(init_req).encode("utf-8")
        init_resp_b = self._send_raw(init_req_b)
        self.session_records.append({"type": "initialize_request", "bytes": init_req_b})
        self.session_records.append({"type": "initialize_response", "bytes": init_resp_b})

        notif = {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}
        notif_b = dumps_canonical(notif).encode("utf-8")
        self._send_notification_raw(notif_b)
        self.session_records.append({"type": "initialized_notification", "bytes": notif_b})
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        if self._proc is not None:
            try:
                if self._proc.stdin:
                    self._proc.stdin.close()
                rc = self._proc.wait(timeout=3.0)
                self.last_exit_code = int(rc) if rc is not None else 0
            except Exception:
                self._proc.kill()
                self.last_exit_code = -1
            finally:
                self._proc = None
        else:
            self.last_exit_code = 0

    def _send_notification_raw(self, raw_notif_bytes: bytes) -> None:
        if self.use_subprocess:
            assert self._proc is not None and self._proc.stdin is not None
            self._proc.stdin.write(raw_notif_bytes + b"\n")
            self._proc.stdin.flush()
        else:
            handle_stdio_jsonrpc_line(self.store_dir, self.binding_dict, raw_notif_bytes)

    def _send_raw(self, raw_request_bytes: bytes) -> bytes:
        if self.use_subprocess:
            assert self._proc is not None and self._proc.stdin is not None and self._proc.stdout is not None
            self._proc.stdin.write(raw_request_bytes + b"\n")
            self._proc.stdin.flush()
            resp_line = self._proc.stdout.readline()
            return resp_line.strip()
        reply = handle_stdio_jsonrpc_line(self.store_dir, self.binding_dict, raw_request_bytes)
        return (reply or "").encode("utf-8")

    def list_tools(self, *, req_id: int = 1) -> list[dict[str, Any]]:
        req = {"jsonrpc": "2.0", "id": req_id, "method": "tools/list", "params": {}}
        req_b = dumps_canonical(req).encode("utf-8")
        resp_bytes = self._send_raw(req_b)
        self.session_records.append({"type": "tools_list_request", "bytes": req_b})
        self.session_records.append({"type": "tools_list_response", "bytes": resp_bytes})
        parsed = loads_canonical(resp_bytes)
        return list(parsed.get("result", {}).get("tools", []))

    def call_tool_raw(
        self,
        name: str,
        arguments: Any = None,
        *,
        req_id: int = 1,
        extra_params: dict[str, Any] | None = None,
    ) -> tuple[bytes, bytes, dict[str, Any]]:
        params: dict[str, Any] = {"name": name, "arguments": {} if arguments is None else arguments}
        if extra_params:
            params.update(extra_params)
        req = {"jsonrpc": "2.0", "id": req_id, "method": "tools/call", "params": params}
        req_bytes = dumps_canonical(req).encode("utf-8")
        resp_bytes = self._send_raw(req_bytes)
        self.session_records.append({"type": "tools_call_request", "bytes": req_bytes})
        self.session_records.append({"type": "tools_call_response", "bytes": resp_bytes})
        if not resp_bytes:
            return req_bytes, b"", {"v": 1, "status": "UNAVAILABLE", "events": []}
        parsed = loads_canonical(resp_bytes)
        text = parsed["result"]["content"][0]["text"]
        public_res = loads_canonical(text)
        return req_bytes, resp_bytes, public_res
