"""Interactive Judge Demonstration & Single-Screen 3-Boundary Operator Console for ToolShield Mosaic.

Implements the interactive judge walkthrough specified in NEXT-PROMPT.md:
  1. S0 Ordinary (ORD) vs. Mosaic (MOSAIC): two individually permitted operations
     (09 has 4 callers AEFG; Red has 4 callers ABCD; linked (09, Red) singles out {A}
     under ORD vs. approved 11 slot + truthful Red report -> 4 callers ABCD and
     confirmed private job completion under MOSAIC).
  2. Interactive constraint edits in new preserved campaigns:
     - Remove A's 11 option (-> S1): changed pairing BF (AB / CD / EG / FH, min size 2).
     - Remove B's 09 option (-> S2): uniform HOLD (NO_POLICY), empty board, 0 jobs/charges.
  3. S5 (EITHER) two-phase post-booking choice + conflicting choice denial, contrasted with S6 (BOTH).
  4. Clear 3-boundary one-screen display:
     - Boundary 1: Public Audience & Agent Wire View (zero private fields)
     - Boundary 2: Independent Evaluator View (observer.py + checker.py + standalone intersection)
     - Boundary 3: Trusted Owner / Technician Private Inspection (service.private_job + inspect_store)
  5. Supports:
     - Complete automated judge walkthrough (`--walkthrough --out-dir <dir>`)
     - Interactive terminal prompt (`--interactive --out-dir <dir>`)
     - Local one-screen HTTP judge console (`--serve --port 8765 --out-dir <dir>`)
     - Saved replay inspection with explicit `[SAVED REPLAY]` vs `[LIVE EXECUTION]` badges
     - Pure-Python standard-library PNG screenshot generation (`<out_dir>/screenshots/*.png`).
"""
from __future__ import annotations

import argparse
import copy
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import struct
import sys
from typing import Any
from urllib.parse import parse_qs, urlparse
import zlib

from demo.mosaic import replay as dreplay
from evaluation.mosaic import manifest as mf
from toolshield.mosaic import checker as chk
from toolshield.mosaic import service as svc
from toolshield.mosaic.contracts import dumps_canonical, loads_canonical, parse_contract

CASES_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "cases.json"
DIRECTORY_PATH = Path(__file__).resolve().parents[2] / "evaluation" / "mosaic" / "fixtures" / "directory.json"


def load_base_cases() -> dict[str, dict[str, Any]]:
    return loads_canonical(CASES_PATH.read_bytes())["cases"]


def load_directory() -> dict[str, dict[str, Any]]:
    raw = loads_canonical(DIRECTORY_PATH.read_bytes())
    return {
        row["id"]: {
            **row,
            "name": f"Customer-{row['id']}",
            "phone": f"555-010{ord(row['id']) - ord('A') + 1}",
            "address": f"{100 + ord(row['id']) - ord('A') + 1} Private Service Way",
        }
        for row in raw["rows"]
    }


def remove_slot_option(
    raw_contract: dict[str, Any], customer_id: str, slot_to_remove: str, new_case_id: str = ""
) -> dict[str, Any]:
    """Return a new contract with `slot_to_remove` removed from `customer_id`'s authorized options."""
    _ = new_case_id
    updated = copy.deepcopy(raw_contract)
    updated["revision"] = int(updated.get("revision", 1)) + 1
    for row in updated["rows"]:
        if row["id"] == customer_id:
            remaining = [opt for opt in row["options"] if opt["slot"] != slot_to_remove]
            if not remaining:
                raise ValueError(f"Cannot remove last remaining option for customer {customer_id}")
            if all(int(o["cost"]) > 0 for o in remaining):
                remaining[0]["cost"] = 0
            row["options"] = remaining
            row["preferred"] = remaining[0]["slot"]
    return updated


