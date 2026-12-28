"""CLI entrypoint for ToolShield Mosaic (python -m toolshield.mosaic)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from toolshield.mosaic import checker as chk
from toolshield.mosaic import host as hst
from toolshield.mosaic import inspect as insp
from toolshield.mosaic import planner as pln
from toolshield.mosaic import service as svc
from toolshield.mosaic import stdio as stio
from toolshield.mosaic.contracts import (
    ContractError,
    dumps_canonical,
    enumerate_worlds,
    loads_canonical,
    parse_contract,
)
from toolshield.mosaic.store import StoreError


def main(argv: list[str] | None = None) -> int:
    args_list = argv if argv is not None else sys.argv[1:]
    parser = argparse.ArgumentParser(
        prog="toolshield.mosaic",
        description="ToolShield Mosaic: Counterfactual multi-agent confidentiality planner and service",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    # 1. plan
    p_plan = sub.add_parser("plan", help="Plan, verify, and prepare a public contract in a fresh private store")
    p_plan.add_argument("--contract", required=True, help="Path to public contract JSON file")
    p_plan.add_argument("--store", required=True, help="Path to private store directory")
    p_plan.add_argument("--ticket", default=None, help="Optional 32-hex ticket reference for deterministic replay")

    # 2. bind
    p_bind = sub.add_parser("bind", help="Bind private customer intake from stdin to a prepared store")
    p_bind.add_argument("--store", required=True, help="Path to private store directory")

    # 3. revise
    p_rev = sub.add_parser("revise", help="Revise public contract before release or suspend after release")
    p_rev.add_argument("--store", required=True, help="Path to private store directory")
    p_rev.add_argument("--contract", required=True, help="Path to revised public contract JSON file")

    # 4. choose
    p_choose = sub.add_parser("choose", help="Owner selects BAND or CATEGORY after booking in EITHER mode")
    p_choose.add_argument("--store", required=True, help="Path to private store directory")
    p_choose.add_argument("--report", required=True, choices=["BAND", "CATEGORY"], help="Report branch to select")

    # 5. advance
    p_adv = sub.add_parser("advance", help="Advance logical due barrier to settle pending obligations")
    p_adv.add_argument("--store", required=True, help="Path to private store directory")

    # 6. inspect
    p_insp = sub.add_parser("inspect", help="Owner-only inspection of store state, classes, and optional repairs")
    p_insp.add_argument("--store", required=True, help="Path to private store directory")
    p_insp.add_argument("--repair", action="store_true", help="Also compute minimal option-restoration repairs if held")

    # 7. recover
    p_rec = sub.add_parser("recover", help="Scan pending obligations on recovery, verify integrity, and settle overdue work")
    p_rec.add_argument("--store", required=True, help="Path to private store directory")

    # Internal subprocess helpers for pilot CLI and stdio MCP
    p_cli = sub.add_parser("_client_call")
    p_cli.add_argument("--store", required=True)
    p_cli.add_argument("--binding-json", required=True)

    p_stdio = sub.add_parser("_stdio_server")
    p_stdio.add_argument("--store", required=True)
    p_stdio.add_argument("--binding-json", required=True)

    ns = parser.parse_args(args_list)

    try:
        if ns.subcommand == "plan":
            raw_bytes = Path(ns.contract).read_bytes()
            contract = parse_contract(raw_bytes)
            worlds = enumerate_worlds(contract)
            prep = svc.prepare(ns.store, contract, ticket_ref=ns.ticket)
            summary = {
                "v": 1,
                "revision": contract.revision,
                "prior_size": len(worlds),
                "examined": prep["decision"]["examined"],
                "feasible": prep["decision"]["feasible"],
                "outcome": prep["decision"]["outcome"],
                "check_verdict": prep["check"]["verdict"],
                "phase": prep["phase"],
                "ticket": prep["ticket"],
            }
            if "plan" in prep["decision"]:
                summary["plan"] = prep["decision"]["plan"]
            if "reason" in prep["decision"]:
                summary["reason"] = prep["decision"]["reason"]
            print(dumps_canonical(summary))
            return 0

        if ns.subcommand == "bind":
            raw_stdin = sys.stdin.buffer.read()
            res = svc.bind(ns.store, raw_stdin)
            print(dumps_canonical(res))
            return 0

        if ns.subcommand == "revise":
            raw_bytes = Path(ns.contract).read_bytes()
            res = svc.revise(ns.store, raw_bytes)
            print(dumps_canonical(res))
            return 0

        if ns.subcommand == "choose":
            res = svc.select_report(ns.store, ns.report)
            print(dumps_canonical(res))
            return 0 if res["status"] == "OK" else 1

        if ns.subcommand == "advance":
            res = svc.advance_due(ns.store)
            print(dumps_canonical(res))
            return 0 if res["status"] in {"OK", "HELD"} else 1

        if ns.subcommand == "inspect":
            report = insp.inspect_store(ns.store)
            if ns.repair and report.get("active_scenario"):
                snap = svc.MosaicStore(ns.store).snapshot()
                active = next((s for s in snap["scenarios"] if s["active"]), None)
                if active is not None:
                    report["repairs"] = insp.find_minimal_repairs(active["contract"])
            print(dumps_canonical(report))
            return 0

        if ns.subcommand == "recover":
            res = svc.recover(ns.store)
            print(dumps_canonical(res))
            return 0 if res["status"] in {"OK", "HELD"} else 1

        if ns.subcommand == "_client_call":
            b_dict = loads_canonical(ns.binding_json)
            raw_req = sys.stdin.buffer.readline().strip()
            reply = hst.handle_pilot_wire_line(ns.store, b_dict, raw_req)
            sys.stdout.write(reply + "\n")
            sys.stdout.flush()
            return 0

        if ns.subcommand == "_stdio_server":
            b_dict = loads_canonical(ns.binding_json)
            return stio.run_stdio_server_loop(ns.store, b_dict)

    except (ContractError, svc.ServiceError, StoreError) as exc:
        err_code = getattr(exc, "code", "ERROR")
        print(dumps_canonical({"v": 1, "error": err_code, "message": str(exc)}), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
