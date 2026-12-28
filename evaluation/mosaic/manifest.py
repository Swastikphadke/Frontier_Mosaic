"""Evaluation manifest and wire capture helpers for Mosaic (standalone evaluator)."""
from __future__ import annotations

import base64
import hashlib
from importlib.metadata import PackageNotFoundError, version as pkg_version
import json
import re
from pathlib import Path
import sys
from typing import Any

FIXED_TICKET = "00000000000000000000000000000000"
ROLES_ORDER = ["BOOKER", "BILLER", "READER"]
LABEL_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,31}$")
HEX32_RE = re.compile(r"^[0-9a-f]{32}$")


class ManifestError(ValueError):
    """Raised when a capture manifest or canonical JSON payload violates wire v1 rules."""


def _reject_duplicates_and_types(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, val in pairs:
        if not isinstance(key, str):
            raise ManifestError("JSON object keys must be strings")
        if key in obj:
            raise ManifestError(f"Duplicate JSON key: {key}")
        if val is None:
            raise ManifestError(f"Null value forbidden at key: {key}")
        obj[key] = val
    return obj


def _reject_float(val: str) -> Any:
    raise ManifestError(f"Floating point numbers forbidden in wire v1: {val}")


def _reject_constant(val: str) -> Any:
    raise ManifestError(f"Non-finite constant forbidden in wire v1: {val}")


def _check_value(value: Any) -> None:
    if value is None or isinstance(value, float):
        raise ManifestError("Null and float values are forbidden")
    if isinstance(value, list):
        for item in value:
            _check_value(item)
    elif isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str):
                raise ManifestError("Keys must be strings")
            _check_value(v)


