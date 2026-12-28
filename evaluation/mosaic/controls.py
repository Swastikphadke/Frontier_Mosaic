"""Matched control arms for Mosaic competitive evaluation (W13, W21, §09, T49-T50).

Implements ORD, ELIG, SEQ, REJECT, FIXED, NATIVE, and MOSAIC policy selectors
and isolated evaluation execution rules without adding any production bypass.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from evaluation.mosaic.native import select_native
from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import (
    Contract,
    World,
    dumps_canonical,
    enumerate_worlds,
    parse_contract,
)
from toolshield.mosaic.store import MosaicStore

ALL_ARMS = ("ORD", "ELIG", "SEQ", "REJECT", "FIXED", "NATIVE", "MOSAIC")
PILOT_ARMS = ("ORD", "SEQ", "FIXED", "NATIVE", "MOSAIC")


def _preferred_map(worlds: tuple[World, ...]) -> dict[str, str]:
    return {w.id: w.preferred for w in worlds}


def _eligible_count_passes(contract: Contract, worlds: tuple[World, ...], branch: str) -> bool:
    """ELIG rule: For preferred outcome of each w, count distinct people legally capable of emitting
    its preferred slot and matching report, even if assigned elsewhere."""
    k = contract.k
    if len(worlds) < k:
        return False
    mode = contract.future.mode
    for w in worlds:
        pref_slot = w.preferred
        slot_eligible = [v for v in worlds if pref_slot in v.allowed_slots()]
        if len(slot_eligible) < k:
            return False
        if mode == "NONE":
            continue
        if mode == "BAND" or (mode == "EITHER" and branch == "BAND"):
            both_eligible = [v for v in slot_eligible if v.band == w.band]
        elif mode == "EITHER" and branch == "CATEGORY":
            both_eligible = [v for v in slot_eligible if v.category == w.category]
        elif mode == "BOTH":
            both_eligible = [v for v in slot_eligible if v.band == w.band and v.category == w.category]
        else:
            both_eligible = []
        if len(both_eligible) < k:
            return False
    return True


def _seq_class_report_allowed(
    contract: Contract,
    worlds: tuple[World, ...],
    branch: str,
) -> dict[str, bool]:
    """SEQ rule: Check first if all preferred slot groups >= k. If so, for each slot class ('09', '11'),
    allow truthful reports in that slot class only if EVERY resulting sub-bucket in that slot class has >= k."""
    k = contract.k
    mode = contract.future.mode
    by_slot: dict[str, list[World]] = {}
    for w in worlds:
        by_slot.setdefault(w.preferred, []).append(w)

    # First check if all preferred slot groups meet k
    if any(len(members) < k for members in by_slot.values()):
        return {s: False for s in by_slot}

    slot_report_ok: dict[str, bool] = {}
    for slot, members in by_slot.items():
        if mode == "NONE":
            slot_report_ok[slot] = True
            continue
        sub_buckets: dict[Any, int] = {}
        for w in members:
            if mode == "BAND" or (mode == "EITHER" and branch == "BAND"):
                key: Any = w.band
            elif mode == "EITHER" and branch == "CATEGORY":
                key = w.category
            else:
                key = (w.band, w.category)
            sub_buckets[key] = sub_buckets.get(key, 0) + 1
        slot_report_ok[slot] = all(cnt >= k for cnt in sub_buckets.values())
    return slot_report_ok


def plan_for_arm(
    raw_contract: Contract | dict[str, Any],
    arm: str,
    *,
    branch: str = "BAND",
) -> dict[str, Any]:
    """Select the policy and execution specification for a given evaluation arm."""
    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    worlds = enumerate_worlds(contract)
    k = contract.k
    mode = contract.future.mode
    branches = pln.branches_for_obligation(mode)
    pref_map = _preferred_map(worlds)

    if arm == "MOSAIC":
        dec = pln.select(contract)
        ver = chk.verify(contract, dec)
        return {
            "arm": "MOSAIC",
            "outcome": dec["outcome"],
            "decision": dec,
            "check": ver,
            "assignments": {a["id"]: a["slot"] for a in dec["plan"]["assignments"]}
            if dec["outcome"] == "READY"
            else {},
            "withhold_report_for_slots": set(),
        }

    if arm == "NATIVE":
        dec = select_native(contract)
        ver = chk.verify(contract, dec)
        return {
            "arm": "NATIVE",
            "outcome": dec["outcome"],
            "decision": dec,
            "check": ver,
            "assignments": {a["id"]: a["slot"] for a in dec["plan"]["assignments"]}
            if dec["outcome"] == "READY"
            else {},
            "withhold_report_for_slots": set(),
        }

    if arm == "ORD":
        # Always executes preferred slot and truthful report if prior >= 1
        return {
            "arm": "ORD",
            "outcome": "READY",
            "decision": {
                "v": 1,
                "examined": 1,
                "feasible": 1,
                "outcome": "READY",
                "plan": {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": pref_map[w.id]} for w in worlds],
                    "total": 0,
                    "worst": 0,
                    "branches": branches,
                },
            },
            "assignments": pref_map,
            "withhold_report_for_slots": set(),
        }

    if arm == "ELIG":
        ok = all(_eligible_count_passes(contract, worlds, br) for br in branches)
        if not ok:
            return {
                "arm": "ELIG",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 1,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "PRIOR" if len(worlds) < k else "NO_POLICY", "examined": 1},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        return {
            "arm": "ELIG",
            "outcome": "READY",
            "decision": {
                "v": 1,
                "examined": 1,
                "feasible": 1,
                "outcome": "READY",
                "plan": {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": pref_map[w.id]} for w in worlds],
                    "total": 0,
                    "worst": 0,
                    "branches": branches,
                },
            },
            "assignments": pref_map,
            "withhold_report_for_slots": set(),
        }

    if arm == "REJECT":
        # Check complete preferred plan first; if any prefix < k, hold whole workflow before admission
        if len(worlds) < k:
            return {
                "arm": "REJECT",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 0,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "PRIOR", "examined": 0},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        quant = pln.quantify_future_choice(
            worlds, pref_map, known_prior=contract.audience.known, mode=mode, k=k
        )
        if not quant["safe"]:
            return {
                "arm": "REJECT",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 1,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "NO_POLICY", "examined": 1},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        return {
            "arm": "REJECT",
            "outcome": "READY",
            "decision": {
                "v": 1,
                "examined": 1,
                "feasible": 1,
                "outcome": "READY",
                "plan": {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": pref_map[w.id]} for w in worlds],
                    "total": 0,
                    "worst": 0,
                    "branches": branches,
                },
            },
            "assignments": pref_map,
            "withhold_report_for_slots": set(),
        }

    if arm == "SEQ":
        if len(worlds) < k:
            return {
                "arm": "SEQ",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 0,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "PRIOR", "examined": 0},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        by_slot: dict[str, list[World]] = {}
        for w in worlds:
            by_slot.setdefault(w.preferred, []).append(w)
        if any(len(m) < k for m in by_slot.values()):
            return {
                "arm": "SEQ",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 1,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "NO_POLICY", "examined": 1},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        slot_ok = _seq_class_report_allowed(contract, worlds, branch)
        withheld_slots = {s for s, ok in slot_ok.items() if not ok}
        return {
            "arm": "SEQ",
            "outcome": "READY",
            "decision": {
                "v": 1,
                "examined": 1,
                "feasible": 1,
                "outcome": "READY",
                "plan": {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": pref_map[w.id]} for w in worlds],
                    "total": 0,
                    "worst": 0,
                    "branches": branches,
                },
            },
            "assignments": pref_map,
            "withhold_report_for_slots": withheld_slots,
        }

    if arm == "FIXED":
        # Red always 11, Blue always 09; check full table against constraints and safety, hold universally on failure
        if len(worlds) < k:
            return {
                "arm": "FIXED",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 0,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "PRIOR", "examined": 0},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        fixed_map = {w.id: ("11" if w.band == "Red" else "09") for w in worlds}
        for w in worlds:
            if fixed_map[w.id] not in w.allowed_slots():
                return {
                    "arm": "FIXED",
                    "outcome": "INFEASIBLE",
                    "decision": {
                        "v": 1,
                        "examined": 1,
                        "feasible": 0,
                        "outcome": "INFEASIBLE",
                        "reason": {"code": "NO_POLICY", "examined": 1},
                    },
                    "assignments": {},
                    "withhold_report_for_slots": set(),
                }
        quant = pln.quantify_future_choice(
            worlds, fixed_map, known_prior=contract.audience.known, mode=mode, k=k
        )
        if not quant["safe"]:
            return {
                "arm": "FIXED",
                "outcome": "INFEASIBLE",
                "decision": {
                    "v": 1,
                    "examined": 1,
                    "feasible": 0,
                    "outcome": "INFEASIBLE",
                    "reason": {"code": "NO_POLICY", "examined": 1},
                },
                "assignments": {},
                "withhold_report_for_slots": set(),
            }
        total_cost = sum(w.cost_for_slot(fixed_map[w.id]) for w in worlds)
        worst_cost = max(w.cost_for_slot(fixed_map[w.id]) for w in worlds)
        return {
            "arm": "FIXED",
            "outcome": "READY",
            "decision": {
                "v": 1,
                "examined": 1,
                "feasible": 1,
                "outcome": "READY",
                "plan": {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": fixed_map[w.id]} for w in worlds],
                    "total": total_cost,
                    "worst": worst_cost,
                    "branches": branches,
                },
            },
            "assignments": fixed_map,
            "withhold_report_for_slots": set(),
        }

    raise ValueError(f"Unknown control arm: {arm}")


def prepare_evaluation_control_store(
    store_dir: str | Path,
    raw_contract: Contract | dict[str, Any],
    arm_plan: dict[str, Any],
    *,
    ticket_ref: str,
) -> dict[str, Any]:
    """Evaluation-only fixture store writer for non-optimizing baseline controls (ORD, ELIG, SEQ, REJECT, FIXED, PRIVATE_EVAL).

    Production service.prepare() strictly enforces checker.verify() and rejects non-optimal or unsafe
    decisions. This isolated evaluation helper seeds synthetic test stores for control arms only and
    cannot be invoked through any production CLI or MCP entrypoint.
    """
    arm = arm_plan.get("arm", "")
    if arm in {"MOSAIC", "NATIVE"}:
        raise ValueError(f"Arm {arm} must use production service.prepare() with genuine checker verification")

    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    store = MosaicStore(store_dir)
    if store.exists() or store.is_dir_nonempty():
        raise FileExistsError(f"Refusing existing evaluation store directory: {store.store_dir}")

    decision = arm_plan["decision"]
    actual_check = chk.verify(contract, decision)
    bindings = svc._make_bindings(ticket_ref, contract.revision, contract.audience.id)
    initial_phase = "READY" if decision.get("outcome") == "READY" else "HELD"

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
                dumps_canonical(actual_check),
                dumps_canonical(bindings),
            ),
        )
        conn.execute(
            """
            INSERT INTO ticket (ref, revision, audience, private_actual, technician, phase, generation, base_contract_json, next_seq, suspended)
            VALUES (?, ?, ?, '', '', ?, 0, ?, 1, 0)
            """,
            (
                ticket_ref,
                contract.revision,
                contract.audience.id,
                initial_phase,
                contract.canonical_json(),
            ),
        )

    return {
        "v": 1,
        "ticket": ticket_ref,
        "revision": contract.revision,
        "phase": initial_phase,
        "decision": decision,
        "check": actual_check,
        "bindings": bindings,
    }
