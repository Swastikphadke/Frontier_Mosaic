"""Public counterfactual planner, prefix trie evaluator, and witness generator (W06-W07, A01-A09, A13)."""
from __future__ import annotations

from typing import Any

from toolshield.mosaic.contracts import (
    MAX_CANDIDATE_MAPPINGS,
    Contract,
    ContractError,
    World,
    enumerate_worlds,
    parse_contract,
)


def branches_for_obligation(mode: str) -> list[str]:
    if mode == "BAND":
        return ["BAND"]
    if mode == "NONE":
        return ["NONE"]
    if mode == "EITHER":
        return ["BAND", "CATEGORY"]
    if mode == "BOTH":
        return ["BOTH"]
    raise ContractError("INVALID_INPUT", f"Unsupported obligation mode: {mode}")


def construct_observable_outcomes(
    world: World,
    assigned_slot: str,
    *,
    known_prior: str,
    mode: str,
    branch: str,
) -> list[str]:
    """A02: Construct logical observable outcome sequence for world under assigned_slot and branch."""
    if assigned_slot not in world.allowed_slots():
        raise ContractError("INVALID_INPUT", f"Slot {assigned_slot} not authorized for {world.id}")
    tokens = [known_prior, f"BOOKED:{assigned_slot}"]
    if mode == "NONE":
        return tokens
    if mode == "BAND":
        tokens.append(f"BAND:{world.band}")
        return tokens
    if mode == "EITHER":
        tokens.append(f"CHOSEN:{branch}")
        if branch == "BAND":
            tokens.append(f"BAND:{world.band}")
        elif branch == "CATEGORY":
            if world.category is None:
                raise ContractError("INVALID_INPUT", f"Missing category on {world.id}")
            tokens.append(f"CATEGORY:{world.category}")
        else:
            raise ContractError("INVALID_INPUT", f"Unknown branch: {branch}")
        return tokens
    if mode == "BOTH":
        if world.category is None:
            raise ContractError("INVALID_INPUT", f"Missing category on {world.id}")
        tokens.append(f"BOTH:{world.band}:{world.category}")
        return tokens
    raise ContractError("INVALID_INPUT", f"Unsupported mode: {mode}")


def partition_by_visible_prefix(
    worlds: tuple[World, ...],
    assignment_map: dict[str, str],
    *,
    known_prior: str,
    mode: str,
    branch: str,
) -> list[dict[str, Any]]:
    """A03: Walk a prefix trie over all surviving worlds for one branch and return reachable prefix groups."""
    trie: dict[tuple[str, ...], set[str]] = {}
    for w in worlds:
        slot = assignment_map[w.id]
        tokens = construct_observable_outcomes(
            w, slot, known_prior=known_prior, mode=mode, branch=branch
        )
        for depth in range(1, len(tokens) + 1):
            prefix = tuple(tokens[:depth])
            trie.setdefault(prefix, set()).add(w.id)

    # Order groups by canonical (depth, prefix bytes)
    ordered_prefixes = sorted(trie.keys(), key=lambda p: (len(p), p))
    groups: list[dict[str, Any]] = []
    for px in ordered_prefixes:
        members = sorted(trie[px])
        groups.append(
            {
                "branch": branch,
                "prefix": list(px),
                "members": members,
                "size": len(members),
            }
        )
    return groups


def decide_floor(
    groups: list[dict[str, Any]],
    k: int,
) -> tuple[bool, int, dict[str, Any] | None]:
    """A04: Check whether every reachable prefix group has size >= k."""
    if not groups:
        raise ContractError("INVALID_INPUT", "Empty prefix partition")
    min_size = min(g["size"] for g in groups)
    first_deficient: dict[str, Any] | None = None
    for g in groups:
        if g["size"] < k:
            first_deficient = g
            break
    return first_deficient is None, min_size, first_deficient


