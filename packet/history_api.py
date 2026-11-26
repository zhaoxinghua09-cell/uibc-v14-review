"""Read-only MVP API over the longitudinal history set.

Every response uses one envelope: {ok, data|error, evidence_refs, limitations}.
No trust score. No write path.
"""
import json
import os
import copy

import history_engine as eng
import history_lint as lint
import registry_adapter as reg

HERE = os.path.dirname(os.path.abspath(__file__))


class Error(Exception):
    pass


def _envelope(data=None, error=None, evidence_refs=None):
    return {
        "ok": error is None,
        "data": data,
        "error": error,
        "evidence_refs": evidence_refs or [],
        "limitations": [
            "synthetic scenario data, not live verification",
            "registry is empty: registry verification is UNKNOWN, not clean",
            "historical PASS is not a current PASS",
        ],
    }


def _load():
    doc = eng.load_set()
    reports = {r["history_id"]: r for r in [eng.build_report(h) for h in doc["histories"]]}
    return doc, reports


def list_histories():
    doc, reports = _load()
    return _envelope([{"history_id": h["history_id"], "subject": h["subject"],
                       "events": h["event_count"], "versions": eng.version_order(h),
                       "current": reports[h["history_id"]]["current_view"]["status"]}
                      for h in doc["histories"]])


def get_history(history_id):
    doc, reports = _load()
    h = next((x for x in doc["histories"] if x["history_id"] == history_id), None)
    if not h:
        raise Error("unknown history_id: %s" % history_id)
    return _envelope({"history": h, "report": reports[history_id]},
                     evidence_refs=[x["id"] for e in h["events"] for x in e.get("evidence", [])])


def get_current(history_id):
    doc, reports = _load()
    if history_id not in reports:
        raise Error("unknown history_id: %s" % history_id)
    return _envelope(reports[history_id]["current_view"])


def get_failures(history_id):
    doc, reports = _load()
    if history_id not in reports:
        raise Error("unknown history_id: %s" % history_id)
    return _envelope({"failures": reports[history_id]["failures"],
                      "lifetime": reports[history_id]["risk"]["lifetime_failures"],
                      "never_erased": True})


def compare(history_id, from_version, to_version):
    doc, reports = _load()
    h = next((x for x in doc["histories"] if x["history_id"] == history_id), None)
    if not h:
        raise Error("unknown history_id: %s" % history_id)
    versions = eng.version_order(h)
    if from_version not in versions or to_version not in versions:
        raise Error("unknown version pair %s -> %s (known: %s)" % (from_version, to_version, versions))
    c = eng.compare_versions(h, from_version, to_version)
    return _envelope(c)


def get_registry(history_id):
    doc, _ = _load()
    h = next((x for x in doc["histories"] if x["history_id"] == history_id), None)
    if not h:
        raise Error("unknown history_id: %s" % history_id)
    return _envelope(reg.link_history(h))


def validate():
    doc, reports = _load()
    audits = [lint.audit(h, r) for h, r in zip(doc["histories"], reports)]
    ok = all(not [d for d in a["details"] if d["code"] in ("H01", "H02", "H03", "H04", "H05", "H08")] for a in audits)
    return _envelope({"ok": ok, "histories": len(audits),
                      "current": {h["history_id"]: a["current"] for h, a in zip(doc["histories"], audits)}})


def self_test():
    checks = []

    def c(name, fn):
        try:
            checks.append({"name": name, "passed": bool(fn())})
        except Exception as exc:
            checks.append({"name": name, "passed": False, "error": str(exc)})

    doc, reports = _load()
    alpha = next(h for h in doc["histories"] if h["history_id"] == "HIST-ALPHA")
    beta = next(h for h in doc["histories"] if h["history_id"] == "HIST-BETA")

    c("list returns two histories", lambda: len(list_histories()["data"]) == 2)
    c("alpha current is verified pass", lambda: get_current("HIST-ALPHA")["data"]["status"] == "VERIFIED_PASS_CURRENT")
    c("beta current is self-reported only", lambda: get_current("HIST-BETA")["data"]["status"] == "SELF_REPORTED_ONLY")
    c("historical v1 pass is stale", lambda: eng.current_view(
        {"events": [e for e in alpha["events"] if e["subject"]["version"] == "1.0.0"],
         "as_of": "2026-11-25T00:00:00Z"})["status"] == "HISTORICAL_ONLY_STALE")
    c("lifetime failure count is 2", lambda: get_failures("HIST-ALPHA")["data"]["lifetime"] == 2)
    c("security regression detected", lambda: next(
        x for x in reports["HIST-ALPHA"]["comparisons"] if x["kind"] == "SECURITY_REGRESSION")["verdict"] == "REGRESSION")
    c("permission expansion includes egress", lambda: "net:egress:any" in next(
        x for x in reports["HIST-ALPHA"]["comparisons"] if x["kind"] == "PERMISSION_CHANGE")["detail"]["added"])
    c("both remediations verified", lambda: reports["HIST-ALPHA"]["remediation"]["counts"]["VERIFIED"] == 2)
    c("registry is unknown, not clean", lambda: get_registry("HIST-ALPHA")["data"]["registry"]["current_registry_verification"] == "UNKNOWN")
    c("unknown history raises error", lambda: _raises(lambda: get_current("HIST-NOPE")))
    out = {"schema": "uibc-history-api-selftest/1", "checks": checks,
           "passed": sum(1 for x in checks if x["passed"]), "total": len(checks),
           "ok": all(x["passed"] for x in checks)}
    with open(os.path.join(HERE, "history_api_selftest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return out


def _raises(fn):
    try:
        fn()
        return False
    except Error:
        return True


if __name__ == "__main__":
    out = self_test()
    print(out["passed"], "/", out["total"])
    for x in out["checks"]:
        print(("PASS" if x["passed"] else "FAIL"), x["name"])
