"""Independent native application-specific optimizer control (W13, W21, §09 NATIVE arm).

Implements tariff-band decomposition for BAND mode, slot-total search for NONE
mode, and joint cell constraints for EITHER/BOTH modes without borrowing from
planner.py or checker.py.
"""
from __future__ import annotations

from itertools import product
from typing import Any

from toolshield.mosaic.contracts import (
    MAX_CANDIDATE_MAPPINGS,
    Contract,
    ContractError,
    World,
    enumerate_worlds,
    parse_contract,
)


def _branches(mode: str) -> list[str]:
    if mode == "BAND":
        return ["BAND"]
    if mode == "NONE":
        return ["NONE"]
    if mode == "EITHER":
        return ["BAND", "CATEGORY"]
    if mode == "BOTH":
        return ["BOTH"]
    raise ContractError("INVALID_INPUT", f"Unsupported mode: {mode}")


def _band_frontier(band_worlds: list[World], k: int) -> list[dict[str, str]]:
    """Enumerate assignments within a single tariff band where every used slot has >= k members."""
    if not band_worlds:
        return [{}]
    option_lists = [[opt.slot for opt in w.options] for w in band_worlds]
    valid: list[dict[str, str]] = []
    for combo in product(*option_lists):
        slot_counts: dict[str, int] = {}
        for s in combo:
            slot_counts[s] = slot_counts.get(s, 0) + 1
        if all(cnt >= k for cnt in slot_counts.values()):
            valid.append({w.id: s for w, s in zip(band_worlds, combo)})
    return valid


def select_native(
    raw_contract: Contract | dict[str, Any] | str | bytes,
    *,
    max_candidates: int = MAX_CANDIDATE_MAPPINGS,
) -> dict[str, Any]:
    """§09 NATIVE arm: Independent application-specific optimizer."""
    try:
        contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    except ContractError as exc:
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "INVALID",
            "reason": {"code": exc.code, "examined": 0},
        }

    worlds = enumerate_worlds(contract)
    k = contract.k
    mode = contract.future.mode
    branches = _branches(mode)

    if len(worlds) < k:
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "INFEASIBLE",
            "reason": {
                "code": "PRIOR",
                "examined": 0,
                "witness": {
                    "branch": branches[0],
                    "prefix": [contract.audience.known],
                    "members": [w.id for w in worlds],
                    "size": len(worlds),
                    "tried": [],
                },
            },
        }

    total_combinations = 1
    for w in worlds:
        total_combinations *= len(w.options)
    if total_combinations > max_candidates:
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "UNKNOWN",
            "reason": {"code": "LIMIT", "examined": 0},
        }

    world_by_id = {w.id: w for w in worlds}
    candidates_passing: list[tuple[tuple[int, int, tuple[str, ...]], dict[str, Any]]] = []

    if mode == "BAND":
        # Tariff-band decomposition: solve Red and Blue independently, then combine legal frontiers
        red_worlds = [w for w in worlds if w.band == "Red"]
        blue_worlds = [w for w in worlds if w.band == "Blue"]
        red_valid = _band_frontier(red_worlds, k)
        blue_valid = _band_frontier(blue_worlds, k)
        for r_map, b_map in product(red_valid, blue_valid):
            merged = {**r_map, **b_map}
            # Also verify slot totals at booking step >= k
            slot_totals: dict[str, int] = {}
            for s in merged.values():
                slot_totals[s] = slot_totals.get(s, 0) + 1
            if not all(cnt >= k for cnt in slot_totals.values()):
                continue
            total_cost = sum(world_by_id[wid].cost_for_slot(s) for wid, s in merged.items())
            worst_cost = max(world_by_id[wid].cost_for_slot(s) for wid, s in merged.items())
            slot_vec = tuple(merged[w.id] for w in worlds)
            plan = {
                "v": 1,
                "revision": contract.revision,
                "assignments": [{"id": w.id, "slot": merged[w.id]} for w in worlds],
                "total": total_cost,
                "worst": worst_cost,
                "branches": list(branches),
            }
            candidates_passing.append(((total_cost, worst_cost, slot_vec), plan))
    else:
        # Full cell constraint search for NONE, EITHER, BOTH
        option_lists = [[opt.slot for opt in w.options] for w in worlds]
        for combo in product(*option_lists):
            amap = {w.id: s for w, s in zip(worlds, combo)}
            slot_counts: dict[str, int] = {}
            for s in combo:
                slot_counts[s] = slot_counts.get(s, 0) + 1
            if not all(cnt >= k for cnt in slot_counts.values()):
                continue

            if mode == "EITHER":
                band_cells: dict[tuple[str, str], int] = {}
                cat_cells: dict[tuple[str, str], int] = {}
                for w in worlds:
                    s = amap[w.id]
                    band_cells[(s, w.band)] = band_cells.get((s, w.band), 0) + 1
                    cat_cells[(s, str(w.category))] = cat_cells.get((s, str(w.category)), 0) + 1
                if not all(c >= k for c in band_cells.values()) or not all(
                    c >= k for c in cat_cells.values()
                ):
                    continue
            elif mode == "BOTH":
                both_cells: dict[tuple[str, str, str], int] = {}
                for w in worlds:
                    s = amap[w.id]
                    key = (s, w.band, str(w.category))
                    both_cells[key] = both_cells.get(key, 0) + 1
                if not all(c >= k for c in both_cells.values()):
                    continue

            total_cost = sum(w.cost_for_slot(amap[w.id]) for w in worlds)
            worst_cost = max(w.cost_for_slot(amap[w.id]) for w in worlds)
            slot_vec = tuple(amap[w.id] for w in worlds)
            plan = {
                "v": 1,
                "revision": contract.revision,
                "assignments": [{"id": w.id, "slot": amap[w.id]} for w in worlds],
                "total": total_cost,
                "worst": worst_cost,
                "branches": list(branches),
            }
            candidates_passing.append(((total_cost, worst_cost, slot_vec), plan))

    candidates_passing.sort(key=lambda item: item[0])
    if candidates_passing:
        return {
            "v": 1,
            "examined": total_combinations,
            "feasible": len(candidates_passing),
            "outcome": "READY",
            "plan": candidates_passing[0][1],
        }
    return {
        "v": 1,
        "examined": total_combinations,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": {"code": "NO_POLICY", "examined": total_combinations},
    }
