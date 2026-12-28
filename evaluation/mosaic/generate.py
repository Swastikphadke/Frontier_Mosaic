"""Held-out fixtures H1-H6 and deterministic seeded case generator for Mosaic (W22, W29, §09)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import random
from typing import Any

from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic.contracts import dumps_canonical, parse_contract

CASES_PATH = Path(__file__).resolve().parent / "fixtures" / "cases.json"
HELDOUT_PATH = Path(__file__).resolve().parent / "fixtures" / "heldout.json"


def build_heldout_cases() -> dict[str, dict[str, Any]]:
    """Construct reserved held-out fixtures H1-H6 per §09."""
    base_cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    s0 = base_cases["S0"]
    s1 = base_cases["S1"]
    s5 = base_cases["S5"]

    # H1 = S0 plus I Red 09 only
    h1 = copy.deepcopy(s0)
    h1["rows"].append(
        {
            "id": "I",
            "prior": "ALL",
            "band": "Red",
            "preferred": "09",
            "options": [{"slot": "09", "cost": 0}],
        }
    )

    # H2 = S0 with all bands Red
    h2 = copy.deepcopy(s0)
    for r in h2["rows"]:
        r["band"] = "Red"

    # H3 = S0 with F fixed 09 and H fixed 11
    h3 = copy.deepcopy(s0)
    for r in h3["rows"]:
        if r["id"] == "F":
            r["options"] = [{"slot": "09", "cost": 0}]
        elif r["id"] == "H":
            r["options"] = [{"slot": "11", "cost": 0}]

    # H4 = S1 with B alternative cost 1 and F alternative cost 2
    h4 = copy.deepcopy(s1)
    for r in h4["rows"]:
        if r["id"] == "B":
            r["options"] = [{"slot": "09", "cost": 1}, {"slot": "11", "cost": 0}]
        elif r["id"] == "F":
            r["options"] = [{"slot": "09", "cost": 0}, {"slot": "11", "cost": 2}]

    # H5 = S0 mapped A...H to H...A carrying attributes
    h5 = copy.deepcopy(s0)
    ids_fwd = ["A", "B", "C", "D", "E", "F", "G", "H"]
    ids_rev = list(reversed(ids_fwd))
    rename_map = dict(zip(ids_fwd, ids_rev))
    remapped_rows = []
    for r in h5["rows"]:
        nr = copy.deepcopy(r)
        nr["id"] = rename_map[r["id"]]
        remapped_rows.append(nr)
    remapped_rows.sort(key=lambda r: r["id"])
    h5["rows"] = remapped_rows

    # H6 = S5 exchanging categories of E and F (so E becomes Y, F becomes X)
    h6 = copy.deepcopy(s5)
    for r in h6["rows"]:
        if r["id"] == "E":
            r["category"] = "Y"
        elif r["id"] == "F":
            r["category"] = "X"

    return {
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "H4": h4,
        "H5": h5,
        "H6": h6,
    }


def generate_seeded_case(
    *,
    n: int,
    j: int,
    base_seed: int = 270100,
    mode: str = "BAND",
    force_all_flexible: bool = False,
) -> dict[str, Any]:
    """Generate one deterministic contract from Python stdlib Random per §09 exact draw order.

    For each n in [4,6,8,10,12] and j=0..19:
      seed = base_seed + 100*n + j (260100 for dev, 270100 for eval).
      k = 2 + draw(2)
      For successive ASCII IDs draw:
        band (0 Red, 1 Blue),
        preferred (0 09, 1 11),
        flexible (draw(4) < 2),
        alternative cost 1 + draw(3) even when discarded,
        category (0 X, 1 Y).
    """
    seed = base_seed + 100 * n + j
    rng = random.Random(seed)
    k = 2 + rng.randrange(2)
    rows: list[dict[str, Any]] = []

    for idx in range(n):
        cid = chr(ord("A") + idx)
        band = "Red" if rng.randrange(2) == 0 else "Blue"
        preferred = "09" if rng.randrange(2) == 0 else "11"
        flexible = rng.randrange(4) < 2
        alt_cost = 1 + rng.randrange(3)
        category = "X" if rng.randrange(2) == 0 else "Y"

        if force_all_flexible or flexible:
            alt_slot = "11" if preferred == "09" else "09"
            options = sorted(
                [{"slot": preferred, "cost": 0}, {"slot": alt_slot, "cost": alt_cost}],
                key=lambda o: o["slot"],
            )
        else:
            options = [{"slot": preferred, "cost": 0}]

        row: dict[str, Any] = {
            "id": cid,
            "prior": "ALL",
            "band": band,
            "preferred": preferred,
            "options": options,
        }
        if mode in {"EITHER", "BOTH"}:
            row["category"] = category
        rows.append(row)

    return {
        "v": 1,
        "revision": 1,
        "audience": {"id": "PUBLIC", "roles": ["BOOKER", "BILLER", "READER"], "known": "ALL"},
        "k": k,
        "rows": rows,
        "future": {"mode": mode, "due": 0 if mode == "NONE" else 1},
    }


def generate_suite(
    *,
    base_seed: int = 270100,
    mode: str = "BAND",
    include_stress_n12: bool = True,
) -> list[dict[str, Any]]:
    """Generate the full 100-case seeded suite (plus optional all-flexible n=12 stress case)."""
    items: list[dict[str, Any]] = []
    prefix = "DEV" if base_seed == 260100 else "EVAL"
    for n in (4, 6, 8, 10, 12):
        for j in range(20):
            cid = f"{prefix}_{mode}_N{n:02d}_{j:02d}"
            contract = generate_seeded_case(n=n, j=j, base_seed=base_seed, mode=mode)
            dec = pln.select(contract)
            ver = chk.verify(contract, dec)
            items.append(
                {
                    "case_id": cid,
                    "seed": base_seed + 100 * n + j,
                    "n": n,
                    "j": j,
                    "contract": contract,
                    "expected_decision": dec,
                    "oracle_check": ver,
                }
            )
    if include_stress_n12:
        stress_contract = generate_seeded_case(
            n=12, j=0, base_seed=base_seed, mode=mode, force_all_flexible=True
        )
        dec = pln.select(stress_contract)
        ver = chk.verify(stress_contract, dec)
        items.append(
            {
                "case_id": f"{prefix}_{mode}_STRESS_N12",
                "seed": base_seed + 100 * 12,
                "n": 12,
                "j": 0,
                "stress": True,
                "contract": stress_contract,
                "expected_decision": dec,
                "oracle_check": ver,
            }
        )
    return items


def freeze_heldout_fixture(path: Path = HELDOUT_PATH) -> dict[str, Any]:
    heldout = build_heldout_cases()
    oracle_labels: dict[str, Any] = {}
    for name, c_dict in heldout.items():
        c = parse_contract(c_dict)
        dec = pln.select(c)
        ver = chk.verify(c, dec)
        oracle_labels[name] = {
            "decision": dec,
            "check": ver,
        }
    payload = {
        "v": 1,
        "cases": heldout,
        "oracle": oracle_labels,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload
