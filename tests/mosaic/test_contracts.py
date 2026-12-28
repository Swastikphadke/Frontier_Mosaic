"""Verification tests T09-T12 for public Contract parsing and world enumeration (W04)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import pytest

from toolshield.mosaic.contracts import ContractError, enumerate_worlds, parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _load_cases() -> dict:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_t09_parse_s0_s7_s8():
    """T09 (C): Parse S0, S7, S8 -> Eight, four and one world. Prior bound on last."""
    cases = _load_cases()

    c_s0 = parse_contract(cases["S0"])
    w_s0 = enumerate_worlds(c_s0)
    assert [w.id for w in w_s0] == ["A", "B", "C", "D", "E", "F", "G", "H"]
    assert len(w_s0) == 8

    c_s7 = parse_contract(cases["S7"])
    w_s7 = enumerate_worlds(c_s7)
    assert [w.id for w in w_s7] == ["A", "B", "C", "D"]
    assert len(w_s7) == 4

    c_s8 = parse_contract(cases["S8"])
    w_s8 = enumerate_worlds(c_s8)
    assert [w.id for w in w_s8] == ["A"]
    assert len(w_s8) == 1
    assert len(w_s8) < c_s8.k  # Prior deficit bound (1 < 2)


def test_t10_reject_structural_contract_violations():
    """T10 (C): S0 repeated A, zero choices A, zero cost alternate, k=true, k=9, v=2, extra key separately -> INVALID each."""
    s0 = _load_cases()["S0"]

    # 1. Repeated A
    c1 = copy.deepcopy(s0)
    c1["rows"][1]["id"] = "A"
    with pytest.raises(ContractError):
        parse_contract(c1)

    # 2. Zero choices A
    c2 = copy.deepcopy(s0)
    c2["rows"][0]["options"] = []
    with pytest.raises(ContractError):
        parse_contract(c2)

    # 3. Zero cost alternate
    c3 = copy.deepcopy(s0)
    c3["rows"][0]["options"][1]["cost"] = 0
    with pytest.raises(ContractError):
        parse_contract(c3)

    # 4. k=True (boolean instead of integer)
    c4 = copy.deepcopy(s0)
    c4["k"] = True
    with pytest.raises(ContractError):
        parse_contract(c4)

    # 5. k=9 (exceeds 8 rows)
    c5 = copy.deepcopy(s0)
    c5["k"] = 9
    with pytest.raises(ContractError):
        parse_contract(c5)

    # 6. v=2 (unsupported version)
    c6 = copy.deepcopy(s0)
    c6["v"] = 2
    with pytest.raises(ContractError):
        parse_contract(c6)

    # 7. Extra key
    c7 = copy.deepcopy(s0)
    c7["extra_field"] = "forbidden"
    with pytest.raises(ContractError):
        parse_contract(c7)


def test_t11_reject_prior_missing_category_in_band_and_mode_any():
    """T11 (C): S0 prior known MISSING, category in BAND, mode ANY separately -> INVALID each."""
    s0 = _load_cases()["S0"]

    # 1. Prior known MISSING
    c1 = copy.deepcopy(s0)
    c1["audience"]["known"] = "MISSING"
    with pytest.raises(ContractError):
        parse_contract(c1)

    # 2. Category present when mode is BAND
    c2 = copy.deepcopy(s0)
    c2["rows"][0]["category"] = "X"
    with pytest.raises(ContractError):
        parse_contract(c2)

    # 3. Mode ANY
    c3 = copy.deepcopy(s0)
    c3["future"]["mode"] = "ANY"
    with pytest.raises(ContractError):
        parse_contract(c3)


def test_t12_reject_duplicate_json_key_oversize_13_rows_and_bad_utf8():
    """T12 (C): Duplicate JSON key, 65537 bytes, 13 unique rows, malformed UTF-8 separately -> Reject before binding."""
    s0 = _load_cases()["S0"]

    # 1. Duplicate JSON key
    raw_dup = '{"v":1,"v":1,"revision":1,"audience":{"id":"PUBLIC","roles":["BOOKER","BILLER","READER"],"known":"ALL"},"k":2,"rows":[],"future":{"mode":"BAND","due":1}}'
    with pytest.raises(ContractError):
        parse_contract(raw_dup)

    # 2. 65537 bytes
    raw_oversize = b"{" + b" " * 65536 + b"}"
    assert len(raw_oversize) == 65538
    with pytest.raises(ContractError):
        parse_contract(raw_oversize[:65537])

    # 3. 13 unique rows (A through M)
    c13 = copy.deepcopy(s0)
    c13["rows"] = [
        {
            "id": chr(ord("A") + i),
            "prior": "ALL",
            "band": "Red" if i < 6 else "Blue",
            "preferred": "09",
            "options": [{"slot": "09", "cost": 0}],
        }
        for i in range(13)
    ]
    with pytest.raises(ContractError):
        parse_contract(c13)

    # 4. Malformed UTF-8 bytes
    with pytest.raises(ContractError):
        parse_contract(b'{"v":1,"bad":"\xff\xfe"}')
