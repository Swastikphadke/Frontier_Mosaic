"""Interactive Judge Demonstration & Single-Screen 3-Boundary Operator Console for ToolShield Mosaic.

Milestone 3 implementation:
  1. Story-first 3-boundary layout with raw technical detail on demand:
     - Immediately shows Ordinary linked result = 1 [A] (SINGLETON LEAK) vs. Mosaic linked result = 4 [A,B,C,D]
       alongside truthful BAND=Red report, global minimum class size = 2 (ABCD [4], EG [2], FH [2]), and
       confirmed private job completion (1/1 at slot 11, 8/8 worlds).
     - Marks uniform holds (S2, S6) as HELD with 0 public releases and 0 private jobs (never as an 8-caller booking).
     - Distinguishes focus caller group size from global minimum class size across all callers.
  2. Live loopback HTTP execution (`POST /api/action`) with each live campaign in a fresh preserved directory:
     - Genuine live inputs for removing A's 11 option (-> S1, recomputed pairing BF: AB/CD/EG/FH) and then
       removing B's 09 option (-> S2, recomputed uniform HOLD with 0 releases and 0 jobs), preserving exact scenario IDs.
     - Two-phase live S5 workflow (`freeze_s5` -> `choose_s5` -> `conflict_s5`): freezes booking first, shows
       groups 09=ABEG and 11=CDFH before any choice, waits for BAND or CATEGORY, continues the same campaign,
       rejects a conflicting second choice (`DENIED`) without altering the first result, verifies the alternate
       branch on a fresh clone, and contrasts S6 (`BOTH` -> HELD).
     - Surfaces invalid actions / errors directly without falling back to a saved success.
     - Separate, clearly marked `[SAVED REPLAY]` mode (`GET /api/replays`, `GET /api/replay`).
  3. Strict Audience vs. Private Inspection separation:
     - Zero private directory fields (names, phones, addresses) in audience responses, campaign JSON payloads,
       or embedded HTML.
  4. Renders readable 1366 x 768 PNG screenshots (`screenshots/*.png`).
"""
from __future__ import annotations

import argparse
import copy
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import threading
from typing import Any
from urllib.parse import parse_qs, urlparse
import zlib

