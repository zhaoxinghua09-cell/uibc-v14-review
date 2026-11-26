#!/usr/bin/env python3
"""CI gate for UIBC. Reads policy results, not a hand-written score.

Exit codes:
  0  allow (ALLOW or ALLOW_WITH_DISCLOSURE)
  1  deny
  2  input/usage error

Examples:
  python uibc_gate.py --history HIST-ALPHA
  python uibc_gate.py --all
  python uibc_gate.py --selftest
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
POLICY = os.path.join(HERE, "risk_policy_result.json")
OUT = os.path.join(HERE, "gate_result.json")

ALLOW = {"ALLOW", "ALLOW_WITH_DISCLOSURE"}


def load_results(path=POLICY):
    data = json.load(open(path, encoding="utf-8"))
    results = data.get("results", [])
    return {r["history_id"]: r for r in results}


def evaluate(history_id, results):
    if history_id not in results:
        return {
            "history_id": history_id,
            "decision": "UNKNOWN",
            "exit_code": 2,
            "blocking_failures": [],
            "basis": "history not present in policy result",
        }
    r = results[history_id]
    allowed = r.get("decision") in ALLOW
    return {
        "history_id": history_id,
        "decision": r.get("decision"),
        "exit_code": 0 if allowed else 1,
        "blocking_failures": r.get("blocking_failures", []),
        "policy_id": r.get("policy_id"),
        "basis": "decision is from risk_policy_result.json; gate does not re-score",
    }


def run(history_ids):
    results = load_results()
    rows = [evaluate(h, results) for h in history_ids]
    exit_code = 0 if all(r["exit_code"] == 0 for r in rows) else 1
    if any(r["exit_code"] == 2 for r in rows):
        exit_code = 2
    payload = {
        "schema": "uibc-gate-result/1",
        "mode": "single" if len(rows) == 1 else "all",
        "exit_code": exit_code,
        "results": rows,
        "note": "A gate pass is not an external certification. DISCLOSURE still applies.",
    }
    json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return exit_code


def selftest():
    results = load_results()
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))

    a = evaluate("HIST-ALPHA", results)
    b = evaluate("HIST-BETA", results)
    m = evaluate("HIST-MISSING", results)
    check("alpha allows with disclosure", a["exit_code"] == 0)
    check("beta denies", b["exit_code"] == 1)
    check("beta carries blocking failures", len(b["blocking_failures"]) == 8)
    check("missing history is unknown/2", m["exit_code"] == 2)
    check("alpha has zero blocking failures", not a["blocking_failures"])
    check("gate does not invent a score", "score" not in a)

    passed = sum(1 for _, ok in checks if ok)
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"{passed}/{len(checks)}")
    return 0 if passed == len(checks) else 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--history", action="append", default=[])
    p.add_argument("--all", action="store_true")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()

    if args.selftest:
        sys.exit(selftest())
    ids = args.history
    if args.all:
        ids = sorted(load_results().keys())
    if not ids:
        p.print_help()
        sys.exit(2)
    sys.exit(run(ids))


if __name__ == "__main__":
    main()
