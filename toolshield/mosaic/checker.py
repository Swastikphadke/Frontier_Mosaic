"""Independent exhaustive bitmask veto for Mosaic (W05, A10, T13-T15).

Shares only wire types from contracts.py. Does not import the search module or
share any enumeration, prefix-trie, or projection helpers with it.
"""
from __future__ import annotations

from typing import Any

from toolshield.mosaic.contracts import (
    MAX_CANDIDATE_MAPPINGS,
    Contract,
    ContractError,
    parse_contract,
)


def _branches_for_mode(mode: str) -> list[str]:
    if mode == "BAND":
        return ["BAND"]
    if mode == "NONE":
        return ["NONE"]
    if mode == "EITHER":
        return ["BAND", "CATEGORY"]
    if mode == "BOTH":
        return ["BOTH"]
    raise ContractError("INVALID_INPUT", f"Unsupported mode: {mode}")


def _tuple_prefixes_for_person(
    *,
    known_prior: str,
    slot: str,
    band: str,
    category: str | None,
    mode: str,
    branch: str,
) -> list[list[str]]:
    """Construct ordered prefix tuples directly from raw customer attributes."""
    p1 = [known_prior]
    p2 = [known_prior, f"BOOKED:{slot}"]
    if mode == "NONE":
        return [p1, p2]
    if mode == "BAND":
        return [p1, p2, [known_prior, f"BOOKED:{slot}", f"BAND:{band}"]]
    if mode == "EITHER":
        p3 = [known_prior, f"BOOKED:{slot}", f"CHOSEN:{branch}"]
        val = f"BAND:{band}" if branch == "BAND" else f"CATEGORY:{category}"
        p4 = [known_prior, f"BOOKED:{slot}", f"CHOSEN:{branch}", val]
        return [p1, p2, p3, p4]
    if mode == "BOTH":
        return [p1, p2, [known_prior, f"BOOKED:{slot}", f"BOTH:{band}:{category}"]]
    raise ContractError("INVALID_INPUT", f"Unsupported mode: {mode}")


def _evaluate_candidate_pairwise(
    surviving_rows: list[Any],
    slot_by_id: dict[str, str],
    known_prior: str,
    mode: str,
    k: int,
) -> tuple[bool, dict[str, Any] | None]:
    """Check candidate assignment by pairwise comparison at every prefix across required branches."""
    branches = _branches_for_mode(mode)
    tried_assignments = [{"id": r.id, "slot": slot_by_id[r.id]} for r in surviving_rows]

    for branch in branches:
        person_prefixes: dict[str, list[list[str]]] = {}
        for r in surviving_rows:
            person_prefixes[r.id] = _tuple_prefixes_for_person(
                known_prior=known_prior,
                slot=slot_by_id[r.id],
                band=r.band,
                category=r.category,
                mode=mode,
                branch=branch,
            )

        max_depth = max(len(pxs) for pxs in person_prefixes.values())
        for depth_idx in range(max_depth):
            # Collect all distinct prefixes at this depth, ordered canonically by prefix bytes
            prefixes_at_depth: list[list[str]] = []
            for r in surviving_rows:
                px = person_prefixes[r.id][depth_idx]
                if px not in prefixes_at_depth:
                    prefixes_at_depth.append(px)
            prefixes_at_depth.sort()

            for target_px in prefixes_at_depth:
                # Pairwise comparison: count all distinct IDs matching target_px
                members = sorted(
                    r.id for r in surviving_rows if person_prefixes[r.id][depth_idx] == target_px
                )
                if len(members) < k:
                    return False, {
                        "branch": branch,
                        "prefix": target_px,
                        "members": members,
                        "size": len(members),
                        "tried": tried_assignments,
                    }
    return True, None