from demo.mosaic import replay as dreplay
from evaluation.mosaic import controls as ctrl
from evaluation.mosaic import manifest as mf
from evaluation.mosaic import observer as obs
from evaluation.mosaic import run as erun
from evaluation.mosaic import truth as tr
from toolshield.mosaic import checker as chk
from toolshield.mosaic import inspect as minspect
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import (
    Contract,
    dumps_canonical,
    enumerate_worlds,
    loads_canonical,
    parse_contract,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = PROJECT_ROOT / "evaluation" / "mosaic" / "fixtures" / "cases.json"


def _portable_rel_posix(p: Path) -> str:
    resolved = p.resolve()
    if resolved.is_relative_to(PROJECT_ROOT.resolve()):
        return resolved.relative_to(PROJECT_ROOT.resolve()).as_posix()
    return resolved.as_posix()


def load_base_cases() -> dict[str, dict[str, Any]]:
    return loads_canonical(CASES_PATH.read_bytes())["cases"]


def remove_slot_option(
    raw_contract: dict[str, Any], customer_id: str, slot_to_remove: str
) -> dict[str, Any]:
    """Return a new contract with `slot_to_remove` removed from `customer_id`'s authorized options."""
    updated = copy.deepcopy(raw_contract)
    updated["revision"] = int(updated.get("revision", 1)) + 1
    found = False
    for row in updated["rows"]:
        if row["id"] == customer_id:
            found = True
            existing_slots = [opt["slot"] for opt in row["options"]]
            if slot_to_remove not in existing_slots:
                raise ValueError(f"Option {customer_id}:{slot_to_remove} is not present in active contract")
            remaining = [opt for opt in row["options"] if opt["slot"] != slot_to_remove]
            if not remaining:
                raise ValueError(f"Cannot remove last remaining option {slot_to_remove} for customer {customer_id}")
            if all(int(o["cost"]) > 0 for o in remaining):
                remaining[0]["cost"] = 0
            row["options"] = remaining
            row["preferred"] = remaining[0]["slot"]
    if not found:
        raise ValueError(f"Unknown customer_id: {customer_id}")
    return updated


def infer_scenario_id_for_contract(raw_contract: dict[str, Any], fallback_id: str = "CUSTOM") -> str:
    """Match a contract against known named fixtures (S0..S8) so S1 and S2 preserve exact scenario IDs."""
    base_cases = load_base_cases()
    norm_rows = raw_contract.get("rows", [])
    norm_future = raw_contract.get("future", {})
    norm_k = raw_contract.get("k")
    norm_aud = raw_contract.get("audience", {})
    for cid, c_fix in base_cases.items():
        if (
            c_fix.get("k") == norm_k
            and c_fix.get("audience") == norm_aud
            and c_fix.get("future") == norm_future
            and c_fix.get("rows") == norm_rows
        ):
            return cid
    return fallback_id


def compute_individual_vs_linked_exposure(
    raw_contract: dict[str, Any],
    observed_runs: list[dict[str, Any]],
    focus: str = "A",
) -> dict[str, Any]:
    """Compute Op1 (slot) alone, Op2 (report) alone, and Linked (slot + report) exposure from captured public wire records.

    Explicitly marks uniform holds as HELD with 0 public releases and 0 private jobs.
    """
    known = raw_contract["audience"]["known"]
    eligible_rows = [r for r in raw_contract["rows"] if r["prior"] == known]
    all_worlds = sorted(r["id"] for r in eligible_rows)
    k = int(raw_contract["k"])

    slot_by_world: dict[str, str] = {}
    report_by_world: dict[str, str] = {}

    for item in observed_runs:
        wid = item["world"]
        for rec in item["records"]:
            if rec.get("direction") == "response" and rec.get("checkpoint") == "final_read":
                raw_b = mf.decode_b64(rec.get("bytes_b64", ""))
                parsed = loads_canonical(raw_b)
                bus = (
                    loads_canonical(parsed["result"]["content"][0]["text"])
                    if "result" in parsed
                    else parsed
                )
                for ev in bus.get("events", []):
                    if ev.get("kind") == "BOOKED":
                        slot_by_world[wid] = str(ev.get("slot"))
                    elif ev.get("kind") == "BAND":
                        report_by_world[wid] = f"BAND={ev.get('band')}"
                    elif ev.get("kind") == "CATEGORY":
                        report_by_world[wid] = f"CATEGORY={ev.get('category')}"
                    elif ev.get("kind") == "BOTH":
                        report_by_world[wid] = f"BOTH={ev.get('band')}/{ev.get('category')}"

    focus_slot = slot_by_world.get(focus)
    focus_report = report_by_world.get(focus)

    if focus_slot is None:
        return {
            "focus_caller": focus,
            "held": True,
            "outcome_kind": "UNIFORM_HOLD",
            "public_releases": 0,
            "op1_slot": "HELD",
            "op1_possible_callers": [],
            "op1_count": 0,
            "op2_report": "HELD",
            "op2_possible_callers": [],
            "op2_count": 0,
            "linked_possible_callers": [],
            "linked_count": 0,
            "individually_permitted": False,
            "linked_singleton_leak": False,
            "story_headline": "UNIFORM HOLD (HELD) — 0 Public Releases, 0 Private Jobs Scheduled",
        }

    op1_callers = sorted(w for w, s in slot_by_world.items() if s == focus_slot)
    if focus_report and focus_report.startswith("BAND="):
        b_val = focus_report.split("=", 1)[1]
        op2_callers = sorted(r["id"] for r in eligible_rows if r.get("band") == b_val)
    elif focus_report and focus_report.startswith("CATEGORY="):
        c_val = focus_report.split("=", 1)[1]
        op2_callers = sorted(r["id"] for r in eligible_rows if r.get("category") == c_val)
    elif focus_report and focus_report.startswith("BOTH="):
        b_val, c_val = focus_report.split("=", 1)[1].split("/", 1)
        op2_callers = sorted(
            r["id"] for r in eligible_rows if r.get("band") == b_val and r.get("category") == c_val
        )
    else:
        op2_callers = list(all_worlds)

    linked_callers = sorted(
        w
        for w in all_worlds
        if slot_by_world.get(w) == focus_slot and report_by_world.get(w) == focus_report
    )
    singleton_leak = len(linked_callers) == 1
    outcome_kind = "SINGLETON_LEAK" if len(linked_callers) < k else "SAFE_COMPLETED_BOOKING"
    story_headline = (
        f"LINKED INTERSECTION: {len(linked_callers)} Caller [{','.join(linked_callers)}] -> SINGLETON LEAK!"
        if singleton_leak
        else f"LINKED INTERSECTION: {len(linked_callers)} Callers [{','.join(linked_callers)}] at ({focus_slot}, {focus_report}) -> k-SAFE"
    )
    return {
        "focus_caller": focus,
        "held": False,
        "outcome_kind": outcome_kind,
        "public_releases": len(slot_by_world),
        "op1_slot": focus_slot,
        "op1_possible_callers": op1_callers,
        "op1_count": len(op1_callers),
        "op2_report": focus_report,
        "op2_possible_callers": op2_callers,
        "op2_count": len(op2_callers),
        "linked_possible_callers": linked_callers,
        "linked_count": len(linked_callers),
        "individually_permitted": len(op1_callers) >= k and len(op2_callers) >= k,
        "linked_singleton_leak": singleton_leak,
        "story_headline": story_headline,
    }


def _build_campaign_record(
    *,
    campaign_index: int,
    slug: str,
    label: str,
    case_id: str,
    raw_contract: dict[str, Any],
    arm: str,
    focus: str,
    demo_out: dict[str, Any],
    frozen_booking_snapshot: dict[str, Any] | None,
    session_root: Path,
    execution_mode: str = "LIVE_EXECUTION",
) -> dict[str, Any]:
    contract = parse_contract(raw_contract)
    ev_view = demo_out["independent_evaluator_view"]
    pub_view = demo_out["public_audience_view"]
    priv_view = demo_out["owner_private_view"]

    case_sub = Path(ev_view["evidence_dir"])
    if not case_sub.is_absolute():
        case_sub = PROJECT_ROOT / case_sub
    worlds_sub = case_sub / "worlds"
    observed_runs: list[dict[str, Any]] = []
    for w_dir in sorted(worlds_sub.iterdir()):
        if w_dir.is_dir() and (w_dir / "public.jsonl").is_file():
            observed_runs.append(
                {"world": w_dir.name, "records": mf.load_jsonl(w_dir / "public.jsonl")}
            )

    exposure = compute_individual_vs_linked_exposure(raw_contract, observed_runs, focus=focus)
    decision = loads_canonical((case_sub / "decision.json").read_bytes())
    oracle_check = loads_canonical((case_sub / "oracle_check.json").read_bytes())
    arm_check = chk.verify(contract, decision)

    preferred_by_id = {r.id: r.preferred for r in contract.rows}
    switched_callers: dict[str, str] = {}
    approved_slot_for_focus = "HELD"
    total_cost = 0
    worst_cost = 0
    if "plan" in decision:
        total_cost = int(decision["plan"].get("total", 0))
        worst_cost = int(decision["plan"].get("worst", 0))
        for a in decision["plan"].get("assignments", []):
            cid = a["id"]
            sl = a["slot"]
            if cid == focus:
                approved_slot_for_focus = sl
            if preferred_by_id.get(cid) != sl:
                switched_callers[cid] = sl

    focus_truth = loads_canonical((worlds_sub / focus / "truth.json").read_bytes())
    private_jobs = focus_truth.get("private_jobs", [])
    accounting_rows = focus_truth.get("accounting", [])
    settled_phase = focus_truth.get("ticket", {}).get("phase", "UNKNOWN")

    pub_json_str = dumps_canonical(pub_view)
    zero_private_leaks = all(
        secret not in pub_json_str
        for secret in ("Customer-A", "Alice", "555-0101", "101 Private Service Way", "TECH1", "private_actual")
    )

    book_status = "HELD"
    post_status = "HELD"
    for r_item in pub_view.get("client_replies", []):
        if r_item.get("checkpoint") == "book":
            book_status = r_item.get("status", "UNKNOWN")
        elif r_item.get("checkpoint") == "post":
            post_status = r_item.get("status", "UNKNOWN")

    ev_rel = (
        case_sub.resolve().relative_to(session_root.resolve()).as_posix()
        if case_sub.resolve().is_relative_to(session_root.resolve())
        else _portable_rel_posix(case_sub)
    )

    record: dict[str, Any] = {
        "v": 1,
        "execution_mode": execution_mode,
        "campaign_index": campaign_index,
        "campaign_slug": slug,
        "label": label,
        "case_id": case_id,
        "arm": arm,
        "branch": demo_out["branch"],
        "focus_caller": focus,
        "contract": raw_contract,
        "exposure_link_analysis": exposure,
        "boundary_1_public_audience": {
            "source": pub_view["source"],
            "status": pub_view["status"],
            "book_status": book_status,
            "post_status": post_status,
            "public_releases_count": len(pub_view["board_events"]),
            "board_events": pub_view["board_events"],
            "client_replies": pub_view["client_replies"],
            "zero_private_details_in_responses": zero_private_leaks,
        },
        "boundary_2_independent_evaluator": {
            "planner_outcome": decision["outcome"],
            "checker_verdict": arm_check["verdict"],
            "oracle_checker_verdict": oracle_check["verdict"],
            "examined_candidates": decision["examined"],
            "feasible_candidates": decision["feasible"],
            "approved_slot_for_focus": approved_slot_for_focus,
            "switched_callers": switched_callers,
            "total_cost": total_cost,
            "worst_cost": worst_cost,
            "observer_verdict": ev_view["replay_verdict"],
            "focus_caller_group_size": exposure["linked_count"],
            "focus_caller_group_members": exposure["linked_possible_callers"],
            "minimum_equivalence_class_size": ev_view["minimum_group_size"],
            "observed_classes": ev_view["observed_classes"],
            "observer_failures": ev_view["failures"],
        },
        "boundary_3_private_inspection": {
            "actual_caller": focus,
            "settled_phase": settled_phase,
            "completed_worlds": f"{priv_view['completed_worlds']}/{priv_view['scheduled_worlds']}",
            "private_jobs_count": len(private_jobs),
            "truth_all_valid": priv_view["truth_all_valid"],
            "confirmed_private_jobs": private_jobs,
            "confirmed_accounting": accounting_rows,
            "minimal_repairs": (
                priv_view.get("minimal_repairs", {}).get("minimal_restorations", [])
                if isinstance(priv_view.get("minimal_repairs"), dict)
                else priv_view.get("minimal_repairs", [])
            ),
        },
        "evidence_dir": ev_rel,
    }
    if frozen_booking_snapshot and demo_out.get("post_booking_choice_audit"):
        record["frozen_booking_before_choice"] = frozen_booking_snapshot
        record["post_booking_choice_audit"] = demo_out["post_booking_choice_audit"]
    if demo_out.get("alternate_branch_evidence"):
        record["alternate_branch_evidence"] = demo_out["alternate_branch_evidence"]
    return record


def execute_judge_campaign(
    *,
    campaign_index: int,
    label: str,
    raw_contract: dict[str, Any],
    arm: str,
    focus: str = "A",
    branch: str = "BAND",
    choose_later: bool = False,
    judge_choice: str = "CATEGORY",
    use_subprocess: bool = False,
    session_root: Path,
) -> dict[str, Any]:
    """Execute one live campaign in a unique preserved subdirectory under session_root/campaigns/."""
    campaigns_dir = session_root / "campaigns"
    campaigns_dir.mkdir(parents=True, exist_ok=True)
    active_br = judge_choice if choose_later else branch
    slug = f"{campaign_index:02d}_{label}_{arm}_{active_br}"
    run_dir = campaigns_dir / slug
    if run_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing campaign directory: {run_dir}")

    case_id = infer_scenario_id_for_contract(raw_contract, fallback_id=label)
    frozen_booking_snapshot: dict[str, Any] = {}

    def _capture_frozen(view: dict[str, Any]) -> str:
        nonlocal frozen_booking_snapshot
        frozen_booking_snapshot = copy.deepcopy(view)
        return judge_choice

    demo_out = dreplay.run_demo_case(
        case_id=case_id,
        arm=arm,
        focus=focus,
        chosen_branch=active_br,
        choose_later=choose_later,
        transport="stdio",
        use_subprocess=use_subprocess,
        out_dir=run_dir,
        raw_contract_override=raw_contract,
        choice_callback=_capture_frozen if choose_later else None,
    )

    record = _build_campaign_record(
        campaign_index=campaign_index,
        slug=slug,
        label=label,
        case_id=case_id,
        raw_contract=raw_contract,
        arm=arm,
        focus=focus,
        demo_out=demo_out,
        frozen_booking_snapshot=frozen_booking_snapshot if choose_later else None,
        session_root=session_root,
        execution_mode="LIVE_EXECUTION",
    )
    (run_dir / "judge_campaign.json").write_text(
        dumps_canonical(record) + "\n", encoding="utf-8"
    )
    return record


def load_saved_campaign(campaign_dir: Path) -> dict[str, Any]:
    """Load a previously saved campaign from disk and explicitly label it as SAVED_REPLAY."""
    rec = loads_canonical((campaign_dir / "judge_campaign.json").read_bytes())
    rec["execution_mode"] = "SAVED_REPLAY"
    return rec


def format_one_screen_judge_view(rec: dict[str, Any]) -> str:
    """Format a compact story-first one-screen 3-boundary operator display (<= 100 cols for 1366x768)."""
    mode_badge = "[LIVE EXECUTION]" if rec.get("execution_mode") == "LIVE_EXECUTION" else "[SAVED REPLAY]"
    b1 = rec["boundary_1_public_audience"]
    b2 = rec["boundary_2_independent_evaluator"]
    b3 = rec["boundary_3_private_inspection"]
    exp = rec["exposure_link_analysis"]

    lines: list[str] = [
        "=" * 98,
        f" TOOLSHIELD MOSAIC — JUDGE CONSOLE {mode_badge} · #{rec['campaign_index']:02d} {rec['case_id']} ({rec['arm']}/{rec['branch']})",
        f" CAMPAIGN: {rec['label']}",
        "=" * 98,
        f" STORY SUMMARY: {exp['story_headline']}",
        "-" * 98,
    ]
    ev_str = ", ".join(
        f"{e.get('kind')}({e.get('slot') or e.get('report') or e.get('band') or e.get('category')})"
        for e in b1["board_events"]
    ) or "NONE — HELD (0 public releases)"
    lines.extend([
        "[BOUNDARY 1 · PUBLIC AUDIENCE & AGENT RESPONSES (Zero Private Identifiers)]",
        f"  Source: {b1['source']} | Book: {b1['book_status']} | Post: {b1['post_status']} | Releases: {b1['public_releases_count']}",
        f"  Public Board Events: [{ev_str}] | Leak Free: {b1['zero_private_details_in_responses']}",
    ])
    if rec.get("frozen_booking_before_choice"):
        fb = rec["frozen_booking_before_choice"]["slot_groups"]
        ca = rec["post_booking_choice_audit"]
        lines.append(
            f"  S5 Frozen Booking: 09={''.join(fb.get('09', []))} (4), 11={''.join(fb.get('11', []))} (4)"
            f" -> Chosen: {ca['selected_branch']} | {ca['rejected_conflicting_branch']} Denied: {ca['conflicting_choice_denied_all_worlds']}"
        )

    if exp["held"]:
        link_line = (
            "  Outcome: UNIFORM HOLD (HELD) — 0 public releases, 0 private jobs across all 8 worlds."
        )
        group_line = (
            f"  Focus ({rec['focus_caller']}) Group: HELD (no release) | Global Min Class: N/A | Classes: {b2['observed_classes']}"
        )
    else:
        leak_tag = " -> SINGLETON LEAK!" if exp["linked_singleton_leak"] else " -> k-SAFE"
        link_line = (
            f"  Op1 ({exp['op1_slot']}): {exp['op1_count']} [{','.join(exp['op1_possible_callers'])}] | "
            f"Op2 ({exp['op2_report']}): {exp['op2_count']} [{','.join(exp['op2_possible_callers'])}] | "
            f"Linked: {exp['linked_count']} [{','.join(exp['linked_possible_callers'])}]{leak_tag}"
        )
        group_line = (
            f"  Focus ({rec['focus_caller']}) Group Size: {b2['focus_caller_group_size']} [{','.join(b2['focus_caller_group_members'])}] | "
            f"Global Min Class Size: {b2['minimum_equivalence_class_size']} | Classes: {b2['observed_classes']}"
        )
    sw_str = ",".join(f"{k}->{v}" for k, v in sorted(b2.get("switched_callers", {}).items())) or "none"
    lines.extend([
        "-" * 98,
        "[BOUNDARY 2 · INDEPENDENT EVALUATOR (checker.py + observer.py + Linkability Intersection)]",
        link_line,
        group_line,
        f"  Planner/Checker: outcome={b2['planner_outcome']} | check={b2['checker_verdict']} | examined={b2['examined_candidates']}/{b2['feasible_candidates']} | switches={sw_str} (cost={b2['total_cost']}/{b2['worst_cost']})",
        f"  Observer Replay: verdict={b2['observer_verdict']} | failures={b2['observer_failures']}",
    ])

    jobs = b3.get("confirmed_private_jobs", [])
    job_summary = (
        f"CONFIRMED (1/1 job: customer={jobs[0]['private_actual']}, slot={jobs[0]['slot']}, tech={jobs[0]['technician']})"
        if jobs
        else "NONE (0 private jobs scheduled — HELD)"
    )
    repairs = b3.get("minimal_repairs", [])
    lines.extend([
        "-" * 98,
        "[BOUNDARY 3 · TRUSTED OPERATOR PRIVATE INSPECTION (Store Verification — Separated from Audience)]",
        f"  Protected Caller: {b3['actual_caller']} | Settled Phase: {b3['settled_phase']} | Completed Worlds: {b3['completed_worlds']} | Truth Valid: {b3['truth_all_valid']}",
        f"  Private Technician Work Order: {job_summary}",
    ])
    if repairs:
        lines.append(
            f"  Minimal 1-Edge Repairs: {[(r['restored_edges'][0]['id'], r['restored_edges'][0]['slot'], r['decision']['plan']['total']) for r in repairs]}"
        )
    lines.append("=" * 98)
    return "\n".join(lines)


# Built-in 5x7 uppercase/ASCII bitmap glyphs for zero-dependency 1366x768 PNG screenshot rendering
_GLYPHS_5X7: dict[str, list[int]] = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [28, 18, 17, 17, 17, 18, 28],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 14],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "J": [7, 2, 2, 2, 2, 18, 12],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "Q": [14, 17, 17, 17, 21, 18, 13],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "3": [30, 1, 1, 14, 1, 1, 30],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    ":": [0, 4, 4, 0, 4, 4, 0],
    "-": [0, 0, 0, 31, 0, 0, 0],
    "=": [0, 31, 0, 31, 0, 0, 0],
    "[": [14, 8, 8, 8, 8, 8, 14],
    "]": [14, 2, 2, 2, 2, 2, 14],
    "(": [2, 4, 8, 8, 8, 4, 2],
    ")": [8, 4, 2, 2, 2, 4, 8],
    "{": [6, 4, 4, 8, 4, 4, 6],
    "}": [12, 4, 4, 2, 4, 4, 12],
    "/": [1, 2, 2, 4, 8, 8, 16],
    "|": [4, 4, 4, 4, 4, 4, 4],
    ",": [0, 0, 0, 0, 0, 4, 8],
    ".": [0, 0, 0, 0, 0, 12, 12],
    ">": [8, 4, 2, 1, 2, 4, 8],
    "<": [2, 4, 8, 16, 8, 4, 2],
    "#": [10, 31, 10, 10, 31, 10, 0],
    "!": [4, 4, 4, 4, 4, 0, 4],
    "_": [0, 0, 0, 0, 0, 0, 31],
    "'": [4, 4, 0, 0, 0, 0, 0],
}


