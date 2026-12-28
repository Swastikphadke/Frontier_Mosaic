"""Normative wire v1 contracts, schema validation, and world enumeration (A01, W04)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from typing import Any

MAX_CONTRACT_BYTES = 65536
MAX_TOOL_REQUEST_BYTES = 4096
MAX_CANDIDATE_MAPPINGS = 4096
MAX_REVISION = (1 << 31) - 1

ID_RE = re.compile(r"^[A-Z]$")
LABEL_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,31}$")
HEX32_RE = re.compile(r"^[0-9a-f]{32}$")
ALLOWED_SLOTS = ("09", "11")
ALLOWED_BANDS = ("Red", "Blue")
ALLOWED_CATEGORIES = ("X", "Y")
ALLOWED_MODES = ("BAND", "NONE", "EITHER", "BOTH")
PUBLIC_ROLES = ("BOOKER", "BILLER", "READER")
ALL_ROLES = ("BOOKER", "BILLER", "READER", "TECH", "OWNER", "DUE")


class ContractError(ValueError):
    """Raised when a public Contract, Intake, or request violates wire v1 rules."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _is_strict_int(val: Any) -> bool:
    return type(val) is int


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if not isinstance(k, str):
            raise ContractError("INVALID_INPUT", "Object keys must be strings")
        if k in out:
            raise ContractError("INVALID_INPUT", f"Duplicate JSON key: {k}")
        if v is None:
            raise ContractError("INVALID_INPUT", f"Null value forbidden at key: {k}")
        out[k] = v
    return out


def _reject_float(val: str) -> Any:
    raise ContractError("INVALID_INPUT", f"Floating point value forbidden: {val}")


def _reject_constant(val: str) -> Any:
    raise ContractError("INVALID_INPUT", f"Non-finite constant forbidden: {val}")


def _check_no_null_or_float(val: Any) -> None:
    if val is None or isinstance(val, float):
        raise ContractError("INVALID_INPUT", "Null and float values are forbidden")
    if isinstance(val, list):
        for item in val:
            _check_no_null_or_float(item)
    elif isinstance(val, dict):
        for k, v in val.items():
            if not isinstance(k, str):
                raise ContractError("INVALID_INPUT", "Keys must be strings")
            _check_no_null_or_float(v)


def loads_canonical(raw: str | bytes, *, max_bytes: int = MAX_CONTRACT_BYTES) -> Any:
    if isinstance(raw, bytes):
        if len(raw) > max_bytes:
            raise ContractError("INVALID_INPUT", f"Input exceeds maximum {max_bytes} bytes")
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise ContractError("INVALID_INPUT", "Malformed UTF-8 bytes") from exc
    elif isinstance(raw, str):
        try:
            encoded = raw.encode("utf-8", errors="strict")
        except UnicodeEncodeError as exc:
            raise ContractError("INVALID_INPUT", "Malformed UTF-8 string") from exc
        if len(encoded) > max_bytes:
            raise ContractError("INVALID_INPUT", f"Input exceeds maximum {max_bytes} bytes")
        text = raw
    else:
        raise ContractError("INVALID_INPUT", "Input must be str or bytes")

    if not text or "\x00" in text:
        raise ContractError("INVALID_INPUT", "Empty or NUL-containing JSON input")
    try:
        parsed = json.loads(
            text,
            object_pairs_hook=_reject_duplicates,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except ContractError:
        raise
    except Exception as exc:
        raise ContractError("INVALID_INPUT", f"Malformed JSON: {exc}") from exc
    _check_no_null_or_float(parsed)
    return parsed


def dumps_canonical(value: Any) -> str:
    _check_no_null_or_float(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def digest_canonical(value: Any) -> str:
    return hashlib.sha256(dumps_canonical(value).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class Option:
    slot: str
    cost: int

    def to_dict(self) -> dict[str, Any]:
        return {"slot": self.slot, "cost": self.cost}


@dataclass(frozen=True)
class Customer:
    id: str
    prior: str
    band: str
    preferred: str
    options: tuple[Option, ...]
    category: str | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "id": self.id,
            "prior": self.prior,
            "band": self.band,
            "preferred": self.preferred,
            "options": [o.to_dict() for o in self.options],
        }
        if self.category is not None:
            d["category"] = self.category
        return d


@dataclass(frozen=True)
class Audience:
    id: str
    roles: tuple[str, ...]
    known: str

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "roles": list(self.roles), "known": self.known}


@dataclass(frozen=True)
class Obligation:
    mode: str
    due: int

    def to_dict(self) -> dict[str, Any]:
        return {"mode": self.mode, "due": self.due}


@dataclass(frozen=True)
class World:
    id: str
    band: str
    prior: str
    preferred: str
    options: tuple[Option, ...]
    category: str | None = None

    def cost_for_slot(self, slot: str) -> int:
        for opt in self.options:
            if opt.slot == slot:
                return opt.cost
        raise ContractError("INVALID_INPUT", f"Slot {slot} not authorized for {self.id}")

    def allowed_slots(self) -> tuple[str, ...]:
        return tuple(opt.slot for opt in self.options)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "id": self.id,
            "band": self.band,
            "prior": self.prior,
            "preferred": self.preferred,
            "options": [o.to_dict() for o in self.options],
        }
        if self.category is not None:
            d["category"] = self.category
        return d