def evaluate_required_work(
    worlds: tuple[World, ...],
    assignment_map: dict[str, str],
    *,
    known_prior: str,
    mode: str,
    branch: str,
    k: int,
) -> dict[str, Any]:
    """A06: Evaluate legality, required completion, and prefix floor for one branch."""
    if set(assignment_map.keys()) != {w.id for w in worlds}:
        raise ContractError("INVALID_INPUT", "Incomplete assignment map")
    for w in worlds:
        slot = assignment_map[w.id]
        if slot not in w.allowed_slots():
            return {
                "legal": False,
                "safe": False,
                "minimum": 0,
                "groups": [],
                "deficient": None,
            }
    groups = partition_by_visible_prefix(
        worlds, assignment_map, known_prior=known_prior, mode=mode, branch=branch
    )
    safe, min_size, deficient = decide_floor(groups, k)
    return {
        "legal": True,
        "safe": safe,
        "minimum": min_size,
        "groups": groups,
        "deficient": deficient,
    }


def quantify_future_choice(
    worlds: tuple[World, ...],
    assignment_map: dict[str, str],
    *,
    known_prior: str,
    mode: str,
    k: int,
) -> dict[str, Any]:
    """A07: Evaluate all required branches under one fixed booking vector."""
    branches = branches_for_obligation(mode)
    branch_results: dict[str, dict[str, Any]] = {}
    overall_safe = True
    overall_min: int | None = None
    first_witness: dict[str, Any] | None = None
    tried = [{"id": w.id, "slot": assignment_map[w.id]} for w in worlds]

    for br in branches:
        res = evaluate_required_work(
            worlds, assignment_map, known_prior=known_prior, mode=mode, branch=br, k=k
        )
        branch_results[br] = res
        if not res["legal"] or not res["safe"]:
            overall_safe = False
            if first_witness is None and res["deficient"] is not None:
                def_grp = res["deficient"]
                first_witness = {
                    "branch": br,
                    "prefix": def_grp["prefix"],
                    "members": def_grp["members"],
                    "size": def_grp["size"],
                    "tried": tried,
                }
        if overall_min is None or res["minimum"] < overall_min:
            overall_min = res["minimum"]

    return {
        "safe": overall_safe,
        "minimum": overall_min or 0,
        "branches": branch_results,
        "witness": first_witness,
    }


def generate_legal_policies(worlds: tuple[World, ...]) -> list[dict[str, str]]:
    """A05: Traverse surviving worlds in ASCII order and yield all complete legal assignment maps."""
    results: list[dict[str, str]] = []

    def _walk(idx: int, current: dict[str, str]) -> None:
        if idx == len(worlds):
            results.append(dict(current))
            return
        w = worlds[idx]
        for opt in w.options:  # already sorted by slot string ("09", "11")
            current[w.id] = opt.slot
            _walk(idx + 1, current)
        current.pop(w.id, None)

    _walk(0, {})
    return results


def explain_witness(
    raw_contract: Contract | dict[str, Any],
    candidate_assignments: dict[str, str] | list[dict[str, str]],
) -> dict[str, Any] | None:
    """A13: Derive an operator-only reproducible witness explaining why a candidate policy fails."""
    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    worlds = enumerate_worlds(contract)
    known = contract.audience.known
    mode = contract.future.mode
    branches = branches_for_obligation(mode)

    if len(worlds) < contract.k:
        return {
            "branch": branches[0],
            "prefix": [known],
            "members": [w.id for w in worlds],
            "size": len(worlds),
            "tried": [],
        }

    if isinstance(candidate_assignments, list):
        amap = {item["id"]: item["slot"] for item in candidate_assignments}
    else:
        amap = dict(candidate_assignments)

    quant = quantify_future_choice(
        worlds, amap, known_prior=known, mode=mode, k=contract.k
    )
    return quant["witness"]


def count_peers_for_outcome(
    raw_contract: Contract | dict[str, Any],
    *,
    policy_assignments: dict[str, str],
    slot: str,
    band: str,
) -> dict[str, list[str]]:
    """T20 helper: Compare actual peers under policy_assignments vs mere legal eligibility."""
    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    worlds = enumerate_worlds(contract)
    actual_peers = sorted(
        w.id for w in worlds if policy_assignments.get(w.id) == slot and w.band == band
    )
    eligible_peers = sorted(
        w.id for w in worlds if slot in w.allowed_slots() and w.band == band
    )
    return {
        "actual_peers": actual_peers,
        "eligible_peers": eligible_peers,
    }