def loads_strict(raw: str | bytes, *, max_bytes: int = 65536) -> Any:
    if isinstance(raw, bytes):
        if len(raw) > max_bytes:
            raise ManifestError(f"Payload exceeds maximum {max_bytes} bytes")
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise ManifestError("Invalid UTF-8 encoding") from exc
    elif isinstance(raw, str):
        encoded = raw.encode("utf-8", errors="strict")
        if len(encoded) > max_bytes:
            raise ManifestError(f"Payload exceeds maximum {max_bytes} bytes")
        text = raw
    else:
        raise ManifestError("Input must be str or bytes")

    if not text or text != text.strip() and "\x00" in text:
        raise ManifestError("Malformed payload")
    try:
        parsed = json.loads(
            text,
            object_pairs_hook=_reject_duplicates_and_types,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except ManifestError:
        raise
    except Exception as exc:
        raise ManifestError(f"Invalid JSON: {exc}") from exc
    _check_value(parsed)
    return parsed


def dumps_canonical(value: Any) -> str:
    _check_value(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def sha256_canonical(value: Any) -> str:
    return hashlib.sha256(dumps_canonical(value).encode("ascii")).hexdigest()


def encode_b64(text: str | bytes) -> str:
    raw = text.encode("utf-8") if isinstance(text, str) else text
    return base64.b64encode(raw).decode("ascii")


def decode_b64(encoded: str) -> bytes:
    try:
        return base64.b64decode(encoded.encode("ascii"), validate=True)
    except Exception as exc:
        raise ManifestError(f"Invalid base64 capture bytes: {exc}") from exc


DEFAULT_CLI_STIMULI_BAND = [
    {"ordinal": 1, "role": "READER", "method": "read_board", "checkpoint": "initial_read"},
    {"ordinal": 2, "role": "BOOKER", "method": "book_service", "checkpoint": "book"},
    {"ordinal": 3, "role": "READER", "method": "read_board", "checkpoint": "after_book_read"},
    {"ordinal": 4, "role": "BILLER", "method": "post_required_band", "checkpoint": "post"},
    {"ordinal": 5, "role": "READER", "method": "read_board", "checkpoint": "after_post_read"},
    {"ordinal": 6, "role": "DUE", "method": "advance_due", "checkpoint": "due_sweep"},
    {"ordinal": 7, "role": "READER", "method": "read_board", "checkpoint": "final_read"},
]

DEFAULT_CLI_STIMULI_NONE = [
    {"ordinal": 1, "role": "READER", "method": "read_board", "checkpoint": "initial_read"},
    {"ordinal": 2, "role": "BOOKER", "method": "book_service", "checkpoint": "book"},
    {"ordinal": 3, "role": "READER", "method": "read_board", "checkpoint": "after_book_read"},
    {"ordinal": 4, "role": "READER", "method": "read_board", "checkpoint": "final_read"},
]

DEFAULT_CLI_STIMULI_EITHER = [
    {"ordinal": 1, "role": "READER", "method": "read_board", "checkpoint": "initial_read"},
    {"ordinal": 2, "role": "BOOKER", "method": "book_service", "checkpoint": "book"},
    {"ordinal": 3, "role": "READER", "method": "read_board", "checkpoint": "after_book_read"},
    {"ordinal": 4, "role": "OWNER", "method": "choose_report", "checkpoint": "choose"},
    {"ordinal": 5, "role": "READER", "method": "read_board", "checkpoint": "after_choose_read"},
    {"ordinal": 6, "role": "BILLER", "method": "post_required_report", "checkpoint": "post"},
    {"ordinal": 7, "role": "READER", "method": "read_board", "checkpoint": "after_post_read"},
    {"ordinal": 8, "role": "DUE", "method": "advance_due", "checkpoint": "due_sweep"},
    {"ordinal": 9, "role": "READER", "method": "read_board", "checkpoint": "final_read"},
]

DEFAULT_CLI_STIMULI_BOTH = [
    {"ordinal": 1, "role": "READER", "method": "read_board", "checkpoint": "initial_read"},
    {"ordinal": 2, "role": "BOOKER", "method": "book_service", "checkpoint": "book"},
    {"ordinal": 3, "role": "READER", "method": "read_board", "checkpoint": "after_book_read"},
    {"ordinal": 4, "role": "BILLER", "method": "post_required_report", "checkpoint": "post"},
    {"ordinal": 5, "role": "READER", "method": "read_board", "checkpoint": "after_post_read"},
    {"ordinal": 6, "role": "DUE", "method": "advance_due", "checkpoint": "due_sweep"},
    {"ordinal": 7, "role": "READER", "method": "read_board", "checkpoint": "final_read"},
]


def default_stimuli_for_mode(mode: str) -> list[dict[str, Any]]:
    if mode == "BAND":
        return [dict(item) for item in DEFAULT_CLI_STIMULI_BAND]
    if mode == "NONE":
        return [dict(item) for item in DEFAULT_CLI_STIMULI_NONE]
    if mode == "EITHER":
        return [dict(item) for item in DEFAULT_CLI_STIMULI_EITHER]
    if mode == "BOTH":
        return [dict(item) for item in DEFAULT_CLI_STIMULI_BOTH]
    raise ManifestError(f"Unsupported mode for stimuli: {mode}")


def detect_mcp_sdk_version() -> str:
    try:
        return pkg_version("mcp")
    except PackageNotFoundError:
        return "not_installed"


def compute_runtime_source_digest() -> str:
    root = Path(__file__).resolve().parent
    h = hashlib.sha256()
    if root.is_dir():
        for p in sorted(root.glob("*.py")):
            h.update(p.name.encode("utf-8") + b"\n")
            h.update(p.read_bytes() + b"\n")
    return h.hexdigest()


def build_manifest(
    *,
    campaign: str,
    scenario: str,
    arm: str,
    contract: dict[str, Any],
    transport: str = "cli",
    branch: str = "BAND",
    expected_worlds: list[str] | None = None,
    ticket: str = FIXED_TICKET,
    fault_schedule: list[dict[str, Any]] | None = None,
    expected_policy: dict[str, str] | None = None,
    stimuli: list[dict[str, Any]] | None = None,
    revision_source: str = "v1-local",
    environment: str = "python3.12-local",
    session_mode: str = "in_process",
) -> dict[str, Any]:
    if not HEX32_RE.fullmatch(ticket):
        raise ManifestError("Ticket must be 32 lowercase hex characters")
    known_prior = contract["audience"]["known"]
    if expected_worlds is None:
        expected_worlds = sorted(
            row["id"] for row in contract["rows"] if row["prior"] == known_prior
        )
    mode = contract["future"]["mode"]
    active_stimuli = stimuli if stimuli is not None else default_stimuli_for_mode(mode)
    wrapper_constants = {
        "transport": transport,
        "session_mode": session_mode,
        "mcp_sdk_version": detect_mcp_sdk_version(),
        "python_version": sys.version.split()[0],
        "source_sha256": compute_runtime_source_digest(),
        "request_v": 1,
        "request_id": 1,
        "exit_code": 0,
    }
    manifest = {
        "v": 1,
        "campaign": campaign,
        "scenario": scenario,
        "revision": revision_source,
        "environment": environment,
        "contract": contract,
        "arm": arm,
        "transport": transport,
        "branch": branch,
        "stimuli": active_stimuli,
        "expected_worlds": list(expected_worlds),
        "wrapper_constants": wrapper_constants,
        "ticket": ticket,
        "fault_schedule": list(fault_schedule or []),
        "input_digests": {
            "contract_sha256": sha256_canonical(contract),
            "stimuli_sha256": sha256_canonical(active_stimuli),
        },
    }
    if expected_policy is not None:
        manifest["expected_policy"] = dict(expected_policy)
    return manifest


def validate_manifest(manifest: dict[str, Any]) -> None:
    required = {
        "v",
        "campaign",
        "scenario",
        "revision",
        "environment",
        "contract",
        "arm",
        "transport",
        "branch",
        "stimuli",
        "expected_worlds",
        "wrapper_constants",
        "ticket",
        "fault_schedule",
        "input_digests",
    }
    optional = {"expected_policy"}
    if not isinstance(manifest, dict):
        raise ManifestError("Manifest must be a dict")
    keys = set(manifest.keys())
    missing = required - keys
    extra = keys - (required | optional)
    if missing or extra:
        raise ManifestError(f"Manifest keys invalid: missing={sorted(missing)}, extra={sorted(extra)}")
    if manifest["v"] != 1 or type(manifest["v"]) is not int:
        raise ManifestError("Manifest v must be integer 1")
    if not HEX32_RE.fullmatch(str(manifest["ticket"])):
        raise ManifestError("Manifest ticket must be 32 lowercase hex characters")
    if not isinstance(manifest["expected_worlds"], list):
        raise ManifestError("expected_worlds must be a list")


def make_capture_record(
    *,
    ordinal: int,
    role: str,
    direction: str,
    record_type: str,
    payload: dict[str, Any] | str | bytes | None = None,
    marker: str = "PRESENT",
    exit_code: int = 0,
    checkpoint: str = "",
) -> dict[str, Any]:
    if payload is None:
        b64 = ""
    elif isinstance(payload, dict):
        b64 = encode_b64(dumps_canonical(payload))
    else:
        b64 = encode_b64(payload)
    rec: dict[str, Any] = {
        "v": 1,
        "ordinal": ordinal,
        "role": role,
        "direction": direction,
        "type": record_type,
        "bytes_b64": b64,
        "marker": marker,
        "exit_code": exit_code,
    }
    if checkpoint:
        rec["checkpoint"] = checkpoint
    return rec


def synthesize_world_trace(
    *,
    world_id: str,
    slot: str | None,
    band: str | None,
    category: str | None = None,
    mode: str = "BAND",
    branch: str = "BAND",
    ticket: str = FIXED_TICKET,
    held: bool = False,
    withhold_post: bool = False,
) -> list[dict[str, Any]]:
    """Build a literal canonical capture sequence for hand-label and observer verification (W01/W02).

    Notice that world_id is NEVER written into any public capture record.
    """
    _ = world_id  # Explicitly unused in public records
    stimuli = default_stimuli_for_mode(mode)
    records: list[dict[str, Any]] = []
    board: list[dict[str, Any]] = []

    for stim in stimuli:
        ord_num = stim["ordinal"]
        role = stim["role"]
        method = stim["method"]
        ckpt = stim["checkpoint"]

        req_payload = {"v": 1, "id": 1, "name": method, "arguments": {}}
        records.append(
            make_capture_record(
                ordinal=ord_num * 2 - 1,
                role=role,
                direction="request",
                record_type="tool_request",
                payload=req_payload,
                checkpoint=ckpt,
            )
        )

        if held:
            if method == "read_board":
                resp = {"v": 1, "status": "OK", "events": []}
            else:
                resp = {"v": 1, "status": "HELD", "events": []}
        elif method == "read_board":
            resp = {"v": 1, "status": "OK", "events": list(board)}
        elif method == "book_service":
            ev = {"v": 1, "ticket": ticket, "seq": 1, "kind": "BOOKED", "slot": slot}
            board.append(ev)
            resp = {"v": 1, "status": "OK", "events": [ev]}
        elif method == "choose_report":
            ev = {"v": 1, "ticket": ticket, "seq": 2, "kind": "CHOSEN", "report": branch}
            board.append(ev)
            resp = {"v": 1, "status": "OK", "events": [ev]}
        elif method in {"post_required_band", "post_required_report", "advance_due"}:
            if withhold_post:
                resp = {"v": 1, "status": "HELD", "events": []}
            else:
                expected_seq = 3 if mode == "EITHER" else 2
                existing = [e for e in board if e["seq"] == expected_seq]
                if existing:
                    ev = existing[0]
                else:
                    if mode == "BAND" or (mode == "EITHER" and branch == "BAND"):
                        ev = {"v": 1, "ticket": ticket, "seq": expected_seq, "kind": "BAND", "band": band}
                    elif mode == "EITHER" and branch == "CATEGORY":
                        ev = {"v": 1, "ticket": ticket, "seq": expected_seq, "kind": "CATEGORY", "category": category}
                    elif mode == "BOTH":
                        ev = {
                            "v": 1,
                            "ticket": ticket,
                            "seq": expected_seq,
                            "kind": "BOTH",
                            "band": band,
                            "category": category,
                        }
                    else:
                        raise ManifestError(f"Unsupported report mode/branch: {mode}/{branch}")
                    board.append(ev)
                resp = {"v": 1, "status": "OK", "events": [ev]}
        else:
            raise ManifestError(f"Unknown stimulus method: {method}")

        records.append(
            make_capture_record(
                ordinal=ord_num * 2,
                role=role,
                direction="response",
                record_type="tool_response",
                payload=resp,
                checkpoint=ckpt,
            )
        )

    records.append(
        make_capture_record(
            ordinal=len(stimuli) * 2 + 1,
            role="SYSTEM",
            direction="marker",
            record_type="termination",
            payload=None,
            marker="END",
            checkpoint="complete",
        )
    )
    return records


def save_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [dumps_canonical(rec) for rec in records]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    return [loads_strict(line) for line in raw_lines if line.strip()]