@dataclass(frozen=True)
class Contract:
    v: int
    revision: int
    audience: Audience
    k: int
    rows: tuple[Customer, ...]
    future: Obligation

    def to_dict(self) -> dict[str, Any]:
        return {
            "v": self.v,
            "revision": self.revision,
            "audience": self.audience.to_dict(),
            "k": self.k,
            "rows": [r.to_dict() for r in self.rows],
            "future": self.future.to_dict(),
        }

    def canonical_json(self) -> str:
        return dumps_canonical(self.to_dict())

    def sha256(self) -> str:
        return digest_canonical(self.to_dict())


@dataclass(frozen=True)
class Intake:
    v: int
    ticket: str
    revision: int
    actual: str
    technician: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "v": self.v,
            "ticket": self.ticket,
            "revision": self.revision,
            "actual": self.actual,
            "technician": self.technician,
        }


@dataclass(frozen=True)
class Binding:
    ticket: str
    revision: int
    role: str
    audience: str
    principal: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "ticket": self.ticket,
            "revision": self.revision,
            "role": self.role,
            "audience": self.audience,
            "principal": self.principal,
        }


def parse_contract(raw: str | bytes | dict[str, Any], *, allow_tier_b: bool = True) -> Contract:
    """Parse and strictly validate a public Contract per §05 and A01."""
    if isinstance(raw, (str, bytes)):
        data = loads_canonical(raw, max_bytes=MAX_CONTRACT_BYTES)
    elif isinstance(raw, dict):
        # Round-trip through canonical validation to catch floats/nulls
        data = loads_canonical(dumps_canonical(raw), max_bytes=MAX_CONTRACT_BYTES)
    else:
        raise ContractError("INVALID_INPUT", "Contract input must be JSON bytes, str, or dict")

    if not isinstance(data, dict):
        raise ContractError("INVALID_INPUT", "Contract root must be a JSON object")

    expected_top_keys = {"v", "revision", "audience", "k", "rows", "future"}
    if set(data.keys()) != expected_top_keys:
        raise ContractError("INVALID_INPUT", "Contract has missing or unknown top-level keys")

    v = data["v"]
    if not _is_strict_int(v) or v != 1:
        raise ContractError("UNSUPPORTED", f"Unsupported contract version: {v}")

    revision = data["revision"]
    if not _is_strict_int(revision) or not (1 <= revision <= MAX_REVISION):
        raise ContractError("INVALID_INPUT", f"Invalid revision: {revision}")

    # Validate Audience
    aud_raw = data["audience"]
    if not isinstance(aud_raw, dict) or set(aud_raw.keys()) != {"id", "roles", "known"}:
        raise ContractError("INVALID_INPUT", "Invalid audience object")
    aud_id = aud_raw["id"]
    aud_known = aud_raw["known"]
    aud_roles = aud_raw["roles"]
    if not isinstance(aud_id, str) or not LABEL_RE.fullmatch(aud_id):
        raise ContractError("INVALID_INPUT", "Invalid audience.id label")
    if not isinstance(aud_known, str) or not LABEL_RE.fullmatch(aud_known):
        raise ContractError("INVALID_INPUT", "Invalid audience.known label")
    if not isinstance(aud_roles, list) or tuple(aud_roles) != PUBLIC_ROLES:
        raise ContractError("INVALID_INPUT", "audience.roles must be exactly ['BOOKER','BILLER','READER']")
    audience = Audience(id=aud_id, roles=PUBLIC_ROLES, known=aud_known)

    # Validate Obligation (future)
    fut_raw = data["future"]
    if not isinstance(fut_raw, dict) or set(fut_raw.keys()) != {"mode", "due"}:
        raise ContractError("INVALID_INPUT", "Invalid future obligation object")
    mode = fut_raw["mode"]
    due = fut_raw["due"]
    if not isinstance(mode, str) or mode not in ALLOWED_MODES:
        raise ContractError("INVALID_INPUT", f"Unsupported future mode: {mode}")
    if not allow_tier_b and mode in {"EITHER", "BOTH"}:
        raise ContractError("UNSUPPORTED", f"Tier B mode {mode} is disabled")
    if not _is_strict_int(due):
        raise ContractError("INVALID_INPUT", "future.due must be an integer")
    if mode == "NONE" and due != 0:
        raise ContractError("INVALID_INPUT", "NONE mode requires due == 0")
    if mode != "NONE" and due != 1:
        raise ContractError("INVALID_INPUT", f"{mode} mode requires due == 1")
    future = Obligation(mode=mode, due=due)

    # Validate rows (Customers)
    rows_raw = data["rows"]
    if not isinstance(rows_raw, list) or not (2 <= len(rows_raw) <= 12):
        raise ContractError("INVALID_INPUT", "Contract rows must contain 2 to 12 customers")

    k = data["k"]
    if not _is_strict_int(k) or not (2 <= k <= len(rows_raw)):
        raise ContractError("INVALID_INPUT", f"Invalid k threshold: {k}")

    seen_ids: set[str] = set()
    customers: list[Customer] = []
    requires_category = mode in {"EITHER", "BOTH"}

    for row in rows_raw:
        if not isinstance(row, dict):
            raise ContractError("INVALID_INPUT", "Customer row must be an object")
        req_keys = {"id", "prior", "band", "preferred", "options"}
        allowed_keys = req_keys | ({"category"} if requires_category else set())
        if set(row.keys()) != allowed_keys:
            raise ContractError("INVALID_INPUT", f"Customer row keys invalid for mode {mode}")

        cid = row["id"]
        if not isinstance(cid, str) or not ID_RE.fullmatch(cid):
            raise ContractError("INVALID_INPUT", f"Invalid customer id: {cid}")
        if cid in seen_ids:
            raise ContractError("INVALID_INPUT", f"Duplicate customer id: {cid}")
        seen_ids.add(cid)

        prior = row["prior"]
        if not isinstance(prior, str) or not LABEL_RE.fullmatch(prior):
            raise ContractError("INVALID_INPUT", f"Invalid prior label on {cid}")

        band = row["band"]
        if not isinstance(band, str) or band not in ALLOWED_BANDS:
            raise ContractError("INVALID_INPUT", f"Invalid band on {cid}: {band}")

        preferred = row["preferred"]
        if not isinstance(preferred, str) or preferred not in ALLOWED_SLOTS:
            raise ContractError("INVALID_INPUT", f"Invalid preferred slot on {cid}: {preferred}")

        cat: str | None = None
        if requires_category:
            cat_val = row["category"]
            if not isinstance(cat_val, str) or cat_val not in ALLOWED_CATEGORIES:
                raise ContractError("INVALID_INPUT", f"Invalid category on {cid}: {cat_val}")
            cat = cat_val

        opts_raw = row["options"]
        if not isinstance(opts_raw, list) or not (1 <= len(opts_raw) <= 2):
            raise ContractError("INVALID_INPUT", f"Customer {cid} must have 1 or 2 options")

        seen_slots: set[str] = set()
        parsed_opts: list[Option] = []
        zero_cost_slots: list[str] = []

        for opt in opts_raw:
            if not isinstance(opt, dict) or set(opt.keys()) != {"slot", "cost"}:
                raise ContractError("INVALID_INPUT", f"Invalid option object on {cid}")
            slot = opt["slot"]
            cost = opt["cost"]
            if not isinstance(slot, str) or slot not in ALLOWED_SLOTS:
                raise ContractError("INVALID_INPUT", f"Invalid option slot on {cid}: {slot}")
            if slot in seen_slots:
                raise ContractError("INVALID_INPUT", f"Duplicate option slot on {cid}: {slot}")
            seen_slots.add(slot)
            if not _is_strict_int(cost) or not (0 <= cost <= 99):
                raise ContractError("INVALID_INPUT", f"Invalid option cost on {cid}: {cost}")
            if cost == 0:
                zero_cost_slots.append(slot)
            parsed_opts.append(Option(slot=slot, cost=cost))

        if preferred not in seen_slots:
            raise ContractError("INVALID_INPUT", f"Preferred slot {preferred} missing from options on {cid}")
        if zero_cost_slots != [preferred]:
            raise ContractError(
                "INVALID_INPUT",
                f"Preferred slot {preferred} must be the unique zero-cost option on {cid}",
            )

        # Canonical sort options by slot string ("09", "11")
        parsed_opts.sort(key=lambda o: o.slot)
        customers.append(
            Customer(
                id=cid,
                prior=prior,
                band=band,
                preferred=preferred,
                options=tuple(parsed_opts),
                category=cat,
            )
        )

    # Canonical sort rows by ASCII customer ID
    customers.sort(key=lambda c: c.id)

    # Verify known prior cohort exists in rows (A01: empty prior match is INVALID)
    matching = [c for c in customers if c.prior == audience.known]
    if not matching:
        raise ContractError("INVALID_INPUT", f"Known prior cohort {audience.known} matches zero rows")

    return Contract(
        v=1,
        revision=revision,
        audience=audience,
        k=k,
        rows=tuple(customers),
        future=future,
    )


