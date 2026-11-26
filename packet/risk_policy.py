"""Evaluate histories against a user-owned threshold policy.

No aggregate trust score is produced. Every requirement returns PASS / FAIL /
UNKNOWN with its evidence, so a human can see which threshold failed.
"""
import datetime as dt
import json
import os

import history_engine as eng

HERE = os.path.dirname(os.path.abspath(__file__))
SEV = {"NONE": 0, "INFO": 1, "LOW": 2, "MEDIUM": 3, "HIGH": 4, "CRITICAL": 5}


def parse(v):
    return dt.datetime.fromisoformat(v.replace("Z", "+00:00"))


def evaluate(report, history, policy, as_of):
    req = policy["requirements"]
    state = eng.snapshot_at_version(history, eng.version_order(history)[-1])
    checks = []

    def add(dimension, requirement, status, observed, blocking, basis):
        checks.append({"dimension": dimension, "requirement": requirement, "status": status,
                       "observed": observed, "blocking": bool(blocking), "basis": basis})

    cv = report["current_view"]
    a = req["CURRENT"]
    status = "PASS"
    why = []
    if cv["status"] not in a["allowed_status"]:
        status = "FAIL"; why.append("status=%s" % cv["status"])
    if a.get("require_independent") and not cv.get("independent"):
        status = "FAIL"; why.append("no independent evaluator")
    if a.get("require_valid_until") and not cv.get("valid_until"):
        status = "FAIL"; why.append("no valid_until")
    if cv.get("valid_until") and parse(cv["valid_until"]) <= parse(as_of):
        status = "FAIL"; why.append("valid_until has passed")
    if cv.get("valid_until"):
        age = (parse(as_of) - parse(cv["evaluated_at"])).days
        if age > a["max_age_days"]:
            status = "FAIL"; why.append("age %d days > %d" % (age, a["max_age_days"]))
    add("CURRENT", "verified, independent, current evaluation", status,
        {"status": cv["status"], "evaluated_at": cv["evaluated_at"], "valid_until": cv["valid_until"],
         "age_days": (parse(as_of) - parse(cv["evaluated_at"])).days}, a["blocking"],
        "; ".join(why) or "all current-status conditions met")

    sec = state.get("SECURITY")
    if sec is None:
        add("SECURITY", "open high/critical findings", "FAIL", "dimension absent", True,
            "absence is not zero findings")
    else:
        high = SEV.get(sec.get("highest_severity"), 0) >= SEV["HIGH"]
        add("SECURITY", "open high/critical findings", "PASS" if not high else "FAIL",
            sec, True, "highest_severity=%s" % sec.get("highest_severity"))

    perm = state.get("PERMISSION")
    if perm is None:
        add("PERMISSION", "no unrestricted network egress", "FAIL", "dimension absent", True, "absence is UNKNOWN")
    else:
        bad = perm.get("network_egress") == "any"
        add("PERMISSION", "no unrestricted network egress", "FAIL" if bad else "PASS",
            {"network_egress": perm.get("network_egress"), "destinations": perm.get("destinations")},
            True, "network_egress=any is blocking" if bad else "egress constrained")

    ev = report["evidence_quality"]
    ratio_ok = ev["independent_ratio"] >= req["EVIDENCE"]["min_independent_ratio"]
    pub_ok = ev["public_hashed"] >= req["EVIDENCE"]["min_public_hashed"]
    add("EVIDENCE", "independent evidence ratio and public hashes",
        "PASS" if ratio_ok and pub_ok else "FAIL",
        {"independent_ratio": ev["independent_ratio"], "public_hashed": ev["public_hashed"]}, True,
        "need ratio>=%.2f and public>=%d" % (req["EVIDENCE"]["min_independent_ratio"],
                                             req["EVIDENCE"]["min_public_hashed"]))

    dep = state.get("DEPENDENCY")
    if dep is None:
        add("DEPENDENCY", "no high/critical vulnerable dependency", "FAIL", "dimension absent", True,
            "absence is UNKNOWN, not clean")
    else:
        bad = [p for p in dep.get("packages", []) if SEV.get(p.get("vuln"), 0) >= SEV["HIGH"]]
        add("DEPENDENCY", "no high/critical vulnerable dependency", "FAIL" if bad else "PASS",
            {"packages": len(dep.get("packages", [])), "bad": bad}, True,
            "%d vulnerable packages" % len(bad))

    rem = report["remediation"]
    open_n = rem["counts"]["OPEN"] + rem["counts"]["CLAIMED_UNVERIFIED"]
    all_ok = open_n == 0 and (not req["REMEDIATION"].get("require_all_verified") or
                              rem["counts"]["VERIFIED"] == len(rem["items"]))
    add("REMEDIATION", "all failures remediated and independently verified", "PASS" if all_ok else "FAIL",
        rem["counts"], True, "open=%d" % open_n)

    inc = report["risk"]
    high_open = SEV.get(inc["highest_open_severity"], 0) >= SEV["HIGH"]
    add("INCIDENT", "no open high/critical incident", "FAIL" if high_open else "PASS",
        {"open": inc["open_failures"], "highest": inc["highest_open_severity"]}, True,
        "lifetime failures are retained; open only is evaluated")

    missing = [d for d in req["COVERAGE"]["required_dimensions"]
               if not report["dimensions"].get(d, {}).get("present")]
    add("COVERAGE", "required dimensions declared", "PASS" if not missing else "FAIL",
        {"missing": missing}, True, "absence cannot be read as a pass")

    blocking_fail = [c for c in checks if c["blocking"] and c["status"] == "FAIL"]
    if blocking_fail:
        decision = "DENY"
    elif any(c["status"] == "UNKNOWN" for c in checks):
        decision = "HOLD"
    else:
        decision = "ALLOW_WITH_DISCLOSURE"
    return {
        "history_id": report["history_id"],
        "policy_id": policy["policy_id"],
        "as_of": as_of,
        "decision": decision,
        "blocking_failures": [c["dimension"] for c in blocking_fail],
        "checks": checks,
        "disclosures": {
            "registry": report.get("registry", {}).get("status", "UNKNOWN"),
            "data_provenance": history.get("data_provenance"),
            "scope": "declared suite only; no cross-evaluator equivalence",
        },
    }


def main():
    policy = json.load(open(os.path.join(HERE, "risk_policy.example.json"), encoding="utf-8"))
    reports = json.load(open(os.path.join(HERE, "history_report.json"), encoding="utf-8"))
    doc = eng.load_set()
    by_id = {h["history_id"]: h for h in doc["histories"]}
    out = []
    for r in reports["reports"]:
        out.append(evaluate(r, by_id[r["history_id"]], policy, policy["as_of"]))
    doc = {"schema": "uibc-risk-policy-result/1", "policy_id": policy["policy_id"],
           "as_of": policy["as_of"], "results": out}
    with open(os.path.join(HERE, "risk_policy_result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for r in out:
        print(r["history_id"], r["decision"], r["blocking_failures"])


if __name__ == "__main__":
    main()
