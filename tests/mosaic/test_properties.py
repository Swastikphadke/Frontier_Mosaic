"""Verification tests T51-T54 for deterministic generators and algebraic properties (W22)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import random
import pytest

from evaluation.mosaic import generate as gen
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import planner as pln
from toolshield.mosaic.contracts import ContractError, enumerate_worlds, parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _feasible_set_for_contract(raw_contract: dict) -> set[tuple[str, ...]]:
    contract = parse_contract(raw_contract)
    worlds = enumerate_worlds(contract)
    if len(worlds) < contract.k:
        return set()
    leaves = pln.generate_legal_policies(worlds)
    passing: set[tuple[str, ...]] = set()
    for leaf in leaves:
        q = pln.quantify_future_choice(
            worlds,
            leaf,
            known_prior=contract.audience.known,
            mode=contract.future.mode,
            k=contract.k,
        )
        if q["safe"]:
            passing.add(tuple(leaf[w.id] for w in worlds))
    return passing


def test_t51_generated_dev_cases_exact_optimum_and_shuffled_rows():
    """T51 (G): Generated development cases §09 compare exact optimum, reparse shuffled rows -> Identical plans, counts and negatives."""
    dev_suite = gen.generate_suite(base_seed=260100, mode="BAND", include_stress_n12=False)
    assert len(dev_suite) == 100  # 5 sizes x 20 seeds

    positive_count = 0
    negative_count = 0
    for item in dev_suite:
        contract = item["contract"]
        dec = item["expected_decision"]
        ver = item["oracle_check"]
        assert ver["verdict"] == "PASS"

        if dec["outcome"] == "READY":
            positive_count += 1
        else:
            negative_count += 1

        # Shuffle rows deterministically and verify identical decision, counts, and plan
        shuffled = copy.deepcopy(contract)
        rng = random.Random(item["seed"] + 999)
        rng.shuffle(shuffled["rows"])
        dec_shuf = pln.select(shuffled)
        ver_shuf = chk.verify(shuffled, dec_shuf)
        assert dec_shuf == dec
        assert ver_shuf["verdict"] == "PASS"

    assert positive_count > 0
    assert negative_count > 0


def test_t52_monotonicity_under_raising_k_and_removing_alternate():
    """T52 (G): Raise k by 1 where legal and remove one alternate in separate copies -> Passing set cannot grow. Same domain IDs."""
    dev_suite = gen.generate_suite(base_seed=260100, mode="BAND", include_stress_n12=False)
    checked_k = 0
    checked_opt = 0

    for item in dev_suite[:30]:
        base = item["contract"]
        base_set = _feasible_set_for_contract(base)

        # 1. Raise k by 1 where legal (k + 1 <= len(rows))
        if base["k"] + 1 <= len(base["rows"]):
            raised = copy.deepcopy(base)
            raised["k"] = base["k"] + 1
            raised_set = _feasible_set_for_contract(raised)
            assert raised_set.issubset(base_set)
            checked_k += 1

        # 2. Remove one alternate option from the first flexible row
        flex_rows = [r for r in base["rows"] if len(r["options"]) == 2]
        if flex_rows:
            reduced = copy.deepcopy(base)
            for r in reduced["rows"]:
                if r["id"] == flex_rows[0]["id"]:
                    r["options"] = [o for o in r["options"] if o["slot"] == r["preferred"]]
                    break
            reduced_set = _feasible_set_for_contract(reduced)
            assert reduced_set.issubset(base_set)
            checked_opt += 1

    assert checked_k >= 10
    assert checked_opt >= 10


def test_t53_bijective_id_renaming_invariance_and_duplicate_row_rejection():
    """T53 (G): Rename IDs bijectively per H5, then duplicate row instead -> Cost and feasibility invariant under rename, duplicate invalid."""
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    heldout = gen.build_heldout_cases()
    s0 = cases["S0"]
    h5 = heldout["H5"]

    d_s0 = pln.select(s0)
    d_h5 = pln.select(h5)
    assert d_s0["outcome"] == d_h5["outcome"] == "READY"
    assert d_s0["examined"] == d_h5["examined"] == 16
    assert d_s0["feasible"] == d_h5["feasible"] == 4
    assert d_s0["plan"]["total"] == d_h5["plan"]["total"] == 2
    assert d_s0["plan"]["worst"] == d_h5["plan"]["worst"] == 1
    assert chk.verify(h5, d_h5)["verdict"] == "PASS"

    # Duplicate row A under same ID -> INVALID
    dup = copy.deepcopy(s0)
    dup["rows"].append(copy.deepcopy(s0["rows"][0]))
    with pytest.raises(ContractError):
        parse_contract(dup)
    assert pln.select(dup)["outcome"] == "INVALID"


def test_t54_replay_every_feasible_plan_on_four_row_generated_dev_worlds(tmp_path: Path):
    """T54 (G): Replay every feasible plan on four-row generated development worlds -> Every prefix has >=k IDs, actual job and report linked."""
    dev_n4 = [
        gen.generate_seeded_case(n=4, j=j, base_seed=260100, mode="BAND")
        for j in range(6)
    ]
    replayed_plans = 0

    for idx, c_dict in enumerate(dev_n4):
        contract = parse_contract(c_dict)
        worlds = enumerate_worlds(contract)
        for p_idx, leaf in enumerate(pln.generate_legal_policies(worlds)):
            q = pln.quantify_future_choice(
                worlds, leaf, known_prior=contract.audience.known, mode="BAND", k=contract.k
            )
            if not q["safe"]:
                continue

            replayed_plans += 1
            total_cost = sum(w.cost_for_slot(leaf[w.id]) for w in worlds)
            worst_cost = max(w.cost_for_slot(leaf[w.id]) for w in worlds)
            plan_obj = {
                "v": 1,
                "revision": 1,
                "assignments": [{"id": w.id, "slot": leaf[w.id]} for w in worlds],
                "total": total_cost,
                "worst": worst_cost,
                "branches": ["BAND"],
            }
            arm_plan = {
                "arm": "PRIVATE_EVAL",
                "outcome": "READY",
                "decision": {
                    "v": 1,
                    "examined": 1,
                    "feasible": 1,
                    "outcome": "READY",
                    "plan": plan_obj,
                },
                "assignments": leaf,
                "withhold_report_for_slots": set(),
            }
            manifest = mf.build_manifest(
                campaign="t54",
                scenario=f"N4_{idx}_{p_idx}",
                arm="PRIVATE_EVAL",
                contract=contract.to_dict(),
            )
            observed_runs = []
            for w in worlds:
                w_store = tmp_path / f"n4_{idx}_{p_idx}_{w.id}"
                recs, settled = erun.execute_world_in_isolated_store(
                    store_dir=w_store,
                    contract=contract,
                    arm_plan=arm_plan,
                    world_id=w.id,
                    transport="cli",
                )
                observed_runs.append({"world": w.id, "records": recs})
                t_ver = tr.verify_truth(
                    settled,
                    contract=contract.to_dict(),
                    expected_world=w.id,
                    expected_slot=leaf[w.id],
                )
                assert t_ver["verdict"] == "PASS"

            rep = obs.audit(manifest, observed_runs)
            assert rep["verdict"] == "PASS"
            assert rep["minimum"] >= contract.k

    assert replayed_plans > 0