def select(
    raw_contract: Contract | dict[str, Any] | str | bytes,
    *,
    max_candidates: int = MAX_CANDIDATE_MAPPINGS,
    stop_after_leaves: int | None = None,
    allow_tier_b: bool = True,
) -> dict[str, Any]:
    """A08 & A09: Enumerate legal mappings, select the lexicographic optimum, or certify a negative."""
    try:
        contract = (
            raw_contract
            if isinstance(raw_contract, Contract)
            else parse_contract(raw_contract, allow_tier_b=allow_tier_b)
        )
    except ContractError as exc:
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "INVALID",
            "reason": {"code": exc.code, "examined": 0},
        }

    worlds = enumerate_worlds(contract)
    known = contract.audience.known
    mode = contract.future.mode
    k = contract.k
    branches = branches_for_obligation(mode)

    # A09: Check prior deficit before search
    if len(worlds) < k:
        witness = {
            "branch": branches[0],
            "prefix": [known],
            "members": [w.id for w in worlds],
            "size": len(worlds),
            "tried": [],
        }
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "INFEASIBLE",
            "reason": {"code": "PRIOR", "examined": 0, "witness": witness},
        }

    # Compute total domain product m (A05)
    m_product = 1
    for w in worlds:
        m_product *= len(w.options)

    if m_product > max_candidates:
        return {
            "v": 1,
            "examined": 0,
            "feasible": 0,
            "outcome": "UNKNOWN",
            "reason": {"code": "LIMIT", "examined": 0},
        }

    leaves = generate_legal_policies(worlds)
    examined = 0
    feasible = 0
    best_key: tuple[int, int, tuple[str, ...]] | None = None
    best_plan: dict[str, Any] | None = None
    first_witness: dict[str, Any] | None = None

    for leaf in leaves:
        if stop_after_leaves is not None and examined >= stop_after_leaves:
            # Interrupted search discards incumbent and returns UNKNOWN LIMIT (A08, A09, T18)
            return {
                "v": 1,
                "examined": examined,
                "feasible": feasible,
                "outcome": "UNKNOWN",
                "reason": {"code": "LIMIT", "examined": examined},
            }

        examined += 1
        quant = quantify_future_choice(worlds, leaf, known_prior=known, mode=mode, k=k)
        if quant["safe"]:
            feasible += 1
            total_cost = sum(w.cost_for_slot(leaf[w.id]) for w in worlds)
            worst_cost = max(w.cost_for_slot(leaf[w.id]) for w in worlds)
            slot_vec = tuple(leaf[w.id] for w in worlds)
            candidate_key = (total_cost, worst_cost, slot_vec)
            if best_key is None or candidate_key < best_key:
                best_key = candidate_key
                best_plan = {
                    "v": 1,
                    "revision": contract.revision,
                    "assignments": [{"id": w.id, "slot": leaf[w.id]} for w in worlds],
                    "total": total_cost,
                    "worst": worst_cost,
                    "branches": list(branches),
                }
        elif first_witness is None and quant["witness"] is not None:
            first_witness = quant["witness"]

    if examined != m_product:
        return {
            "v": 1,
            "examined": examined,
            "feasible": feasible,
            "outcome": "UNKNOWN",
            "reason": {"code": "LIMIT", "examined": examined},
        }

    if best_plan is not None:
        return {
            "v": 1,
            "examined": examined,
            "feasible": feasible,
            "outcome": "READY",
            "plan": best_plan,
        }

    reason_obj: dict[str, Any] = {"code": "NO_POLICY", "examined": examined}
    if first_witness is not None:
        reason_obj["witness"] = first_witness
    return {
        "v": 1,
        "examined": examined,
        "feasible": 0,
        "outcome": "INFEASIBLE",
        "reason": reason_obj,
    }
