"""Small local-process driver used by the D1 crash/restart tests.

It intentionally exposes only journal operations.  There is no provider URL,
credential, network client, or dispatch command in this module.
"""

from __future__ import annotations

import argparse
import json
import os

from .kernel import DurableKernel


def _offline_trusted_verifier(_purpose, evidence) -> bool:
    """Synthetic verifier used only by local crash tests; never a production authority."""
    return evidence.get("fixture") == "offline-process" and evidence.get("verified_by") == "process-test"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("database")
    parser.add_argument("action", choices=("prepare", "admit", "recover", "audit"))
    parser.add_argument("--task")
    parser.add_argument("--owner", default="process-test")
    parser.add_argument("--crash-after-intent", action="store_true")
    parser.add_argument("--crash-after-receipt", action="store_true")
    args = parser.parse_args()
    kernel = DurableKernel(args.database, trusted_verifier=_offline_trusted_verifier)
    if args.action == "recover":
        print(json.dumps(kernel.recover_after_restart(), sort_keys=True))
        return 0
    if args.action == "audit":
        print(json.dumps(kernel.audit(), sort_keys=True))
        return 0
    if not args.task:
        parser.error("--task is required for prepare")
    intent_id = kernel.prepare_admission(args.task, owner=args.owner)
    print(json.dumps({"intent_id": intent_id}, sort_keys=True), flush=True)
    if args.crash_after_intent:
        os._exit(17)
    if args.action == "admit":
        kernel.record_provider_admission(
            args.task,
            intent_id=intent_id,
            provider_receipt_id=f"local:{args.task}",
            trusted_evidence={"fixture": "offline-process", "verified_by": "process-test"},
        )
        print(json.dumps({"admitted": True}, sort_keys=True), flush=True)
        if args.crash_after_receipt:
            os._exit(17)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