def enumerate_worlds(contract: Contract) -> tuple[World, ...]:
    """A01: Enumerate possible callers matching contract.audience.known sorted by ASCII ID."""
    known = contract.audience.known
    worlds = [
        World(
            id=c.id,
            band=c.band,
            prior=c.prior,
            preferred=c.preferred,
            options=c.options,
            category=c.category,
        )
        for c in contract.rows
        if c.prior == known
    ]
    worlds.sort(key=lambda w: w.id)
    if not worlds:
        raise ContractError("INVALID_INPUT", f"Empty surviving cohort for prior {known}")
    return tuple(worlds)


def parse_intake(raw: str | bytes | dict[str, Any], *, contract: Contract, expected_ticket: str) -> Intake:
    """Validate private Intake against a prepared Contract and ticket reference."""
    if isinstance(raw, (str, bytes)):
        data = loads_canonical(raw, max_bytes=MAX_TOOL_REQUEST_BYTES)
    elif isinstance(raw, dict):
        data = loads_canonical(dumps_canonical(raw), max_bytes=MAX_TOOL_REQUEST_BYTES)
    else:
        raise ContractError("INVALID_INPUT", "Intake must be JSON bytes, str, or dict")

    if not isinstance(data, dict) or set(data.keys()) != {"v", "ticket", "revision", "actual", "technician"}:
        raise ContractError("INVALID_INPUT", "Invalid Intake keys")
    if not _is_strict_int(data["v"]) or data["v"] != 1:
        raise ContractError("INVALID_INPUT", "Invalid Intake version")
    ticket = data["ticket"]
    if not isinstance(ticket, str) or not HEX32_RE.fullmatch(ticket) or ticket != expected_ticket:
        raise ContractError("INVALID_INPUT", "Intake ticket reference mismatch")
    rev = data["revision"]
    if not _is_strict_int(rev) or rev != contract.revision:
        raise ContractError("STALE", "Intake revision does not match active contract revision")
    actual = data["actual"]
    surviving_ids = {w.id for w in enumerate_worlds(contract)}
    if not isinstance(actual, str) or actual not in surviving_ids:
        raise ContractError("INVALID_INPUT", f"Actual caller {actual} is not in surviving cohort")
    tech = data["technician"]
    if not isinstance(tech, str) or not LABEL_RE.fullmatch(tech):
        raise ContractError("INVALID_INPUT", "Invalid technician label")
    return Intake(v=1, ticket=ticket, revision=rev, actual=actual, technician=tech)


