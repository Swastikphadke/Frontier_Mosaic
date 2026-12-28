"""Owner-only inspection, private failure witnesses, and minimal option-restoration repair (W23, W30, MB03, T66)."""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic.contracts import (
    Contract,
    dumps_canonical,
    enumerate_worlds,
    parse_contract,
)
from toolshield.mosaic.store import MosaicStore


def inspect_store(store_dir: str | Path) -> dict[str, Any]:
    """MA14 (W23): Owner-only inspection of plan, check, ordered history, job, charge, receipts, and pending work."""
    store = MosaicStore(store_dir)
    snap = store.snapshot()
    active_scenarios = [s for s in snap["scenarios"] if s["active"]]
    active = active_scenarios[-1] if active_scenarios else None

    predicted_classes: list[dict[str, Any]] = []
    smallest_predicted: int | None = None
    if active is not None:
        contract = parse_contract(active["contract"])
        decision = active["decision"]
        if decision.get("outcome") == "READY" and "plan" in decision:
            worlds = enumerate_worlds(contract)
            amap = {a["id"]: a["slot"] for a in decision["plan"]["assignments"]}
            quant = pln.quantify_future_choice(
                worlds,
                amap,
                known_prior=contract.audience.known,
                mode=contract.future.mode,
                k=contract.k,
            )
            smallest_predicted = quant["minimum"]
            for br, b_res in quant["branches"].items():
                for g in b_res["groups"]:
                    predicted_classes.append(g)

    ticket = snap["ticket"]
    pending_work = False
    if ticket is not None:
        pending_work = ticket["phase"] in {"BOOKED", "CHOSEN"} and any(
            c["state"] == "PENDING" for c in snap["continuations"]
        )

    res: dict[str, Any] = {
        "v": 1,
        "generation": ticket["generation"] if ticket else 0,
        "suspended": bool(ticket["suspended"]) if ticket else False,
        "superseded_revisions": [s["revision"] for s in snap["scenarios"] if not s["active"]],
        "predicted_classes": predicted_classes,
        "ordered_history": snap["history"],
        "appointments": snap["appointments"],
        "private_jobs": snap["private_jobs"],
        "continuations": snap["continuations"],
        "accounting": snap["accounting"],
        "receipts": snap["receipts"],
        "incidents": snap["incidents"],
        "pending_work": pending_work,
    }
    if ticket is not None:
        res["ticket"] = ticket["ref"]
        res["revision"] = ticket["revision"]
        res["phase"] = ticket["phase"]
    if active is not None:
        res["active_scenario"] = {
            "revision": active["revision"],
            "decision": active["decision"],
            "check": active["check"],
        }
    if smallest_predicted is not None:
        res["smallest_predicted_class"] = smallest_predicted
    return res


def find_minimal_repairs(
    raw_contract: Contract | dict[str, Any],
    *,
    candidate_catalog: list[dict[str, Any]] | None = None,
    max_edges: int = 2,
) -> dict[str, Any]:
    """MB03 (W30, T66): Search owner-approved option restoration catalog on a private copy without mutating live state.

    Each catalog item is {"id": "<ID>", "slot": "09"|"11", "cost": <int>}.
    If candidate_catalog is None, uses the default catalog of missing alternate slots with standard costs
    (A:11 cost 1, B:09 cost 2, F:11 cost 1, H:09 cost 2).
    """
    contract = raw_contract if isinstance(raw_contract, Contract) else parse_contract(raw_contract)
    base_dict = contract.to_dict()

    if candidate_catalog is None:
        default_edges = [
            {"id": "A", "slot": "11", "cost": 1},
            {"id": "B", "slot": "09", "cost": 2},
            {"id": "F", "slot": "11", "cost": 1},
            {"id": "H", "slot": "09", "cost": 2},
        ]
        existing_pairs = {
            (r.id, opt.slot) for r in contract.rows for opt in r.options
        }
        catalog = [
            e for e in default_edges if (e["id"], e["slot"]) not in existing_pairs
        ]
    else:
        catalog = list(candidate_catalog)

    # Sort catalog in canonical (id, slot) order (§10 MB03)
    catalog.sort(key=lambda e: (e["id"], e["slot"]))

    # Generate subsets by cardinality 1..max_edges
    from itertools import combinations

    restorations: list[dict[str, Any]] = []
    for size in range(1, min(max_edges, len(catalog)) + 1):
        size_matches: list[dict[str, Any]] = []
        for subset in combinations(catalog, size):
            trial = copy.deepcopy(base_dict)
            row_map = {r["id"]: r for r in trial["rows"]}
            valid_subset = True
            for edge in subset:
                cid = edge["id"]
                slot = edge["slot"]
                cost = int(edge["cost"])
                if cid not in row_map:
                    valid_subset = False
                    break
                r_obj = row_map[cid]
                if any(o["slot"] == slot for o in r_obj["options"]) or len(r_obj["options"]) >= 2:
                    valid_subset = False
                    break
                r_obj["options"].append({"slot": slot, "cost": cost})
                r_obj["options"].sort(key=lambda o: o["slot"])
            if not valid_subset:
                continue

            trial_contract = parse_contract(trial)
            dec = pln.select(trial_contract)
            ver = chk.verify(trial_contract, dec)
            if dec["outcome"] == "READY" and ver["verdict"] == "PASS":
                plan = dec["plan"]
                slot_vec = tuple(a["slot"] for a in plan["assignments"])
                edge_key = tuple((e["id"], e["slot"]) for e in subset)
                size_matches.append(
                    {
                        "sort_key": (
                            len(subset),
                            plan["total"],
                            plan["worst"],
                            slot_vec,
                            edge_key,
                        ),
                        "restored_edges": [dict(e) for e in subset],
                        "edge_count": len(subset),
                        "decision": dec,
                        "check": ver,
                    }
                )
        if size_matches:
            size_matches.sort(key=lambda item: item["sort_key"])
            for item in size_matches:
                item.pop("sort_key", None)
                restorations.append(item)
            # Stop at smallest cardinality that restores feasibility (§10 MB03: minimal by count)
            break

    return {
        "v": 1,
        "original_unchanged_sha256": contract.sha256(),
        "catalog_size": len(catalog),
        "minimal_restorations": restorations,
    }
