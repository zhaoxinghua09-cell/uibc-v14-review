#!/usr/bin/env python3
"""Turn retained failures and regression comparisons into reviewable regression cases.

This does NOT promote cases into a benchmark and does NOT change any current status.
It emits a JSONL pack plus a result summary.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "history_report.json")
CASES = os.path.join(HERE, "regression_cases.jsonl")
RESULT = os.path.join(HERE, "regression_pack_result.json")


def build():
    data = json.load(open(REPORT, encoding="utf-8"))
    cases = []
    seen = set()

    def add(case):
        cid = case["case_id"]
        if cid in seen:
            return
        seen.add(cid)
        cases.append(case)

    for r in data["reports"]:
        hid = r["history_id"]
        for f in r.get("failures", []):
            add({
                "case_id": f"REG-{f['failure_id']}",
                "case_type": "REGRESSION_FROM_INCIDENT",
                "source_history": hid,
                "source_event": f["first_seen_event"],
                "source_version": f.get("first_seen_version"),
                "dimension": f.get("failure_class", "SECURITY"),
                "severity": f.get("severity", "HIGH"),
                "expected": f"no recurrence of {f['title']}",
                "failure_status_at_pack_time": f.get("status"),
                "can_change_current_status": False,
                "note": "retained failure becomes a review case; it is not erased or auto-scored",
            })

        # One guard case per changed dimension in the first REGRESSION comparison.
        regression = next((c for c in r.get("comparisons", []) if c.get("verdict") == "REGRESSION"), None)
        if regression:
            for dim in regression.get("dimensions_changed") or []:
                add({
                    "case_id": f"REG-{hid}-{regression['from']}-{regression['to']}-{dim}",
                    "case_type": "REGRESSION_GUARD",
                    "source_history": hid,
                    "source_event": None,
                    "from_version": regression["from"],
                    "to_version": regression["to"],
                    "dimension": dim,
                    "severity": "HIGH" if dim in ("SECURITY", "PERMISSION", "DEPENDENCY") else "MEDIUM",
                    "expected": f"no regression on {dim} when moving {regression['from']} -> {regression['to']}",
                    "can_change_current_status": False,
                    "note": "guard case derived from per-dimension verdict, not from an aggregate score",
                })

        # Verification must remain verifiable, not just claimed.
        for f in r.get("failures", []):
            if f.get("status") == "VERIFIED_FIXED" and f.get("verification_event"):
                add({
                    "case_id": f"REG-VERIFY-{f['failure_id']}",
                    "case_type": "REMEDIATION_GUARD",
                    "source_history": hid,
                    "source_event": f["verification_event"],
                    "dimension": f.get("failure_class", "SECURITY"),
                    "severity": f.get("severity", "HIGH"),
                    "expected": "independent re-evaluation still shows the fix, not a vendor claim",
                    "can_change_current_status": False,
                    "note": "fix is verified, not erased",
                })

    return cases


def selftest(cases):
    checks = []
    def check(name, cond):
        checks.append((name, bool(cond)))

    ids = [c["case_id"] for c in cases]
    check("at least 10 cases", len(cases) >= 10)
    check("no duplicate case ids", len(ids) == len(set(ids)))
    check("every case has a source history", all(c.get("source_history") for c in cases))
    check("every case is barred from changing current", all(c.get("can_change_current_status") is False for c in cases))
    check("beta open incident is represented", any(c.get("case_id") == "REG-INC-BETA-001" for c in cases))
    check("alpha fixed incident is represented", any(c.get("case_id") == "REG-INC-ALPHA-001" for c in cases))

    passed = sum(1 for _, ok in checks if ok)
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"{passed}/{len(checks)}")
    return passed == len(checks)


def main():
    cases = build()
    with open(CASES, "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    ok = selftest(cases)
    counts = {}
    for c in cases:
        counts[c["case_type"]] = counts.get(c["case_type"], 0) + 1
    result = {
        "schema": "uibc-regression-pack-result/1",
        "cases": len(cases),
        "by_type": counts,
        "can_change_current_status": False,
        "selftest": "PASS" if ok else "FAIL",
        "note": "Case pack is reviewable input for a test runner; it is not a benchmark score and not a current-status change.",
    }
    json.dump(result, open(RESULT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