def parse_binding(raw: dict[str, Any]) -> Binding:
    if not isinstance(raw, dict) or set(raw.keys()) != {"ticket", "revision", "role", "audience", "principal"}:
        raise ContractError("INVALID_INPUT", "Invalid Binding keys")
    ticket = raw["ticket"]
    rev = raw["revision"]
    role = raw["role"]
    aud = raw["audience"]
    principal = raw["principal"]
    if not isinstance(ticket, str) or not HEX32_RE.fullmatch(ticket):
        raise ContractError("INVALID_INPUT", "Invalid binding ticket")
    if not _is_strict_int(rev) or not (1 <= rev <= MAX_REVISION):
        raise ContractError("INVALID_INPUT", "Invalid binding revision")
    if not isinstance(role, str) or role not in ALL_ROLES:
        raise ContractError("INVALID_INPUT", f"Invalid binding role: {role}")
    if not isinstance(aud, str) or not LABEL_RE.fullmatch(aud):
        raise ContractError("INVALID_INPUT", "Invalid binding audience")
    if not isinstance(principal, str) or not LABEL_RE.fullmatch(principal):
        raise ContractError("INVALID_INPUT", "Invalid binding principal")
    return Binding(ticket=ticket, revision=rev, role=role, audience=aud, principal=principal)
