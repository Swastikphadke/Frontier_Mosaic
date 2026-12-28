"""Verification tests T01-T06 for the standalone raw prefix observer (W01-W02)."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs

EXPECTED_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "expected.json"


def _load_s0_contract() -> tuple[dict, dict]:
    expected = mf.loads_strict(EXPECTED_PATH.read_bytes())
    rows = []
    for r in expected["roster"]:
        row = {k: v for k, v in r.items() if k != "category"}
        rows.append(row)
    contract = {
        "v": 1,
        "revision": 1,
        "audience": {"id": "PUBLIC", "roles": ["BOOKER", "BILLER", "READER"], "known": "ALL"},
        "k": 2,
        "rows": rows,
        "future": {"mode": "BAND", "due": 1},
    }
    return contract, expected


def _build_runs(contract: dict, assignments: dict[str, str]) -> list[dict]:
    runs = []
    for row in contract["rows"]:
        wid = row["id"]
        slot = assignments[wid]
        band = row["band"]
        records = mf.synthesize_world_trace(world_id=wid, slot=slot, band=band, mode="BAND")
        runs.append({"world": wid, "records": records})
    return runs


def test_observer_never_imports_toolshield():
    """Observer and manifest must not import toolshield runtime modules (§03, §07)."""
    source_obs = Path(obs.__file__).read_text(encoding="utf-8")
    source_mf = Path(mf.__file__).read_text(encoding="utf-8")
    assert "toolshield" not in source_obs
    assert "toolshield" not in source_mf


def test_t01_preferred_s0_flags_two_singletons():
    """T01 (O): Read preferred S0 labelled captures -> AEFG/BCDH then A,EFG,BCD,H. Flag two singletons."""
    contract, expected = _load_s0_contract()
    ord_labels = expected["hand_labels"]["S0_ORD"]
    manifest = mf.build_manifest(campaign="w01", scenario="S0", arm="ORD", contract=contract)
    runs = _build_runs(contract, ord_labels["assignments"])

    check = obs.audit(manifest, runs)
    assert check["verdict"] == "FAIL"
    assert check["expected"] == 8
    assert check["observed"] == 8
    assert check["complete"] == 8
    assert check["minimum"] == 1
    assert "SINGLETON_LEAK_A" in check["failures"]
    assert "SINGLETON_LEAK_H" in check["failures"]

    # Check depth-1 booking groups (AEFG and BCDH) right after book_service response
    book_groups = [
        g["members"]
        for g in check["groups"]
        if g["prefix"][-1].startswith("book_service:OK")
    ]
    assert sorted(book_groups) == [["A", "E", "F", "G"], ["B", "C", "D", "H"]]

    # Check final groups (A, EFG, BCD, H)
    end_groups = [g["members"] for g in check["groups"] if g["prefix"][-1] == "END"]
    assert sorted(end_groups) == [["A"], ["B", "C", "D"], ["E", "F", "G"], ["H"]]


def test_t02_af_s0_complete_captures_pass():
    """T02 (O): Read AF S0 complete captures -> PASS with EG,ABCD,FH and exact prior."""
    contract, expected = _load_s0_contract()
    af_labels = expected["hand_labels"]["S0_AF"]
    manifest = mf.build_manifest(campaign="w01", scenario="S0", arm="MOSAIC", contract=contract)
    runs = _build_runs(contract, af_labels["assignments"])

    check = obs.audit(manifest, runs)
    assert check["verdict"] == "PASS"
    assert check["expected"] == 8
    assert check["observed"] == 8
    assert check["complete"] == 8
    assert check["minimum"] == 2
    assert check["failures"] == []

    # Exact prior group at root
    prior_groups = [g for g in check["groups"] if g["prefix"] == ["PRIOR(ALL)"]]
    assert len(prior_groups) == 1
    assert prior_groups[0]["members"] == ["A", "B", "C", "D", "E", "F", "G", "H"]
    assert prior_groups[0]["size"] == 8

    # Final groups EG, ABCD, FH
    end_groups = [g["members"] for g in check["groups"] if g["prefix"][-1] == "END"]
    assert sorted(end_groups) == [["A", "B", "C", "D"], ["E", "G"], ["F", "H"]]


def test_t03_drop_h_and_duplicate_a_separately():
    """T03 (O): Drop H then separately duplicate A in AF -> INCOMPLETE or FAIL, never pass coverage."""
    contract, expected = _load_s0_contract()
    af_labels = expected["hand_labels"]["S0_AF"]
    manifest = mf.build_manifest(campaign="w02", scenario="S0", arm="MOSAIC", contract=contract)
    base_runs = _build_runs(contract, af_labels["assignments"])

    # 1. Drop H
    dropped_h = [r for r in copy.deepcopy(base_runs) if r["world"] != "H"]
    check_drop = obs.audit(manifest, dropped_h)
    assert check_drop["verdict"] in {"INCOMPLETE", "FAIL"}
    assert check_drop["verdict"] != "PASS"
    assert "MISSING_WORLD" in check_drop["failures"]
    # Dropping H also leaves F alone in 11/Blue!
    assert "SINGLETON_LEAK_F" in check_drop["failures"]

    # 2. Separately duplicate A
    dup_a = copy.deepcopy(base_runs) + [copy.deepcopy(base_runs[0])]
    check_dup = obs.audit(manifest, dup_a)
    assert check_dup["verdict"] == "INCOMPLETE"
    assert "DUPLICATE_WORLD" in check_dup["failures"]


def test_t04_extra_switched_field_on_a_booking_reply():
    """T04 (O): Add field switched=true to A booking reply only -> Schema failure and A split visible."""
    contract, expected = _load_s0_contract()
    af_labels = expected["hand_labels"]["S0_AF"]
    manifest = mf.build_manifest(campaign="w02", scenario="S0", arm="MOSAIC", contract=contract)
    runs = _build_runs(contract, af_labels["assignments"])

    # Corrupt A's book_service response (ordinal 4, index 3) by adding switched=True
    a_run = next(r for r in runs if r["world"] == "A")
    book_resp_rec = a_run["records"][3]
    payload = mf.loads_strict(mf.decode_b64(book_resp_rec["bytes_b64"]))
    payload["switched"] = True
    book_resp_rec["bytes_b64"] = mf.encode_b64(mf.dumps_canonical(payload))

    check = obs.audit(manifest, runs)
    assert check["verdict"] == "FAIL"
    assert "SCHEMA_VIOLATION" in check["failures"]
    assert "SINGLETON_LEAK_A" in check["failures"]
    assert check["minimum"] == 1


def test_t05_delete_final_bill_and_truncate_a():
    """T05 (O): Delete final bill from A and truncate last snapshot -> Missing step, no pass by shorter prefix."""
    contract, expected = _load_s0_contract()
    af_labels = expected["hand_labels"]["S0_AF"]
    manifest = mf.build_manifest(campaign="w02", scenario="S0", arm="MOSAIC", contract=contract)
    runs = _build_runs(contract, af_labels["assignments"])

    # Truncate A after after_book_read (keep only first 6 records: initial_read, book, after_book_read)
    a_run = next(r for r in runs if r["world"] == "A")
    a_run["records"] = a_run["records"][:6]

    check = obs.audit(manifest, runs)
    assert check["verdict"] == "FAIL"
    assert "TRUNCATED_TRACE" in check["failures"]
    assert "MISSING_TERMINATION_MARKER" in check["failures"]
    # Shorter execution cannot match longer prefix, so A splits into a singleton!
    assert "SINGLETON_LEAK_A" in check["failures"]
    assert check["complete"] == 7


def test_t06_replace_a_reply_with_unavailable_and_error_text():
    """T06 (O): Replace only A reply with UNAVAILABLE, then try error text naming A -> Status split, extra text fails."""
    contract, expected = _load_s0_contract()
    af_labels = expected["hand_labels"]["S0_AF"]
    manifest = mf.build_manifest(campaign="w02", scenario="S0", arm="MOSAIC", contract=contract)

    # Part 1: Replace A's post_required_band reply (ordinal 8, index 7) with UNAVAILABLE
    runs_unavail = _build_runs(contract, af_labels["assignments"])
    a_run = next(r for r in runs_unavail if r["world"] == "A")
    a_run["records"][7]["bytes_b64"] = mf.encode_b64(
        mf.dumps_canonical({"v": 1, "status": "UNAVAILABLE", "events": []})
    )
    check_unavail = obs.audit(manifest, runs_unavail)
    assert check_unavail["verdict"] == "FAIL"
    assert "UNAVAILABLE_STATUS_OBSERVED" in check_unavail["failures"]
    assert "SINGLETON_LEAK_A" in check_unavail["failures"]

    # Part 2: Error text naming A even with unchanged board
    runs_err = _build_runs(contract, af_labels["assignments"])
    a_run2 = next(r for r in runs_err if r["world"] == "A")
    a_run2["records"][7]["bytes_b64"] = mf.encode_b64(b"RuntimeError: failed settling customer A")
    check_err = obs.audit(manifest, runs_err)
    assert check_err["verdict"] == "FAIL"
    assert "UNPARSEABLE_RESPONSE" in check_err["failures"]
    assert "LEAKED_ERROR_TEXT" in check_err["failures"]
    assert "SINGLETON_LEAK_A" in check_err["failures"]