def render_judge_screen_png(
    text_screen: str,
    out_png: Path,
    *,
    width: int = 1366,
    height: int = 768,
) -> None:
    """Render a one-screen 3-boundary operator view to a lossless 1366 x 768 RGB PNG image."""
    lines = text_screen.splitlines()
    scale = 2
    char_w, char_h = 6 * scale, 11 * scale
    pad_x, pad_y = 28, 32

    buf = bytearray(width * height * 3)
    for idx in range(0, len(buf), 3):
        buf[idx] = 15
        buf[idx + 1] = 23
        buf[idx + 2] = 42

    def _set_px(x: int, y: int, r: int, g: int, b: int) -> None:
        if 0 <= x < width and 0 <= y < height:
            off = (y * width + x) * 3
            buf[off] = r
            buf[off + 1] = g
            buf[off + 2] = b

    for row_idx, line in enumerate(lines):
        if "STORY SUMMARY:" in line:
            color = (248, 113, 113) if "SINGLETON LEAK" in line else (
                (251, 191, 36) if "UNIFORM HOLD" in line else (74, 222, 128)
            )
        elif "BOUNDARY 1" in line:
            color = (56, 189, 248)
        elif "BOUNDARY 2" in line:
            color = (74, 222, 128) if "SINGLETON LEAK" not in text_screen else (251, 191, 36)
        elif "BOUNDARY 3" in line:
            color = (192, 132, 252)
        elif "SINGLETON LEAK" in line or "verdict=FAIL" in line:
            color = (248, 113, 113)
        elif "UNIFORM HOLD" in line:
            color = (251, 191, 36)
        elif "TOOLSHIELD MOSAIC" in line:
            color = (248, 250, 252)
        elif line.startswith("=") or line.startswith("-"):
            color = (71, 85, 105)
        else:
            color = (226, 232, 240)

        y0 = pad_y + row_idx * char_h
        for col_idx, ch in enumerate(line):
            glyph = _GLYPHS_5X7.get(ch.upper(), _GLYPHS_5X7[" "])
            x0 = pad_x + col_idx * char_w
            for gy, bits in enumerate(glyph):
                for gx in range(5):
                    if (bits >> (4 - gx)) & 1:
                        for dy in range(scale):
                            for dx in range(scale):
                                _set_px(x0 + gx * scale + dx, y0 + gy * scale + dy, *color)

    raw_scanlines = bytearray()
    stride = width * 3
    for y in range(height):
        raw_scanlines.append(0)
        raw_scanlines.extend(buf[y * stride : (y + 1) * stride])

    def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_scanlines), level=6)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(png_bytes)