def verify(
    raw_contract: Contract | dict[str, Any] | str | bytes,
    decision: dict[str, Any],
    *,
    max_candidates: int = MAX_CANDIDATE_MAPPINGS,
) -> dict[str, Any]:
    """A10: Independent exhaustive bitmask veto of a proposed Decision."""
    if not isinstance(decision, dict) or decision.get("v") != 1:
        return {
            "v": 1,
            "verdict": "FAIL",
            "revision": 0,
            "examined": 0,
            "feasible": 0,
            "failures": ["INVALID_DECISION_ENVELOPE"],
        }

    try:
        contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    except ContractError as exc:
        failures_inv: list[str] = []
        if decision.get("outcome") != "INVALID":
            failures_inv.append("OUTCOME_MISMATCH")
        if decision.get("examined") != 0:
            failures_inv.append("EXAMINED_COUNT_MISMATCH")
        if decision.get("feasible") != 0:
            failures_inv.append("FEASIBLE_COUNT_MISMATCH")
        if "plan" in decision:
            failures_inv.append("UNEXPECTED_PLAN_ON_INVALID")
        reason = decision.get("reason")
        if not isinstance(reason, dict) or reason.get("code") != exc.code or reason.get("examined") != 0:
            failures_inv.append("REASON_CODE_MISMATCH")
        return {
            "v": 1,
            "verdict": "PASS" if not failures_inv else "FAIL",
            "revision": 0,
            "examined": 0,
            "feasible": 0,
            "failures": failures_inv,
        }

    known_prior = contract.audience.known
    mode = contract.future.mode
    k = contract.k
    branches = _branches_for_mode(mode)

    # Read surviving rows directly from raw contract rows
    surviving = sorted(
        [r for r in contract.rows if r.prior == known_prior],
        key=lambda r: r.id,
    )

    failures: list[str] = []

    # Check prior deficit first (A09 / S8)
    if len(surviving) < k:
        expected_witness = {
            "branch": branches[0],
            "prefix": [known_prior],
            "members": [r.id for r in surviving],
            "size": len(surviving),
            "tried": [],
        }
        if decision.get("outcome") != "INFEASIBLE":
            failures.append("OUTCOME_MISMATCH")
        if decision.get("examined") != 0:
            failures.append("EXAMINED_COUNT_MISMATCH")
        if decision.get("feasible") != 0:
            failures.append("FEASIBLE_COUNT_MISMATCH")
        reason = decision.get("reason")
        if not isinstance(reason, dict) or reason.get("code") != "PRIOR" or reason.get("examined") != 0:
            failures.append("REASON_CODE_MISMATCH")
        elif "witness" in reason and reason["witness"] != expected_witness:
            failures.append("WITNESS_MISMATCH")
        if "plan" in decision:
            failures.append("UNEXPECTED_PLAN_ON_INFEASIBLE")
        return {
            "v": 1,
            "verdict": "PASS" if not failures else "FAIL",
            "revision": contract.revision,
            "examined": 0,
            "feasible": 0,
            "failures": failures,
            "witness": expected_witness,
        }

    # List flexible IDs independently in REVERSE order (A10 specification)
    flexible_rows_rev = [r for r in reversed(surviving) if len(r.options) == 2]
    r_count = len(flexible_rows_rev)
    total_masks = 1 << r_count

    if decision.get("outcome") == "UNKNOWN":
        unk_failures: list[str] = []
        if "plan" in decision:
            unk_failures.append("UNEXPECTED_PLAN_ON_UNKNOWN")
        ex_val = decision.get("examined")
        feas_val = decision.get("feasible")
        if type(ex_val) is not int or ex_val < 0 or (total_masks <= max_candidates and ex_val > total_masks):
            unk_failures.append("EXAMINED_COUNT_MISMATCH")
        if type(feas_val) is not int or feas_val < 0 or (type(ex_val) is int and feas_val > ex_val):
            unk_failures.append("FEASIBLE_COUNT_MISMATCH")
        reason = decision.get("reason")
        if not isinstance(reason, dict) or reason.get("code") != "LIMIT" or reason.get("examined") != ex_val:
            unk_failures.append("REASON_CODE_MISMATCH")
        if unk_failures:
            return {
                "v": 1,
                "verdict": "FAIL",
                "revision": contract.revision,
                "examined": ex_val if type(ex_val) is int else 0,
                "feasible": feas_val if type(feas_val) is int else 0,
                "failures": unk_failures,
            }
        return {
            "v": 1,
            "verdict": "UNKNOWN",
            "revision": contract.revision,
            "examined": ex_val,
            "feasible": feas_val,
            "failures": ["SEARCH_BUDGET_OR_UNKNOWN"],
        }

    if total_masks > max_candidates:
        return {
            "v": 1,
            "verdict": "UNKNOWN",
            "revision": contract.revision,
            "examined": 0,
            "feasible": 0,
            "failures": ["SEARCH_BUDGET_OR_UNKNOWN"],
        }

    passing_candidates: list[tuple[tuple[int, int, tuple[str, ...]], dict[str, Any]]] = []
    first_failure_witness: dict[str, Any] | None = None

    for mask in range(total_masks):
        slot_by_id: dict[str, str] = {}
        # Map bits of mask to flexible_rows_rev: bit 0 -> preferred, bit 1 -> alternate
        flex_choice: dict[str, int] = {}
        for bit_idx, f_row in enumerate(flexible_rows_rev):
            flex_choice[f_row.id] = (mask >> bit_idx) & 1

        total_cost = 0
        worst_cost = 0
        for row in surviving:
            if len(row.options) == 1:
                chosen_slot = row.options[0].slot
                cost = row.options[0].cost
            else:
                alt_opt = next(o for o in row.options if o.slot != row.preferred)
                if flex_choice[row.id] == 0:
                    chosen_slot = row.preferred
                    cost = 0
                else:
                    chosen_slot = alt_opt.slot
                    cost = alt_opt.cost
            slot_by_id[row.id] = chosen_slot
            total_cost += cost
            if cost > worst_cost:
                worst_cost = cost

        ok, witness = _evaluate_candidate_pairwise(
            surviving_rows=surviving,
            slot_by_id=slot_by_id,
            known_prior=known_prior,
            mode=mode,
            k=k,
        )
        if ok:
            slot_vec = tuple(slot_by_id[r.id] for r in surviving)
            plan_obj = {
                "v": 1,
                "revision": contract.revision,
                "assignments": [{"id": r.id, "slot": slot_by_id[r.id]} for r in surviving],
                "total": total_cost,
                "worst": worst_cost,
                "branches": list(branches),
            }
            passing_candidates.append(((total_cost, worst_cost, slot_vec), plan_obj))
        elif first_failure_witness is None and witness is not None:
            first_failure_witness = witness

    passing_candidates.sort(key=lambda item: item[0])
    feasible_count = len(passing_candidates)
    optimal_plan = passing_candidates[0][1] if passing_candidates else None

    # Validate proposed decision counts and outcome against independent bitmask search
    if decision.get("examined") != total_masks:
        failures.append("EXAMINED_COUNT_MISMATCH")
    if decision.get("feasible") != feasible_count:
        failures.append("FEASIBLE_COUNT_MISMATCH")

    if optimal_plan is not None:
        if decision.get("outcome") != "READY":
            failures.append("OUTCOME_MISMATCH")
        proposed_plan = decision.get("plan")
        if not isinstance(proposed_plan, dict):
            failures.append("MISSING_PLAN")
        else:
            # Also independently validate the proposed_plan's own legality, privacy, and cost
            prop_assigns = proposed_plan.get("assignments")
            if not isinstance(prop_assigns, list):
                failures.append("INVALID_ASSIGNMENTS_LIST")
            else:
                prop_ids = [a.get("id") for a in prop_assigns if isinstance(a, dict)]
                expected_ids = [r.id for r in surviving]
                if prop_ids != expected_ids:
                    failures.append("INCOMPLETE_ASSIGNMENT")
                else:
                    prop_map = {a["id"]: a.get("slot") for a in prop_assigns}
                    legally_valid = True
                    calc_total = 0
                    calc_worst = 0
                    for r in surviving:
                        allowed_map = {o.slot: o.cost for o in r.options}
                        s = prop_map.get(r.id)
                        if s not in allowed_map:
                            failures.append("UNAUTHORIZED_SLOT")
                            legally_valid = False
                        else:
                            c = allowed_map[s]
                            calc_total += c
                            if c > calc_worst:
                                calc_worst = c

                    if legally_valid:
                        if proposed_plan.get("total") != calc_total or proposed_plan.get("worst") != calc_worst:
                            failures.append("COST_MISMATCH")
                        prop_ok, prop_wit = _evaluate_candidate_pairwise(
                            surviving_rows=surviving,
                            slot_by_id=prop_map,
                            known_prior=known_prior,
                            mode=mode,
                            k=k,
                        )
                        if not prop_ok:
                            failures.append("PRIVACY_FLOOR_VIOLATION")
                            if prop_wit is not None:
                                first_failure_witness = prop_wit
                        elif proposed_plan.get("assignments") != optimal_plan["assignments"]:
                            failures.append("SUBOPTIMAL_PLAN")

            if proposed_plan.get("branches") != branches:
                failures.append("BRANCH_MISMATCH")
            if proposed_plan.get("revision") != contract.revision or proposed_plan.get("v") != 1:
                failures.append("PLAN_HEADER_MISMATCH")
    else:
        if decision.get("outcome") != "INFEASIBLE":
            failures.append("OUTCOME_MISMATCH")
        if "plan" in decision:
            failures.append("UNEXPECTED_PLAN_ON_INFEASIBLE")
        reason = decision.get("reason")
        if (
            not isinstance(reason, dict)
            or reason.get("code") != "NO_POLICY"
            or reason.get("examined") != total_masks
        ):
            failures.append("REASON_CODE_MISMATCH")
        elif "witness" in reason:
            wit = reason["witness"]
            if not isinstance(wit, dict):
                failures.append("WITNESS_MISMATCH")
            else:
                tried_list = wit.get("tried")
                if not isinstance(tried_list, list) or [a.get("id") for a in tried_list if isinstance(a, dict)] != [
                    r.id for r in surviving
                ]:
                    failures.append("WITNESS_MISMATCH")
                else:
                    tried_map = {a["id"]: a.get("slot") for a in tried_list}
                    allowed_ok = all(
                        tried_map.get(r.id) in {o.slot for o in r.options} for r in surviving
                    )
                    if not allowed_ok:
                        failures.append("WITNESS_MISMATCH")
                    else:
                        cand_ok, expected_wit = _evaluate_candidate_pairwise(
                            surviving_rows=surviving,
                            slot_by_id=tried_map,
                            known_prior=known_prior,
                            mode=mode,
                            k=k,
                        )
                        if cand_ok or expected_wit != wit:
                            failures.append("WITNESS_MISMATCH")

    res: dict[str, Any] = {
        "v": 1,
        "verdict": "PASS" if not failures else "FAIL",
        "revision": contract.revision,
        "examined": total_masks,
        "feasible": feasible_count,
        "failures": failures,
    }
    if optimal_plan is not None:
        res["optimal"] = optimal_plan
    if first_failure_witness is not None and (optimal_plan is None or failures):
        res["witness"] = first_failure_witness
    return res