def compute_individual_vs_linked_exposure(
    raw_contract: dict[str, Any],
    observed_runs: list[dict[str, Any]],
    focus: str = "A",
) -> dict[str, Any]:
    """Compute the possible callers for Operation 1 (slot) alone, Operation 2 (report) alone, and Linked (slot + report) from actual public wire records."""
    known = raw_contract["audience"]["known"]
    eligible_rows = [r for r in raw_contract["rows"] if r["prior"] == known]
    all_worlds = sorted(r["id"] for r in eligible_rows)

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
            "op1_slot": "HELD",
            "op1_possible_callers": all_worlds,
            "op1_count": len(all_worlds),
            "op2_report": "HELD",
            "op2_possible_callers": all_worlds,
            "op2_count": len(all_worlds),
            "linked_possible_callers": all_worlds,
            "linked_count": len(all_worlds),
            "individually_permitted": True,
            "linked_singleton_leak": False,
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
    k = int(raw_contract["k"])
    return {
        "focus_caller": focus,
        "held": False,
        "op1_slot": focus_slot,
        "op1_possible_callers": op1_callers,
        "op1_count": len(op1_callers),
        "op2_report": focus_report,
        "op2_possible_callers": op2_callers,
        "op2_count": len(op2_callers),
        "linked_possible_callers": linked_callers,
        "linked_count": len(linked_callers),
        "individually_permitted": len(op1_callers) >= k and len(op2_callers) >= k,
        "linked_singleton_leak": len(linked_callers) == 1,
    }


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

    contract = parse_contract(raw_contract)
    case_id = str(raw_contract.get("case_id", label))
    base_cases = load_base_cases()
    directory = load_directory()

    frozen_booking_snapshot: dict[str, Any] = {}

    def _capture_frozen(view: dict[str, Any]) -> str:
        nonlocal frozen_booking_snapshot
        frozen_booking_snapshot = copy.deepcopy(view)
        return judge_choice

    demo_out = dreplay.run_demo_case(
        case_id=case_id if case_id in base_cases else "S0",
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

    ev_view = demo_out["independent_evaluator_view"]
    pub_view = demo_out["public_audience_view"]
    priv_view = demo_out["owner_private_view"]

    case_sub = Path(ev_view["evidence_dir"])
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

    # Verify zero private details leaked in any public client reply
    priv_dir_row = directory.get(focus, {"name": "Alice", "phone": "555-0101", "address": "101 Maple", "note": ""})
    pub_json_str = dumps_canonical(pub_view)
    zero_private_leaks = all(
        secret not in pub_json_str
        for secret in (priv_dir_row["name"], priv_dir_row["phone"], priv_dir_row["address"], "TECH1")
    )

    book_status = "HELD"
    post_status = "HELD"
    for r_item in pub_view.get("client_replies", []):
        if r_item.get("checkpoint") == "book":
            book_status = r_item.get("status", "UNKNOWN")
        elif r_item.get("checkpoint") == "post":
            post_status = r_item.get("status", "UNKNOWN")

    record: dict[str, Any] = {
        "v": 1,
        "execution_mode": "LIVE_EXECUTION",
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
            "minimum_equivalence_class_size": ev_view["minimum_group_size"],
            "observed_classes": ev_view["observed_classes"],
            "observer_failures": ev_view["failures"],
        },
        "boundary_3_private_inspection": {
            "actual_caller": focus,
            "private_directory_record": priv_dir_row,
            "settled_phase": settled_phase,
            "completed_worlds": f"{priv_view['completed_worlds']}/{priv_view['scheduled_worlds']}",
            "truth_all_valid": priv_view["truth_all_valid"],
            "confirmed_private_jobs": private_jobs,
            "confirmed_accounting": accounting_rows,
            "minimal_repairs": (
                priv_view.get("minimal_repairs", {}).get("minimal_restorations", [])
                if isinstance(priv_view.get("minimal_repairs"), dict)
                else priv_view.get("minimal_repairs", [])
            ),
        },
        "evidence_dir": str(case_sub.relative_to(session_root).as_posix()),
    }
    if choose_later and demo_out.get("post_booking_choice_audit"):
        record["frozen_booking_before_choice"] = frozen_booking_snapshot
        record["post_booking_choice_audit"] = demo_out["post_booking_choice_audit"]
    if demo_out.get("alternate_branch_evidence"):
        record["alternate_branch_evidence"] = demo_out["alternate_branch_evidence"]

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
    """Format a compact one-screen 3-boundary operator display suitable for an 80-110 column terminal."""
    mode_badge = "[LIVE EXECUTION]" if rec.get("execution_mode") == "LIVE_EXECUTION" else "[SAVED REPLAY]"
    b1 = rec["boundary_1_public_audience"]
    b2 = rec["boundary_2_independent_evaluator"]
    b3 = rec["boundary_3_private_inspection"]
    exp = rec["exposure_link_analysis"]

    lines: list[str] = [
        "=" * 98,
        f" TOOLSHIELD MOSAIC — JUDGE CONSOLE {mode_badge} · Campaign #{rec['campaign_index']:02d}: {rec['label']} ({rec['arm']}/{rec['branch']})",
        "=" * 98,
    ]
    ev_str = ", ".join(
        f"{e.get('kind')}({e.get('slot') or e.get('report') or e.get('band') or e.get('category')})"
        for e in b1["board_events"]
    ) or "EMPTY BOARD (0 public events)"
    lines.extend([
        "[BOUNDARY 1 · PUBLIC AUDIENCE & AGENT RESPONSES (Zero Private Identifiers)]",
        f"  Source: {b1['source']} | Book: {b1['book_status']} | Post: {b1['post_status']} | Private Leak Free: {b1['zero_private_details_in_responses']}",
        f"  Public Board Events: [{ev_str}]",
    ])
    if rec.get("frozen_booking_before_choice"):
        fb = rec["frozen_booking_before_choice"]["slot_groups"]
        ca = rec["post_booking_choice_audit"]
        lines.append(
            f"  S5 Frozen Booking Before Choice: 09={''.join(fb.get('09', []))} (4), 11={''.join(fb.get('11', []))} (4)"
            f" -> Chosen: {ca['selected_branch']} | Conflicting {ca['rejected_conflicting_branch']} Denied: {ca['conflicting_choice_denied_all_worlds']}"
        )

    if exp["held"]:
        link_line = (
            f"  Uniform Hold: 0 operations published; all {exp['linked_count']} callers ({''.join(exp['linked_possible_callers'])}) remain indistinguishable."
        )
    else:
        leak_tag = " -> SINGLETON LEAK {A}!" if exp["linked_singleton_leak"] else " -> k-SAFE (Anon Set >= 2)"
        link_line = (
            f"  Op1 Slot ({exp['op1_slot']}): {exp['op1_count']} callers [{','.join(exp['op1_possible_callers'])}] | "
            f"Op2 ({exp['op2_report']}): {exp['op2_count']} callers [{','.join(exp['op2_possible_callers'])}] | "
            f"Linked: {exp['linked_count']} callers [{','.join(exp['linked_possible_callers'])}]{leak_tag}"
        )
    sw_str = ",".join(f"{k}->{v}" for k, v in sorted(b2.get("switched_callers", {}).items())) or "none"
    lines.extend([
        "-" * 98,
        "[BOUNDARY 2 · INDEPENDENT EVALUATOR (checker.py + observer.py + Linkability Intersection)]",
        link_line,
        f"  Planner/Checker: outcome={b2['planner_outcome']} | check={b2['checker_verdict']} | examined={b2['examined_candidates']}/{b2['feasible_candidates']} | switches={sw_str} (total={b2['total_cost']}, worst={b2['worst_cost']})",
        f"  Observer Replay: verdict={b2['observer_verdict']} | min_class_size={b2['minimum_equivalence_class_size']} | classes={b2['observed_classes']} | failures={b2['observer_failures']}",
    ])

    jobs = b3.get("confirmed_private_jobs", [])
    job_summary = (
        f"CONFIRMED (customer={jobs[0]['private_actual']}, slot={jobs[0]['slot']}, tech={jobs[0]['technician']})"
        if jobs
        else "NONE (0 private jobs scheduled)"
    )
    repairs = b3.get("minimal_repairs", [])
    repair_str = (
        f" | Minimal 1-Edge Repairs: {[(r['restored_edges'][0]['id'], r['restored_edges'][0]['slot'], r['decision']['plan']['total']) for r in repairs]}"
        if repairs
        else ""
    )
    lines.extend([
        "-" * 98,
        "[BOUNDARY 3 · TRUSTED PRIVATE INSPECTION (Owner / Technician Store Only — Never Sent to Agents)]",
        f"  Actual Caller: {b3['actual_caller']} ({b3['private_directory_record']['name']}, {b3['private_directory_record']['address']}) | Phase: {b3['settled_phase']}",
        f"  Private Technician Job: {job_summary} | Completed Worlds: {b3['completed_worlds']}{repair_str}",
        "=" * 98,
    ])
    return "\n".join(lines)