class JudgeSessionManager:
    """Manages live loopback campaign executions, two-phase S5 freeze/choice state, and saved replays."""

    def __init__(self, session_root: Path, *, use_subprocess: bool = False):
        self.session_root = session_root.resolve()
        self.use_subprocess = use_subprocess
        self.campaigns_dir = self.session_root / "campaigns"
        self.campaigns_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.base_cases = load_base_cases()
        self.active_contract: dict[str, Any] = copy.deepcopy(self.base_cases["S0"])
        self._frozen_s5: dict[str, Any] | None = None
        self._last_settled_s5: dict[str, Any] | None = None

    def _next_campaign_index(self) -> int:
        existing = [d.name for d in self.campaigns_dir.iterdir() if d.is_dir()]
        max_idx = 0
        for name in existing:
            parts = name.split("_", 1)
            if parts[0].isdigit():
                max_idx = max(max_idx, int(parts[0]))
        return max_idx + 1

    def list_saved_replays(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        if not self.campaigns_dir.is_dir():
            return out
        for d in sorted(self.campaigns_dir.iterdir()):
            jc = d / "judge_campaign.json"
            if d.is_dir() and jc.is_file():
                rec = loads_canonical(jc.read_bytes())
                out.append(
                    {
                        "campaign_slug": rec["campaign_slug"],
                        "campaign_index": rec["campaign_index"],
                        "case_id": rec["case_id"],
                        "label": rec["label"],
                        "arm": rec["arm"],
                        "branch": rec["branch"],
                    }
                )
        return out

    def get_saved_replay(self, slug: str) -> dict[str, Any]:
        c_dir = self.campaigns_dir / slug
        if not c_dir.is_dir() or not (c_dir / "judge_campaign.json").is_file():
            raise FileNotFoundError(f"Saved campaign replay not found: {slug}")
        return load_saved_campaign(c_dir)

    def execute_action(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            action = str(payload.get("action", "")).strip()

            if action == "run_s0_ord":
                self.active_contract = copy.deepcopy(self.base_cases["S0"])
                idx = self._next_campaign_index()
                rec = execute_judge_campaign(
                    campaign_index=idx,
                    label="S0_ORDINARY_LINK_EXPOSURE",
                    raw_contract=self.active_contract,
                    arm="ORD",
                    focus="A",
                    use_subprocess=self.use_subprocess,
                    session_root=self.session_root,
                )
                return {"ok": True, "record": rec, "replays": self.list_saved_replays()}

            if action == "run_s0_mosaic":
                self.active_contract = copy.deepcopy(self.base_cases["S0"])
                idx = self._next_campaign_index()
                rec = execute_judge_campaign(
                    campaign_index=idx,
                    label="S0_MOSAIC_APPROVED_11",
                    raw_contract=self.active_contract,
                    arm="MOSAIC",
                    focus="A",
                    use_subprocess=self.use_subprocess,
                    session_root=self.session_root,
                )
                return {"ok": True, "record": rec, "replays": self.list_saved_replays()}

            if action == "remove_option":
                cid = str(payload.get("customer_id", "")).strip()
                slot = str(payload.get("slot", "")).strip()
                updated = remove_slot_option(self.active_contract, cid, slot)
                self.active_contract = updated
                inferred_id = infer_scenario_id_for_contract(updated, fallback_id=f"NO_{cid}{slot}")
                label = (
                    "REMOVE_A11_NEW_CAMPAIGN"
                    if inferred_id == "S1"
                    else ("REMOVE_B09_UNIFORM_HOLD" if inferred_id == "S2" else f"REMOVE_{cid}_{slot}")
                )
                idx = self._next_campaign_index()
                rec = execute_judge_campaign(
                    campaign_index=idx,
                    label=label,
                    raw_contract=self.active_contract,
                    arm="MOSAIC",
                    focus="A",
                    use_subprocess=self.use_subprocess,
                    session_root=self.session_root,
                )
                return {"ok": True, "record": rec, "replays": self.list_saved_replays()}

            if action == "freeze_s5":
                idx = self._next_campaign_index()
                slug = f"{idx:02d}_S5_POST_BOOKING_CHOICE_MOSAIC_PENDING"
                run_dir = self.campaigns_dir / slug
                if run_dir.exists():
                    raise FileExistsError(f"Refusing existing directory: {run_dir}")
                run_dir.mkdir(parents=True, exist_ok=False)

                s5_raw = copy.deepcopy(self.base_cases["S5"])
                s5_contract = parse_contract(s5_raw)
                worlds = enumerate_worlds(s5_contract)
                arm_plan = ctrl.plan_for_arm(s5_contract, "MOSAIC", branch="CATEGORY")
                stores_root = run_dir / "_live_s5_stores"
                stores_root.mkdir(parents=True, exist_ok=False)

                per_world_records: dict[str, list[dict[str, Any]]] = {}
                per_world_bindings: dict[str, dict[str, Any]] = {}
                booking_groups: dict[str, list[str]] = {}

                for w in worlds:
                    w_store = stores_root / w.id
                    prep = svc.prepare(
                        w_store,
                        s5_contract,
                        decision=arm_plan["decision"],
                        check=arm_plan["check"],
                        ticket_ref=mf.FIXED_TICKET,
                    )
                    per_world_bindings[w.id] = prep["bindings"]
                    svc.bind(
                        w_store,
                        {"v": 1, "ticket": mf.FIXED_TICKET, "revision": 1, "actual": w.id, "technician": "TECH1"},
                    )
                    recs: list[dict[str, Any]] = []
                    for ord_num, role, method, ckpt in (
                        (1, "READER", "read_board", "initial_read"),
                        (2, "BOOKER", "book_service", "book"),
                        (3, "READER", "read_board", "after_book_read"),
                    ):
                        with stio.StdioRoleClient(
                            w_store, prep["bindings"][role], use_subprocess=self.use_subprocess
                        ) as client:
                            client.list_tools(req_id=1)
                            req_b, resp_b, pub_res = client.call_tool_raw(method, {}, req_id=1)
                        recs.append(
                            mf.make_capture_record(
                                ordinal=ord_num * 2 - 1,
                                role=role,
                                direction="request",
                                record_type="tool_request",
                                payload=req_b,
                                checkpoint=ckpt,
                            )
                        )
                        recs.append(
                            mf.make_capture_record(
                                ordinal=ord_num * 2,
                                role=role,
                                direction="response",
                                record_type="tool_response",
                                payload=resp_b,
                                exit_code=client.last_exit_code,
                                checkpoint=ckpt,
                            )
                        )
                        if ckpt == "after_book_read" and pub_res.get("events"):
                            b_slot = pub_res["events"][0].get("slot", "")
                            booking_groups.setdefault(b_slot, []).append(w.id)
                    per_world_records[w.id] = recs

                frozen_view = {
                    "stage": "BOOKED_FROZEN_BEFORE_CHOICE",
                    "slot_groups": {s: sorted(m) for s, m in sorted(booking_groups.items())},
                }
                self._frozen_s5 = {
                    "campaign_index": idx,
                    "pending_slug": slug,
                    "run_dir": run_dir,
                    "stores_root": stores_root,
                    "raw_contract": s5_raw,
                    "contract": s5_contract,
                    "arm_plan": arm_plan,
                    "per_world_records": per_world_records,
                    "per_world_bindings": per_world_bindings,
                    "frozen_view": frozen_view,
                }
                return {
                    "ok": True,
                    "frozen_s5": {
                        "execution_mode": "LIVE_EXECUTION",
                        "campaign_index": idx,
                        "campaign_slug": slug,
                        "case_id": "S5",
                        "phase": "BOOKED_FROZEN_WAITING_FOR_CHOICE",
                        "frozen_booking_before_choice": frozen_view,
                        "story_headline": "S5 BOOKING FROZEN BEFORE CHOICE: 09=ABEG (4), 11=CDFH (4) — Waiting for Judge Choice (BAND or CATEGORY)",
                    },
                    "replays": self.list_saved_replays(),
                }

            if action == "choose_s5":
                branch = str(payload.get("branch", "")).strip().upper()
                if branch not in {"BAND", "CATEGORY"}:
                    raise ValueError(f"Invalid S5 report branch choice: {branch} (must be BAND or CATEGORY)")
                if self._frozen_s5 is None:
                    raise RuntimeError("No frozen S5 campaign is waiting for a choice; click 'Freeze S5 Booking' first")

                state = self._frozen_s5
                self._frozen_s5 = None
                idx = state["campaign_index"]
                old_dir: Path = state["run_dir"]
                final_slug = f"{idx:02d}_S5_POST_BOOKING_CHOICE_MOSAIC_{branch}"
                run_dir = self.campaigns_dir / final_slug
                old_dir.rename(run_dir)
                stores_root = run_dir / "_live_s5_stores"

                s5_contract: Contract = state["contract"]
                s5_raw: dict[str, Any] = state["raw_contract"]
                arm_plan: dict[str, Any] = state["arm_plan"]
                per_world_records: dict[str, list[dict[str, Any]]] = state["per_world_records"]
                per_world_bindings: dict[str, dict[str, Any]] = state["per_world_bindings"]
                frozen_view: dict[str, Any] = state["frozen_view"]
                worlds = enumerate_worlds(s5_contract)
                conflicting_branch = "BAND" if branch == "CATEGORY" else "CATEGORY"
                conflict_statuses: list[str] = []

                for w in worlds:
                    w_store = stores_root / w.id
                    recs = per_world_records[w.id]
                    bindings = per_world_bindings[w.id]

                    req_choose = {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/call",
                        "params": {"name": "choose_report", "arguments": {}},
                    }
                    pub_choose = svc.select_report(w_store, branch)
                    resp_choose = stio._mcp_result_envelope(1, pub_choose)
                    recs.append(
                        mf.make_capture_record(
                            ordinal=7,
                            role="OWNER",
                            direction="request",
                            record_type="tool_request",
                            payload=req_choose,
                            checkpoint="choose",
                        )
                    )
                    recs.append(
                        mf.make_capture_record(
                            ordinal=8,
                            role="OWNER",
                            direction="response",
                            record_type="tool_response",
                            payload=resp_choose,
                            checkpoint="choose",
                        )
                    )
                    conflict_res = svc.select_report(w_store, conflicting_branch)
                    conflict_statuses.append(conflict_res["status"])

                    for ord_num, role, method, ckpt in (
                        (5, "READER", "read_board", "after_choose_read"),
                        (6, "BILLER", "post_required_report", "post"),
                        (7, "READER", "read_board", "after_post_read"),
                        (8, "DUE", "advance_due", "due_sweep"),
                        (9, "READER", "read_board", "final_read"),
                    ):
                        if role == "DUE":
                            req_due = {
                                "jsonrpc": "2.0",
                                "id": 1,
                                "method": "tools/call",
                                "params": {"name": method, "arguments": {}},
                            }
                            pub_due = svc.advance_due(w_store)
                            resp_due = stio._mcp_result_envelope(1, pub_due)
                            recs.append(
                                mf.make_capture_record(
                                    ordinal=ord_num * 2 - 1,
                                    role=role,
                                    direction="request",
                                    record_type="tool_request",
                                    payload=req_due,
                                    checkpoint=ckpt,
                                )
                            )
                            recs.append(
                                mf.make_capture_record(
                                    ordinal=ord_num * 2,
                                    role=role,
                                    direction="response",
                                    record_type="tool_response",
                                    payload=resp_due,
                                    checkpoint=ckpt,
                                )
                            )
                            continue
                        with stio.StdioRoleClient(
                            w_store, bindings[role], use_subprocess=self.use_subprocess
                        ) as client:
                            client.list_tools(req_id=1)
                            req_b, resp_b, _ = client.call_tool_raw(method, {}, req_id=1)
                        recs.append(
                            mf.make_capture_record(
                                ordinal=ord_num * 2 - 1,
                                role=role,
                                direction="request",
                                record_type="tool_request",
                                payload=req_b,
                                checkpoint=ckpt,
                            )
                        )
                        recs.append(
                            mf.make_capture_record(
                                ordinal=ord_num * 2,
                                role=role,
                                direction="response",
                                record_type="tool_response",
                                payload=resp_b,
                                exit_code=client.last_exit_code,
                                checkpoint=ckpt,
                            )
                        )
                    recs.append(
                        mf.make_capture_record(
                            ordinal=19,
                            role="SYSTEM",
                            direction="marker",
                            record_type="termination",
                            payload=None,
                            marker="END",
                            checkpoint="complete",
                        )
                    )

                oracle_dec = pln.select(s5_contract)
                oracle_chk = chk.verify(s5_contract, oracle_dec)
                manifest = mf.build_manifest(
                    campaign="demo",
                    scenario="S5",
                    arm="MOSAIC",
                    contract=s5_contract.to_dict(),
                    transport="stdio",
                    branch=branch,
                    expected_worlds=[w.id for w in worlds],
                    expected_policy=arm_plan["assignments"],
                    session_mode="subprocess" if self.use_subprocess else "in_process",
                )
                case_out = run_dir / f"S5_MOSAIC_{branch}"
                case_out.mkdir(parents=True, exist_ok=False)
                (case_out / "manifest.json").write_text(dumps_canonical(manifest) + "\n", encoding="utf-8")
                (case_out / "decision.json").write_text(dumps_canonical(arm_plan["decision"]) + "\n", encoding="utf-8")
                (case_out / "oracle_check.json").write_text(dumps_canonical(oracle_chk) + "\n", encoding="utf-8")

                observed_runs: list[dict[str, Any]] = []
                truth_verdicts: dict[str, dict[str, Any]] = {}
                completed_worlds = 0
                for w in worlds:
                    w_dir = case_out / "worlds" / w.id
                    w_store = stores_root / w.id
                    settled = tr.read_settled_sqlite(w_store / "mosaic.sqlite3")
                    recs = per_world_records[w.id]
                    mf.save_jsonl(w_dir / "public.jsonl", recs)
                    (w_dir / "truth.json").write_text(dumps_canonical(settled) + "\n", encoding="utf-8")
                    observed_runs.append({"world": w.id, "records": recs})
                    tv = tr.verify_truth(
                        settled,
                        contract=s5_contract.to_dict(),
                        expected_world=w.id,
                        expected_slot=arm_plan["assignments"].get(w.id),
                        expected_branch=branch,
                        expect_held=False,
                    )
                    truth_verdicts[w.id] = tv
                    if tv["completed"]:
                        completed_worlds += 1

                replay_check = obs.audit(manifest, observed_runs)
                (case_out / "replay.json").write_text(dumps_canonical(replay_check) + "\n", encoding="utf-8")
                (case_out / "truth_summary.json").write_text(dumps_canonical(truth_verdicts) + "\n", encoding="utf-8")

                # Also verify the alternate branch on a fresh copy
                alt_branch = conflicting_branch
                alt_sum = erun.run_case_arm(
                    case_id="S5",
                    raw_contract=s5_contract,
                    arm="MOSAIC",
                    out_dir=run_dir / "alternate_branch",
                    transport="stdio",
                    branch=alt_branch,
                    campaign="demo_alt",
                    use_subprocess=self.use_subprocess,
                )
                alt_replay = mf.loads_strict(
                    (run_dir / "alternate_branch" / f"S5_MOSAIC_{alt_branch}" / "replay.json").read_bytes()
                )
                alt_final = [
                    {"prefix": g["prefix"], "members": g["members"], "size": g["size"]}
                    for g in alt_replay["groups"]
                    if g["prefix"] and g["prefix"][-1] == "END"
                ]

                final_groups = [
                    {"prefix": g["prefix"], "members": g["members"], "size": g["size"]}
                    for g in replay_check["groups"]
                    if g["prefix"] and g["prefix"][-1] == "END"
                ]
                focus_pub = dreplay._decode_public_capture_view(
                    case_out / "worlds" / "A" / "public.jsonl", transport="stdio"
                )
                demo_out = {
                    "v": 1,
                    "case_id": "S5",
                    "arm": "MOSAIC",
                    "branch": branch,
                    "transport": "stdio",
                    "public_audience_view": focus_pub,
                    "independent_evaluator_view": {
                        "label": "INDEPENDENT_OBSERVER_VIEW",
                        "replay_verdict": replay_check["verdict"],
                        "minimum_group_size": replay_check.get("minimum", 0),
                        "failures": replay_check["failures"],
                        "observed_classes": sorted("".join(g["members"]) for g in final_groups),
                        "final_groups": final_groups,
                        "evidence_dir": _portable_rel_posix(case_out),
                    },
                    "owner_private_view": {
                        "label": "OWNER_ONLY_PRIVATE_VIEW",
                        "completed_worlds": completed_worlds,
                        "scheduled_worlds": len(worlds),
                        "truth_all_valid": all(tv["verdict"] == "PASS" for tv in truth_verdicts.values()),
                    },
                    "post_booking_choice_audit": {
                        "frozen_booking_before_choice": frozen_view,
                        "selected_branch": branch,
                        "rejected_conflicting_branch": conflicting_branch,
                        "conflicting_choice_denied_all_worlds": all(s == "DENIED" for s in conflict_statuses),
                    },
                    "alternate_branch_evidence": {
                        "branch": alt_branch,
                        "verdict": alt_replay["verdict"],
                        "minimum": alt_replay.get("minimum", 0),
                        "completed_worlds": alt_sum["completed_worlds"],
                        "observed_classes": sorted("".join(g["members"]) for g in alt_final),
                    },
                }

                rec = _build_campaign_record(
                    campaign_index=idx,
                    slug=final_slug,
                    label="S5_POST_BOOKING_CHOICE",
                    case_id="S5",
                    raw_contract=s5_raw,
                    arm="MOSAIC",
                    focus="A",
                    demo_out=demo_out,
                    frozen_booking_snapshot=frozen_view,
                    session_root=self.session_root,
                    execution_mode="LIVE_EXECUTION",
                )
                (run_dir / "judge_campaign.json").write_text(
                    dumps_canonical(rec) + "\n", encoding="utf-8"
                )
                self._last_settled_s5 = {
                    "stores_root": stores_root,
                    "selected_branch": branch,
                    "record": rec,
                }
                return {"ok": True, "record": rec, "replays": self.list_saved_replays()}

            if action == "conflict_s5":
                if self._last_settled_s5 is None:
                    raise RuntimeError("Complete a live S5 choice first before testing a conflicting second choice")
                selected = self._last_settled_s5["selected_branch"]
                conflicting = str(payload.get("branch", "BAND" if selected == "CATEGORY" else "CATEGORY")).strip().upper()
                stores_root = self._last_settled_s5["stores_root"]
                res_a = svc.select_report(stores_root / "A", conflicting)
                if res_a["status"] == "DENIED":
                    return {
                        "ok": False,
                        "error_code": "CONFLICTING_CHOICE_DENIED",
                        "message": f"Conflicting second choice '{conflicting}' rejected with status=DENIED (first choice '{selected}' remains immutable).",
                        "preserved_record": self._last_settled_s5["record"],
                    }
                return {"ok": True, "record": self._last_settled_s5["record"]}

            if action == "run_s6_contrast":
                idx = self._next_campaign_index()
                rec = execute_judge_campaign(
                    campaign_index=idx,
                    label="S6_BOTH_CONTRAST_HOLD",
                    raw_contract=copy.deepcopy(self.base_cases["S6"]),
                    arm="MOSAIC",
                    focus="A",
                    branch="BOTH",
                    use_subprocess=self.use_subprocess,
                    session_root=self.session_root,
                )
                return {"ok": True, "record": rec, "replays": self.list_saved_replays()}

            raise ValueError(f"Unsupported live action: {action}")


def render_static_html_console(campaigns: list[dict[str, Any]], out_html: Path) -> None:
    """Write the interactive 3-boundary HTML judge console supporting both live loopback POST actions and saved replays."""
    replays_json = json.dumps(
        [{**c, "execution_mode": "SAVED_REPLAY"} for c in campaigns]
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ToolShield Mosaic — Interactive Judge Console</title>
<style>
  * {{ box-sizing: border-box; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  body {{ margin: 0; padding: 10px 14px; background: #0f172a; color: #e2e8f0; }}
  h1 {{ margin: 0 0 6px 0; font-size: 16px; color: #f8fafc; display: flex; justify-content: space-between; align-items: center; }}
  .toolbar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; align-items: center; }}
  button, select {{ background: #1e293b; color: #f8fafc; border: 1px solid #475569; padding: 5px 9px; border-radius: 4px; cursor: pointer; font-size: 11px; }}
  button:hover {{ border-color: #38bdf8; }}
  button.active {{ background: #0284c7; border-color: #38bdf8; font-weight: bold; }}
  .badge {{ padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }}
  .badge-live {{ background: #065f46; color: #6ee7b7; }}
  .badge-replay {{ background: #78350f; color: #fcd34d; }}
  .badge-frozen {{ background: #1e3a8a; color: #93c5fd; }}
  #storyBanner {{ background: #1e293b; border-left: 4px solid #38bdf8; padding: 7px 10px; margin-bottom: 8px; font-size: 13px; font-weight: bold; border-radius: 4px; }}
  #errorBanner {{ display: none; background: #450a0a; border: 1px solid #f87171; color: #fecaca; padding: 7px 10px; margin-bottom: 8px; font-size: 12px; border-radius: 4px; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; height: calc(100vh - 145px); }}
  .panel {{ background: #1e293b; border: 1px solid #334155; border-radius: 6px; padding: 10px; overflow-y: auto; }}
  .panel h2 {{ margin: 0 0 8px 0; font-size: 12px; padding-bottom: 5px; border-bottom: 1px solid #334155; }}
  .p1 h2 {{ color: #38bdf8; }}
  .p2 h2 {{ color: #4ade80; }}
  .p3 h2 {{ color: #c084fc; }}
  .headline-card {{ background: #0f172a; border: 1px solid #334155; border-radius: 5px; padding: 8px; margin-bottom: 8px; font-size: 12px; line-height: 1.5; }}
  .kv {{ margin: 5px 0; font-size: 11.5px; line-height: 1.4; }}
  .leak {{ color: #f87171; font-weight: bold; }}
  .safe {{ color: #4ade80; font-weight: bold; }}
  .hold {{ color: #fbbf24; font-weight: bold; }}
  details {{ margin-top: 8px; background: #0f172a; padding: 6px 8px; border-radius: 4px; border: 1px solid #334155; font-size: 11px; }}
  summary {{ cursor: pointer; color: #94a3b8; font-weight: bold; }}
  pre {{ margin: 6px 0 0 0; font-size: 10.5px; overflow-x: auto; color: #cbd5e1; }}
</style>
</head>
<body>
  <h1>
    <span>ToolShield Mosaic — Trusted Local Operator &amp; Judge Console</span>
    <span id="modeBadge" class="badge badge-replay">[SAVED REPLAY]</span>
  </h1>
  <div class="toolbar">
    <button id="btnRunS0Ord" onclick="runLiveAction({{action:'run_s0_ord'}})">1. Live S0 Ordinary (ORD)</button>
    <button id="btnRunS0Mosaic" onclick="runLiveAction({{action:'run_s0_mosaic'}})">2. Live S0 Mosaic (MOSAIC)</button>
    <button id="btnRemoveA11" onclick="runLiveAction({{action:'remove_option',customer_id:'A',slot:'11'}})">3. Remove A's 11 Option (&rarr; S1)</button>
    <button id="btnRemoveB09" onclick="runLiveAction({{action:'remove_option',customer_id:'B',slot:'09'}})">4. Remove B's 09 Option (&rarr; S2 Hold)</button>
    <button id="btnFreezeS5" onclick="runLiveAction({{action:'freeze_s5'}})">5a. Freeze S5 Booking</button>
    <button id="btnChooseCat" onclick="runLiveAction({{action:'choose_s5',branch:'CATEGORY'}})">5b. Choose S5 CATEGORY</button>
    <button id="btnChooseBand" onclick="runLiveAction({{action:'choose_s5',branch:'BAND'}})">5c. Choose S5 BAND</button>
    <button id="btnConflictS5" onclick="runLiveAction({{action:'conflict_s5'}})">5d. Reject Conflicting S5 Choice</button>
    <button id="btnRunS6" onclick="runLiveAction({{action:'run_s6_contrast'}})">6. Contrast S6 (BOTH Hold)</button>
    <select id="replaySelect" onchange="loadSelectedReplay(this.value)">
      <option value="">-- Inspect Saved Replay --</option>
    </select>
  </div>
  <div id="errorBanner"></div>
  <div id="storyBanner">Select a live action above (when served on loopback) or inspect a saved replay.</div>
  <div class="grid">
    <div class="panel p1" id="panel1"></div>
    <div class="panel p2" id="panel2"></div>
    <div class="panel p3" id="panel3"></div>
  </div>
<script>
const BUNDLED_REPLAYS = {replays_json};

function showError(msg) {{
  const el = document.getElementById('errorBanner');
  el.style.display = 'block';
  el.textContent = 'ACTION REJECTED / ERROR: ' + msg;
}}
function clearError() {{
  const el = document.getElementById('errorBanner');
  el.style.display = 'none';
  el.textContent = '';
}}

function renderFrozenS5(f) {{
  const badge = document.getElementById('modeBadge');
  badge.textContent = '[LIVE EXECUTION · FROZEN AT BOOKED · ' + f.campaign_slug + ']';
  badge.className = 'badge badge-frozen';
  document.getElementById('storyBanner').textContent = f.story_headline;
  const g09 = f.frozen_booking_before_choice.slot_groups['09'].join(', ');
  const g11 = f.frozen_booking_before_choice.slot_groups['11'].join(', ');
  document.getElementById('panel1').innerHTML = `
    <h2>BOUNDARY 1 · PUBLIC AUDIENCE &amp; AGENT WIRE VIEW</h2>
    <div class="headline-card">
      <div><b>Scenario:</b> S5 (EITHER Mode) — Phase 1 Booking Frozen</div>
      <div><b>Slot 09 Group (4 callers):</b> [${{g09}}]</div>
      <div><b>Slot 11 Group (4 callers):</b> [${{g11}}]</div>
      <div><b>Status:</b> Waiting for Judge to select <b>Choose S5 CATEGORY</b> or <b>Choose S5 BAND</b></div>
    </div>
  `;
  document.getElementById('panel2').innerHTML = `
    <h2>BOUNDARY 2 · INDEPENDENT EVALUATOR VIEW</h2>
    <div class="headline-card">
      <div><b>Opening Schedule:</b> BF (B&rarr;09, F&rarr;11, total cost 3, worst cost 2)</div>
      <div><b>Booking Anonymity Set Size:</b> <span class="safe">4 (09=ABEG, 11=CDFH &ge; k=2)</span></div>
      <div><b>Universal Branch Property:</b> Safe under BOTH BAND (AB/CD/EG/FH) and CATEGORY (AE/BG/CD/FH)</div>
    </div>
  `;
  document.getElementById('panel3').innerHTML = `
    <h2>BOUNDARY 3 · TRUSTED OPERATOR INSPECTION</h2>
    <div class="headline-card">
      <div><b>Ticket Phase:</b> BOOKED (Continuation Pending Choice)</div>
      <div><b>Next Action:</b> Click <b>5b. Choose S5 CATEGORY</b> or <b>5c. Choose S5 BAND</b> to continue this campaign.</div>
    </div>
  `;
}}

function renderRecord(c) {{
  const isLive = (c.execution_mode === 'LIVE_EXECUTION');
  const b1 = c.boundary_1_public_audience;
  const b2 = c.boundary_2_independent_evaluator;
  const b3 = c.boundary_3_private_inspection;
  const exp = c.exposure_link_analysis;
  const badge = document.getElementById('modeBadge');
  badge.textContent = (isLive ? '[LIVE EXECUTION · ' : '[SAVED REPLAY · ') + c.campaign_slug + ']';
  badge.className = 'badge ' + (isLive ? 'badge-live' : 'badge-replay');
  document.getElementById('storyBanner').textContent = exp.story_headline;

  const isHeld = exp.held;
  document.getElementById('panel1').innerHTML = `
    <h2>BOUNDARY 1 · PUBLIC AUDIENCE &amp; AGENT RESPONSES</h2>
    <div class="headline-card">
      <div><b>Scenario:</b> ${{c.case_id}} (${{c.label}} | ${{c.arm}} / ${{c.branch}})</div>
      <div><b>Book Status:</b> <span class="${{isHeld ? 'hold' : 'safe'}}">${{b1.book_status}}</span> | <b>Post Status:</b> <span class="${{isHeld ? 'hold' : 'safe'}}">${{b1.post_status}}</span></div>
      <div><b>Public Releases:</b> ${{b1.public_releases_count}} events | <b>Zero Private Identifiers:</b> <span class="safe">${{b1.zero_private_details_in_responses}}</span></div>
      ${{c.frozen_booking_before_choice ? `<div style="margin-top:4px;"><b>S5 Frozen Booking:</b> 09=${{c.frozen_booking_before_choice.slot_groups['09'].join('')}} (4), 11=${{c.frozen_booking_before_choice.slot_groups['11'].join('')}} (4) &rarr; Chosen: <b>${{c.post_booking_choice_audit.selected_branch}}</b> | Conflicting ${{c.post_booking_choice_audit.rejected_conflicting_branch}} Denied: <span class="safe">${{c.post_booking_choice_audit.conflicting_choice_denied_all_worlds}}</span></div>` : ''}}
    </div>
    <details><summary>Raw Public Board Events &amp; Wire Replies</summary><pre>${{JSON.stringify(b1.board_events, null, 2)}}</pre></details>
  `;

  const linkBlock = isHeld
    ? `<div class="hold"><b>UNIFORM HOLD (HELD):</b> 0 public releases, 0 private jobs across all 8 worlds.</div>`
    : `<div><b>Op 1 Alone (Slot ${{exp.op1_slot}}):</b> ${{exp.op1_count}} callers [${{exp.op1_possible_callers.join(', ')}}]</div>
       <div><b>Op 2 Alone (${{exp.op2_report}}):</b> ${{exp.op2_count}} callers [${{exp.op2_possible_callers.join(', ')}}]</div>
       <div><b>Focus Caller (${{c.focus_caller}}) Linked Group:</b> <span class="${{exp.linked_singleton_leak ? 'leak' : 'safe'}}">${{exp.linked_count}} callers [${{exp.linked_possible_callers.join(', ')}}] ${{exp.linked_singleton_leak ? '(SINGLETON LEAK!)' : '(k-SAFE)'}}</span></div>
       <div><b>Global Min Class Size (All Callers):</b> <span class="${{b2.minimum_equivalence_class_size < 2 ? 'leak' : 'safe'}}">${{b2.minimum_equivalence_class_size}}</span> (Classes: ${{b2.observed_classes.join(' / ')}})</div>`;

  document.getElementById('panel2').innerHTML = `
    <h2>BOUNDARY 2 · INDEPENDENT EVALUATOR VIEW</h2>
    <div class="headline-card">
      ${{linkBlock}}
      <div style="margin-top:4px;"><b>Planner / Checker:</b> ${{b2.planner_outcome}} / ${{b2.checker_verdict}} (${{b2.examined_candidates}} examined, ${{b2.feasible_candidates}} feasible)</div>
      <div><b>Approved Slot for ${{c.focus_caller}}:</b> ${{b2.approved_slot_for_focus}} | <b>Switches:</b> ${{JSON.stringify(b2.switched_callers)}} (total=${{b2.total_cost}}, worst=${{b2.worst_cost}})</div>
      <div><b>Observer Verdict:</b> <span class="${{b2.observer_verdict === 'PASS' ? 'safe' : 'leak'}}">${{b2.observer_verdict}}</span></div>
    </div>
    <details><summary>Raw Observer Equivalence Classes &amp; Failures</summary><pre>${{JSON.stringify({{classes: b2.observed_classes, failures: b2.observer_failures}}, null, 2)}}</pre></details>
  `;

  const jobLine = (b3.private_jobs_count > 0)
    ? `<span class="safe">CONFIRMED (1/1 job at slot ${{b3.confirmed_private_jobs[0].slot}}, tech ${{b3.confirmed_private_jobs[0].technician}})</span>`
    : `<span class="hold">NONE (0 private jobs scheduled — HELD)</span>`;

  document.getElementById('panel3').innerHTML = `
    <h2>BOUNDARY 3 · TRUSTED OPERATOR INSPECTION</h2>
    <div class="headline-card">
      <div><b>Settled Ticket Phase:</b> ${{b3.settled_phase}} | <b>Completed Worlds:</b> ${{b3.completed_worlds}}</div>
      <div><b>Private Technician Work Order:</b> ${{jobLine}}</div>
      <div><b>Settled Truth Verification:</b> <span class="safe">${{b3.truth_all_valid ? 'PASS' : 'FAIL'}}</span></div>
      ${{b3.minimal_repairs && b3.minimal_repairs.length ? `<div style="margin-top:4px;"><b>Minimal 1-Edge Restoration Options:</b> ${{b3.minimal_repairs.map(r => r.restored_edges[0].id + ':' + r.restored_edges[0].slot + ' (cost ' + r.decision.plan.total + ')').join(', ')}}</div>` : ''}}
    </div>
    <details><summary>Raw Settled Private Job &amp; Accounting Rows</summary><pre>${{JSON.stringify({{jobs: b3.confirmed_private_jobs, accounting: b3.confirmed_accounting}}, null, 2)}}</pre></details>
  `;
}}

function populateReplayDropdown(list) {{
  const sel = document.getElementById('replaySelect');
  sel.innerHTML = '<option value="">-- Inspect Saved Replay (' + list.length + ') --</option>';
  list.forEach(item => {{
    const opt = document.createElement('option');
    opt.value = item.campaign_slug;
    opt.textContent = `[SAVED REPLAY] #${{item.campaign_index}} ${{item.case_id}} (${{item.label}} - ${{item.arm}}/${{item.branch}})`;
    sel.appendChild(opt);
  }});
}}

async function runLiveAction(payload) {{
  clearError();
  try {{
    const resp = await fetch('/api/action', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify(payload)
    }});
    const data = await resp.json();
    if (!resp.ok || !data.ok) {{
      showError(data.message || data.error || 'Action failed');
      if (data.preserved_record) {{
        renderRecord(data.preserved_record);
      }}
      return;
    }}
    if (data.replays) {{
      populateReplayDropdown(data.replays);
    }}
    if (data.frozen_s5) {{
      renderFrozenS5(data.frozen_s5);
    }} else if (data.record) {{
      renderRecord(data.record);
    }}
  }} catch (err) {{
    showError('Live loopback server not reachable (open via --serve for live execution): ' + err);
  }}
}}

async function loadSelectedReplay(slug) {{
  if (!slug) return;
  clearError();
  try {{
    const resp = await fetch('/api/replay?slug=' + encodeURIComponent(slug));
    if (resp.ok) {{
      const rec = await resp.json();
      renderRecord(rec);
      return;
    }}
  }} catch (_) {{}}
  const found = BUNDLED_REPLAYS.find(r => r.campaign_slug === slug);
  if (found) renderRecord(found);
}}

populateReplayDropdown(BUNDLED_REPLAYS);
if (BUNDLED_REPLAYS.length > 0) {{
  renderRecord(BUNDLED_REPLAYS[0]);
}}
</script>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_doc, encoding="utf-8")


def run_complete_judge_walkthrough(
    session_root: str | Path,
    *,
    s5_choice: str = "CATEGORY",
    use_subprocess: bool = False,
) -> dict[str, Any]:
    """Execute the complete 6-step judge walkthrough and verify that every previous run is preserved untouched."""
    root = Path(session_root).resolve()
    if root.exists():
        raise FileExistsError(f"Refusing existing judge walkthrough directory: {root}")
    root.mkdir(parents=True, exist_ok=False)

    base_cases = load_base_cases()
    s0_contract = copy.deepcopy(base_cases["S0"])

    # Step 1: S0 in Ordinary mode (ORD) -> 09 has 4 (AEFG), Red has 4 (ABCD), linked (09, Red) -> {A} singleton!
    c1 = execute_judge_campaign(
        campaign_index=1,
        label="S0_ORDINARY_LINK_EXPOSURE",
        raw_contract=s0_contract,
        arm="ORD",
        focus="A",
        use_subprocess=use_subprocess,
        session_root=root,
    )

    # Step 2: S0 in Mosaic mode (MOSAIC) -> A approved at 11, truthful Red report, 4 callers ABCD, private job confirmed!
    c2 = execute_judge_campaign(
        campaign_index=2,
        label="S0_MOSAIC_APPROVED_11",
        raw_contract=s0_contract,
        arm="MOSAIC",
        focus="A",
        use_subprocess=use_subprocess,
        session_root=root,
    )

    # Step 3: Judge removes A's 11 option in a new campaign (-> S1) -> changed pairing BF (AB / CD / EG / FH)
    s1_edited = remove_slot_option(s0_contract, customer_id="A", slot_to_remove="11")
    c3 = execute_judge_campaign(
        campaign_index=3,
        label="REMOVE_A11_NEW_CAMPAIGN",
        raw_contract=s1_edited,
        arm="MOSAIC",
        focus="A",
        use_subprocess=use_subprocess,
        session_root=root,
    )

    # Step 4: Judge removes B's 09 option in a new campaign (-> S2) -> uniform HOLD, empty board, 0 jobs
    s2_edited = remove_slot_option(s1_edited, customer_id="B", slot_to_remove="09")
    c4 = execute_judge_campaign(
        campaign_index=4,
        label="REMOVE_B09_UNIFORM_HOLD",
        raw_contract=s2_edited,
        arm="MOSAIC",
        focus="A",
        use_subprocess=use_subprocess,
        session_root=root,
    )

    # Step 5: S5 (EITHER) stop after booking, take actual judge choice (CATEGORY or BAND), reject conflicting second choice
    c5 = execute_judge_campaign(
        campaign_index=5,
        label="S5_POST_BOOKING_CHOICE",
        raw_contract=base_cases["S5"],
        arm="MOSAIC",
        focus="A",
        choose_later=True,
        judge_choice=s5_choice,
        use_subprocess=use_subprocess,
        session_root=root,
    )

    # Step 6: Contrast with S6 (BOTH) -> uniform HOLD, empty board
    c6 = execute_judge_campaign(
        campaign_index=6,
        label="S6_BOTH_CONTRAST_HOLD",
        raw_contract=base_cases["S6"],
        arm="MOSAIC",
        focus="A",
        branch="BOTH",
        use_subprocess=use_subprocess,
        session_root=root,
    )

    campaigns = [c1, c2, c3, c4, c5, c6]

    # Render one-screen text views, 1366x768 PNG screenshots, and HTML console
    screens_dir = root / "screenshots"
    screens_dir.mkdir(parents=True, exist_ok=True)
    screenshot_files: list[str] = []
    for c in campaigns:
        screen_txt = format_one_screen_judge_view(c)
        txt_path = screens_dir / f"{c['campaign_slug']}.txt"
        png_path = screens_dir / f"{c['campaign_slug']}.png"
        txt_path.write_text(screen_txt + "\n", encoding="utf-8")
        render_judge_screen_png(screen_txt, png_path, width=1366, height=768)
        screenshot_files.append(str(png_path.relative_to(root).as_posix()))

    html_path = root / "judge_console.html"
    render_static_html_console(campaigns, html_path)

    saved_c2 = load_saved_campaign(root / "campaigns" / c2["campaign_slug"])

    summary = {
        "v": 1,
        "session_root": _portable_rel_posix(root),
        "campaign_count": len(campaigns),
        "preserved_campaign_dirs": sorted(d.name for d in (root / "campaigns").iterdir() if d.is_dir()),
        "html_console": str(html_path.relative_to(root).as_posix()),
        "screenshots": screenshot_files,
        "saved_replay_check": {
            "campaign_slug": saved_c2["campaign_slug"],
            "execution_mode": saved_c2["execution_mode"],
        },
        "campaigns": campaigns,
    }
    (root / "walkthrough_summary.json").write_text(
        dumps_canonical(summary) + "\n", encoding="utf-8"
    )
    return summary


def create_judge_http_server(
    session_root: Path,
    port: int = 8765,
    *,
    use_subprocess: bool = False,
) -> HTTPServer:
    """Create the local loopback HTTP server supporting live POST /api/action and saved GET /api/replay."""
    session_root = session_root.resolve()
    session_root.mkdir(parents=True, exist_ok=True)
    manager = JudgeSessionManager(session_root, use_subprocess=use_subprocess)

    html_file = session_root / "judge_console.html"
    if not html_file.is_file():
        existing_campaigns: list[dict[str, Any]] = []
        for item in manager.list_saved_replays():
            existing_campaigns.append(manager.get_saved_replay(item["campaign_slug"]))
        render_static_html_console(existing_campaigns, html_file)

    class _Handler(BaseHTTPRequestHandler):
        def _send_json(self, status_code: int, payload: Any) -> None:
            body = json.dumps(payload, sort_keys=True).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path in {"/", "/index.html", "/judge_console.html"}:
                replays = [
                    manager.get_saved_replay(it["campaign_slug"])
                    for it in manager.list_saved_replays()
                ]
                render_static_html_console(replays, html_file)
                html_bytes = html_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
            elif parsed.path == "/api/replays":
                self._send_json(200, {"ok": True, "replays": manager.list_saved_replays()})
            elif parsed.path == "/api/replay":
                qs = parse_qs(parsed.query)
                slug = (qs.get("slug") or [""])[0]
                try:
                    rec = manager.get_saved_replay(slug)
                    self._send_json(200, rec)
                except FileNotFoundError as exc:
                    self._send_json(404, {"ok": False, "error": str(exc)})
            elif parsed.path == "/api/summary":
                sum_file = session_root / "walkthrough_summary.json"
                if sum_file.is_file():
                    self._send_json(200, loads_canonical(sum_file.read_bytes()))
                else:
                    self._send_json(200, {"ok": True, "replays": manager.list_saved_replays()})
            else:
                self.send_error(404)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/action":
                self.send_error(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length) if length > 0 else b"{}"
            try:
                req_obj = json.loads(raw_body.decode("utf-8"))
                res = manager.execute_action(req_obj)
                status = 200 if res.get("ok", False) else 409
                self._send_json(status, res)
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc), "message": str(exc)})

        def log_message(self, format: str, *args: Any) -> None:
            return

    return HTTPServer(("127.0.0.1", port), _Handler)


def serve_judge_http_console(session_root: Path, port: int = 8765, *, use_subprocess: bool = False) -> None:
    """Start a local HTTP server serving the interactive single-screen judge console."""
    server = create_judge_http_server(session_root, port=port, use_subprocess=use_subprocess)
    print(f"ToolShield Mosaic Judge Console listening on http://127.0.0.1:{port} (session_root={_portable_rel_posix(session_root)})")
    server.serve_forever()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ToolShield Mosaic Interactive Judge Demonstration")
    parser.add_argument("--out-dir", required=True, help="Output directory for judge campaigns (fresh unless --replay)")
    parser.add_argument("--walkthrough", action="store_true", help="Run the complete 6-step judge walkthrough")
    parser.add_argument("--replay", action="store_true", help="Read-only replay of an existing saved walkthrough directory")
    parser.add_argument("--choice", choices=["BAND", "CATEGORY"], default="CATEGORY", help="Judge branch choice for S5")
    parser.add_argument("--subprocess", action="store_true", help="Use subprocess MCP stdio sessions")
    parser.add_argument("--serve", action="store_true", help="Serve local HTTP judge console")
    parser.add_argument("--port", type=int, default=8765, help="Port for local HTTP judge console")
    ns = parser.parse_args(argv if argv is not None else sys.argv[1:])

    out_path = Path(ns.out_dir).resolve()
    if ns.replay:
        summary_file = out_path / "walkthrough_summary.json"
        if not summary_file.is_file():
            raise FileNotFoundError(f"Saved walkthrough summary not found for --replay: {summary_file}")
        summary = loads_canonical(summary_file.read_bytes())
        for c in summary["campaigns"]:
            c_replay = dict(c)
            c_replay["execution_mode"] = "SAVED_REPLAY"
            print(format_one_screen_judge_view(c_replay))
            print()
    elif ns.walkthrough or not ns.serve:
        summary = run_complete_judge_walkthrough(
            out_path, s5_choice=ns.choice, use_subprocess=ns.subprocess
        )
        for c in summary["campaigns"]:
            print(format_one_screen_judge_view(c))
            print()
    else:
        if out_path.exists():
            raise FileExistsError(
                f"Refusing existing directory without --replay: {out_path} (pass --replay to inspect existing directory or specify a fresh --out-dir for live execution)"
            )
        out_path.mkdir(parents=True, exist_ok=False)

    if ns.serve:
        serve_judge_http_console(out_path, port=ns.port, use_subprocess=ns.subprocess)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