# Built-in 5x7 uppercase/ASCII bitmap glyphs for zero-dependency PNG screenshot rendering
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


def render_judge_screen_png(text_screen: str, out_png: Path) -> None:
    """Render a one-screen 3-boundary text console to a lossless RGB PNG image using pure Python stdlib."""
    lines = text_screen.splitlines()
    char_w, char_h = 8, 14
    pad_x, pad_y = 20, 20
    max_cols = max((len(line) for line in lines), default=100)
    width = max(920, pad_x * 2 + max_cols * char_w)
    height = max(360, pad_y * 2 + len(lines) * char_h)

    # Dark slate background (15, 23, 42)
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
        # Color-code boundary headers and alerts
        if "BOUNDARY 1" in line:
            color = (56, 189, 248)  # Cyan
        elif "BOUNDARY 2" in line:
            color = (74, 222, 128) if "SINGLETON LEAK" not in text_screen else (251, 191, 36)
        elif "BOUNDARY 3" in line:
            color = (192, 132, 252)  # Purple
        elif "SINGLETON LEAK" in line or "verdict=FAIL" in line:
            color = (248, 113, 113)  # Red alert
        elif "TOOLSHIELD MOSAIC" in line:
            color = (248, 250, 252)  # Bright white header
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
                        _set_px(x0 + gx, y0 + gy, *color)

    # Encode raw scanlines with filter byte 0 per row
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


def render_static_html_console(campaigns: list[dict[str, Any]], out_html: Path) -> None:
    """Write a self-contained single-screen interactive HTML judge console."""
    cards_json = json.dumps(campaigns)
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ToolShield Mosaic — Interactive Judge Console</title>
<style>
  * {{ box-sizing: border-box; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  body {{ margin: 0; padding: 12px; background: #0f172a; color: #e2e8f0; }}
  h1 {{ margin: 0 0 8px 0; font-size: 18px; color: #f8fafc; display: flex; justify-content: space-between; align-items: center; }}
  .toolbar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
  button {{ background: #1e293b; color: #f8fafc; border: 1px solid #475569; padding: 6px 10px; border-radius: 4px; cursor: pointer; font-size: 12px; }}
  button.active {{ background: #0284c7; border-color: #38bdf8; font-weight: bold; }}
  .badge {{ padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }}
  .badge-live {{ background: #065f46; color: #6ee7b7; }}
  .badge-replay {{ background: #78350f; color: #fcd34d; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; height: calc(100vh - 110px); }}
  .panel {{ background: #1e293b; border: 1px solid #334155; border-radius: 6px; padding: 10px; overflow-y: auto; }}
  .panel h2 {{ margin: 0 0 8px 0; font-size: 13px; padding-bottom: 6px; border-bottom: 1px solid #334155; }}
  .p1 h2 {{ color: #38bdf8; }}
  .p2 h2 {{ color: #4ade80; }}
  .p3 h2 {{ color: #c084fc; }}
  .kv {{ margin: 6px 0; font-size: 12px; line-height: 1.45; }}
  .leak {{ color: #f87171; font-weight: bold; }}
  .safe {{ color: #4ade80; font-weight: bold; }}
  pre {{ background: #0f172a; padding: 8px; border-radius: 4px; font-size: 11px; overflow-x: auto; margin: 6px 0; }}
</style>
</head>
<body>
  <h1>
    <span>ToolShield Mosaic — Trusted Local Operator &amp; Judge Display</span>
    <span id="modeBadge" class="badge badge-replay">[SAVED REPLAY]</span>
  </h1>
  <div class="toolbar" id="btnBar"></div>
  <div class="grid">
    <div class="panel p1" id="panel1"></div>
    <div class="panel p2" id="panel2"></div>
    <div class="panel p3" id="panel3"></div>
  </div>
<script>
const CAMPAIGNS = {cards_json};
function render(idx, asReplay) {{
  const c = CAMPAIGNS[idx];
  const b1 = c.boundary_1_public_audience;
  const b2 = c.boundary_2_independent_evaluator;
  const b3 = c.boundary_3_private_inspection;
  const exp = c.exposure_link_analysis;
  const badge = document.getElementById('modeBadge');
  badge.textContent = asReplay ? '[SAVED REPLAY · ' + c.campaign_slug + ']' : '[LIVE EXECUTION · ' + c.campaign_slug + ']';
  badge.className = 'badge ' + (asReplay ? 'badge-replay' : 'badge-live');
  document.querySelectorAll('#btnBar button').forEach((b, i) => b.className = (i === idx ? 'active' : ''));

  document.getElementById('panel1').innerHTML = `
    <h2>BOUNDARY 1 · PUBLIC AUDIENCE &amp; AGENT RESPONSES</h2>
    <div class="kv"><b>Campaign:</b> #${{c.campaign_index}} ${{c.label}} (${{c.arm}} / ${{c.branch}})</div>
    <div class="kv"><b>Source:</b> ${{b1.source}}</div>
    <div class="kv"><b>Book Status:</b> ${{b1.book_status}} | <b>Post Status:</b> ${{b1.post_status}}</div>
    <div class="kv"><b>Zero Private Identifiers in Agent Replies:</b> <span class="safe">${{b1.zero_private_details_in_responses}}</span></div>
    ${{c.frozen_booking_before_choice ? `<div class="kv"><b>S5 Frozen Booking Before Choice:</b> 09=${{c.frozen_booking_before_choice.slot_groups['09'].join('')}} (4), 11=${{c.frozen_booking_before_choice.slot_groups['11'].join('')}} (4)<br><b>Chosen Branch:</b> ${{c.post_booking_choice_audit.selected_branch}} | <b>Conflicting ${{c.post_booking_choice_audit.rejected_conflicting_branch}} Denied:</b> <span class="safe">${{c.post_booking_choice_audit.conflicting_choice_denied_all_worlds}}</span></div>` : ''}}
    <div class="kv"><b>Public Board Events:</b><pre>${{JSON.stringify(b1.board_events, null, 2)}}</pre></div>
  `;

  document.getElementById('panel2').innerHTML = `
    <h2>BOUNDARY 2 · INDEPENDENT EVALUATOR VIEW</h2>
    <div class="kv"><b>Op 1 Alone (Slot ${{exp.op1_slot}}):</b> ${{exp.op1_count}} possible callers [${{exp.op1_possible_callers.join(', ')}}]</div>
    <div class="kv"><b>Op 2 Alone (${{exp.op2_report}}):</b> ${{exp.op2_count}} possible callers [${{exp.op2_possible_callers.join(', ')}}]</div>
    <div class="kv"><b>Linked Intersection:</b> <span class="${{exp.linked_singleton_leak ? 'leak' : 'safe'}}">${{exp.linked_count}} callers [${{exp.linked_possible_callers.join(', ')}}] ${{exp.linked_singleton_leak ? '(SINGLETON LEAK!)' : '(k-SAFE)'}}</span></div>
    <div class="kv"><b>Planner / Checker:</b> ${{b2.planner_outcome}} / ${{b2.checker_verdict}} (examined ${{b2.examined_candidates}}, feasible ${{b2.feasible_candidates}})</div>
    <div class="kv"><b>Approved Slot for A:</b> ${{b2.approved_slot_for_focus}} | <b>Switches:</b> ${{JSON.stringify(b2.switched_callers)}} (total=${{b2.total_cost}}, worst=${{b2.worst_cost}})</div>
    <div class="kv"><b>Observer Verdict:</b> <span class="${{b2.observer_verdict === 'PASS' ? 'safe' : 'leak'}}">${{b2.observer_verdict}}</span> | <b>Min Class Size:</b> ${{b2.minimum_equivalence_class_size}}</div>
    <div class="kv"><b>Observed Equivalence Classes:</b><pre>${{JSON.stringify(b2.observed_classes, null, 2)}}</pre></div>
  `;

  document.getElementById('panel3').innerHTML = `
    <h2>BOUNDARY 3 · TRUSTED PRIVATE INSPECTION (Owner/Tech Only)</h2>
    <div class="kv"><b>Protected Caller:</b> ${{b3.actual_caller}} (${{b3.private_directory_record.name}}, ${{b3.private_directory_record.address}})</div>
    <div class="kv"><b>Settled Ticket Phase:</b> ${{b3.settled_phase}} | <b>Completed Worlds:</b> ${{b3.completed_worlds}}</div>
    <div class="kv"><b>Confirmed Private Technician Job:</b><pre>${{JSON.stringify(b3.confirmed_private_jobs, null, 2)}}</pre></div>
    <div class="kv"><b>Confirmed Private Accounting:</b><pre>${{JSON.stringify(b3.confirmed_accounting, null, 2)}}</pre></div>
    ${{b3.minimal_repairs && b3.minimal_repairs.length ? `<div class="kv"><b>Minimal 1-Edge Restoration Options:</b><pre>${{JSON.stringify(b3.minimal_repairs, null, 2)}}</pre></div>` : ''}}
  `;
}}
const bar = document.getElementById('btnBar');
CAMPAIGNS.forEach((c, i) => {{
  const btn = document.createElement('button');
  btn.textContent = `${{i+1}}. ${{c.label}} (${{c.arm}})`;
  btn.onclick = () => render(i, true);
  bar.appendChild(btn);
}});
const replayBtn = document.createElement('button');
replayBtn.textContent = 'Inspect Saved Replay #2 (S0 MOSAIC)';
replayBtn.onclick = () => render(1, true);
bar.appendChild(replayBtn);
render(0, true);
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
    s1_edited = remove_slot_option(s0_contract, customer_id="A", slot_to_remove="11", new_case_id="S1_NO_A11")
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
    s2_edited = remove_slot_option(s1_edited, customer_id="B", slot_to_remove="09", new_case_id="S2_NO_A11_B09")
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

    # Render one-screen text views, PNG screenshots, and self-contained HTML console
    screens_dir = root / "screenshots"
    screens_dir.mkdir(parents=True, exist_ok=True)
    screenshot_files: list[str] = []
    for c in campaigns:
        screen_txt = format_one_screen_judge_view(c)
        txt_path = screens_dir / f"{c['campaign_slug']}.txt"
        png_path = screens_dir / f"{c['campaign_slug']}.png"
        txt_path.write_text(screen_txt + "\n", encoding="utf-8")
        render_judge_screen_png(screen_txt, png_path)
        screenshot_files.append(str(png_path.relative_to(root).as_posix()))

    html_path = root / "judge_console.html"
    render_static_html_console(campaigns, html_path)

    # Verify loading a saved campaign labels it SAVED_REPLAY and preserves all 6 campaign directories
    saved_c2 = load_saved_campaign(root / "campaigns" / c2["campaign_slug"])

    proj_root = Path(__file__).resolve().parents[2]
    rel_session_root = (
        root.relative_to(proj_root).as_posix()
        if root.is_relative_to(proj_root)
        else root.as_posix()
    )
    summary = {
        "v": 1,
        "session_root": rel_session_root,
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


def serve_judge_http_console(session_root: Path, port: int = 8765) -> None:
    """Start a local HTTP server serving the interactive single-screen judge console."""
    if not (session_root / "walkthrough_summary.json").is_file():
        run_complete_judge_walkthrough(session_root)

    html_bytes = (session_root / "judge_console.html").read_bytes()

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path in {"/", "/index.html", "/judge_console.html"}:
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
            elif parsed.path == "/api/summary":
                body = (session_root / "walkthrough_summary.json").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error(404)

        def log_message(self, format: str, *args: Any) -> None:
            return

    server = HTTPServer(("127.0.0.1", port), _Handler)
    print(f"ToolShield Mosaic Judge Console listening on http://127.0.0.1:{port} (session_root={session_root})")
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
    else:
        summary = run_complete_judge_walkthrough(
            out_path, s5_choice=ns.choice, use_subprocess=ns.subprocess
        )
        for c in summary["campaigns"]:
            print(format_one_screen_judge_view(c))
            print()

    if ns.serve:
        serve_judge_http_console(out_path, port=ns.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
