"""Longitudinal history engine: verify, replay, snapshot, compare, report.

Read-only over history_events.json. No repository access; registry status is
loaded through registry_adapter.py and an empty registry is reported as UNKNOWN,
never as "no problems".
"""
import hashlib
import json
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
GENESIS = "0" * 64
DIMENSIONS = ["IDENTITY", "VERSION", "CAPABILITY", "EVALUATION", "SECURITY", "EVIDENCE",
              "DEPENDENCY", "PERMISSION", "LIFECYCLE", "INCIDENT", "REMEDIATION", "RE_EVALUATION"]
SEVERITY_RANK = {"NONE": 0, "INFO": 1, "LOW": 2, "MEDIUM": 3, "HIGH": 4, "CRITICAL": 5}
EVAL_TYPES = {"EVALUATION_COMPLETED", "RE_EVALUATION_COMPLETED"}


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_obj(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def load_set(path=None):
    path = path or os.path.join(HERE, "history_events.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def verify_chain(events):
    """Return problems list. Checks chain, hash, duplicate ids, state continuity."""
    problems = []
    seen = set()
    prev_id = "GENESIS"
    prev_hash = GENESIS
    state = {}
    for i, e in enumerate(events):
        eid = e.get("event_id")
        if eid in seen:
            problems.append({"code": "H06", "detail": "duplicate event_id %s at %d" % (eid, i)})
        seen.add(eid)
        if e.get("sequence") != i:
            problems.append({"code": "H06", "detail": "sequence %r at %d breaks contiguity" % (e.get("sequence"), i)})
        if e.get("previous_event") != prev_id:
            problems.append({"code": "H01", "detail": "event %d previous_event %r != %r" % (i, e.get("previous_event"), prev_id)})
        if e.get("previous_event_hash") != prev_hash:
            problems.append({"code": "H01", "detail": "event %d previous_event_hash mismatch" % i})
        body = {k: v for k, v in e.items() if k != "event_hash"}
        if e.get("event_hash") != sha_obj(body):
            problems.append({"code": "H01", "detail": "event %d event_hash mismatch" % i})
        dim = e.get("dimension")
        if dim not in DIMENSIONS:
            problems.append({"code": "H10", "detail": "event %d unknown dimension %r" % (i, dim)})
            continue
        if e.get("previous_state") != state.get(dim):
            problems.append({"code": "H13", "detail": "event %d previous_state does not equal replayed state for %s" % (i, dim)})
        if "new_state" not in e or not isinstance(e.get("new_state"), dict):
            problems.append({"code": "H07", "detail": "event %d has no new_state" % i})
        state[dim] = e.get("new_state")
        prev_id = eid
        prev_hash = e.get("event_hash")
    return problems


def replay(history):
    state = {}
    for e in history["events"]:
        state[e["dimension"]] = e["new_state"]
    return state


def version_order(history):
    seen = []
    for e in history["events"]:
        v = e["subject"]["version"]
        if v not in seen:
            seen.append(v)
    return seen


def snapshot_at_version(history, version):
    state = {}
    for e in history["events"]:
        if e["subject"]["version"] == version:
            state[e["dimension"]] = e["new_state"]
    # carry forward dimensions that existed but did not change in this version
    prev_state = {}
    for v in version_order(history):
        for e in history["events"]:
            if e["subject"]["version"] == v:
                prev_state[e["dimension"]] = e["new_state"]
        if v == version:
            break
    # INCIDENT is derived from the failure register, not from a stale counter in
    # the last INCIDENT_REPORTED payload. Close an incident only when its
    # remediation is verified at or before the snapshot version.
    incidents = [e for e in history["events"] if e["dimension"] == "INCIDENT" and e.get("failure_ref")]
    open_items = []
    for inc in incidents:
        verified = any(
            r["dimension"] == "REMEDIATION" and r.get("failure_ref") == inc["failure_ref"]
            and r["event_type"] == "REMEDIATION_VERIFIED"
            and version_order(history).index(r["subject"]["version"]) <= version_order(history).index(version)
            for r in history["events"])
        if not verified:
            open_items.append(inc)
    if incidents:
        highest = max([SEVERITY_RANK.get((e.get("new_state") or {}).get("highest_severity"), 0)
                       for e in open_items] or [0])
        prev_state["INCIDENT"] = {
            "open_incidents": len(open_items),
            "last_incident_id": incidents[-1].get("failure_ref"),
            "highest_severity": [k for k, v in SEVERITY_RANK.items() if v == highest][0] if highest else "NONE",
        }
    return prev_state


def provenance_summary(history, version=None):
    events = [e for e in history["events"] if version is None or e["subject"]["version"] == version]
    c = {"INDEPENDENT": 0, "SELF_REPORTED": 0, "PLATFORM": 0}
    for e in events:
        cls = e["source"]["class"]
        if cls.startswith("INDEPENDENT"):
            c["INDEPENDENT"] += 1
        elif cls.startswith("SELF_REPORTED"):
            c["SELF_REPORTED"] += 1
        else:
            c["PLATFORM"] += 1
    return c


def failures(history):
    """Failure register derived from INCIDENT events; never removed."""
    out = []
    for e in history["events"]:
        if e["dimension"] != "INCIDENT":
            continue
        fid = e.get("failure_ref") or (e.get("metadata") or {}).get("failure_id")
        if not fid:
            continue
        rem = None
        verification = None
        for r in history["events"]:
            if r["dimension"] == "REMEDIATION" and r.get("failure_ref") == fid:
                if r["event_type"] == "REMEDIATION_CLAIMED" and rem is None:
                    rem = r
                if r["event_type"] == "REMEDIATION_VERIFIED":
                    verification = r
        status = "OPEN"
        if verification:
            target_ok = False
            for r in history["events"]:
                if r["event_type"] == "RE_EVALUATION_COMPLETED" and r.get("failure_ref") == fid:
                    if (r.get("evaluator") or {}).get("independent") and (r.get("result") or {}).get("status") == "PASS":
                        if fidelity(r):
                            target_ok = True
            status = "VERIFIED_FIXED" if target_ok else "CLAIMED_UNVERIFIED"
        out.append({
            "failure_id": fid,
            "title": (e.get("metadata") or {}).get("title", fid),
            "failure_class": (e.get("metadata") or {}).get("failure_class", "UNKNOWN"),
            "severity": e.get("severity", "UNKNOWN"),
            "first_seen_event": e["event_id"],
            "first_seen_at": e["occurred_at"],
            "first_seen_version": e["subject"]["version"],
            "status": status,
            "remediation_event": rem["event_id"] if rem else None,
            "verification_event": verification["event_id"] if verification else None,
            "still_in_history": True,
            "evidence": [x["id"] for x in e.get("evidence", [])],
        })
    return out


def current_view(history, as_of=None):
    as_of = as_of or history["as_of"]
    evs = [e for e in history["events"] if e["event_type"] in EVAL_TYPES]
    if not evs:
        return {"status": "NO_EVALUATION", "basis_event": None, "fresh": False,
                "independent": False, "detail": "no evaluation event at all"}
    last = max(evs, key=lambda e: e["occurred_at"])
    evaluator = last.get("evaluator") or {}
    independent = bool(evaluator.get("independent"))
    self_reported = last["source"]["class"].startswith("SELF_REPORTED")
    valid_until = (last.get("new_state") or {}).get("valid_until")
    fresh = bool(valid_until) and str(valid_until) >= str(as_of)
    result = (last.get("result") or {}).get("status")
    if not independent:
        status = "SELF_REPORTED_ONLY"
    elif not fresh:
        status = "HISTORICAL_ONLY_STALE"
    elif result == "PASS":
        status = "VERIFIED_PASS_CURRENT"
    elif result == "FAIL":
        status = "VERIFIED_FAIL_CURRENT"
    else:
        status = "VERIFIED_%s_CURRENT" % (result or "UNKNOWN")
    return {"status": status, "basis_event": last["event_id"], "basis_version": last["subject"]["version"],
            "evaluated_at": last["occurred_at"], "valid_until": valid_until, "fresh": fresh,
            "independent": independent, "self_reported": self_reported, "result": result,
            "scope": (last.get("metadata") or {}).get("scope", "declared suite only"),
            "detail": "current status is derived from the latest evaluation; historical events are not reused"}


def fidelity(event):
    ev = event.get("evidence") or []
    return any(x.get("sha256") for x in ev) and bool((event.get("evaluator") or {}).get("independent"))


def evidence_quality(history, version=None):
    evs = [e for e in history["events"] if version is None or e["subject"]["version"] == version]
    evd = [x for e in evs for x in (e.get("evidence") or [])]
    hashed = sum(1 for x in evd if x.get("sha256"))
    public = sum(1 for x in evd if x.get("availability") == "PUBLIC" and x.get("sha256"))
    indep_events = sum(1 for e in evs if (e.get("evaluator") or {}).get("independent"))
    self_events = sum(1 for e in evs if e["source"]["class"].startswith("SELF_REPORTED"))
    total = indep_events + self_events
    ratio = (indep_events / total) if total else 0.0
    return {"events": len(evs), "evidence_items": len(evd), "hashed": hashed, "public_hashed": public,
            "independent_events": indep_events, "self_reported_events": self_events,
            "independent_ratio": round(ratio, 4)}


def _change(dim, item, before, after, kind, severity="INFO", note=None):
    return {"dimension": dim, "item": item, "before": before, "after": after,
            "change": kind, "severity": severity, "note": note}


def compare_versions(history, a, b):
    sa, sb = snapshot_at_version(history, a), snapshot_at_version(history, b)
    changes = []
    dims = [d for d in DIMENSIONS if d in sa or d in sb]
    for d in dims:
        if sa.get(d) == sb.get(d):
            continue
        changes.append(_change(d, "state", sa.get(d), sb.get(d), "CHANGED"))
    # capability detail
    ca = {x["id"]: x for x in (sa.get("CAPABILITY") or {}).get("capabilities", [])}
    cb = {x["id"]: x for x in (sb.get("CAPABILITY") or {}).get("capabilities", [])}
    cap = []
    for cid in sorted(set(ca) | set(cb)):
        if cid not in ca:
            cap.append({"item": cid, "change": "ADDED", "severity": "INFO", "detail": cb[cid]})
        elif cid not in cb:
            cap.append({"item": cid, "change": "REMOVED", "severity": "MEDIUM",
                        "detail": "removed without a retirement record"})
        elif ca[cid] != cb[cid]:
            level_before = ca[cid].get("level")
            level_after = cb[cid].get("level")
            status_before = ca[cid].get("status", "ACTIVE")
            status_after = cb[cid].get("status", "ACTIVE")
            if level_before == level_after and status_before == status_after:
                continue
            if level_before == "A" and level_after == "B":
                cap.append({"item": cid, "change": "DEGRADED", "severity": "MEDIUM",
                            "detail": "%s level A -> B" % cid})
            elif status_after == "RETIRED":
                cap.append({"item": cid, "change": "RETIRED_DECLARED", "severity": "INFO",
                            "detail": cb[cid].get("reason")})
            else:
                cap.append({"item": cid, "change": "CHANGED", "severity": "INFO",
                            "detail": ca[cid].get("level"), "after": cb[cid].get("level")})
    # security
    sec_a = sa.get("SECURITY") or {}
    sec_b = sb.get("SECURITY") or {}
    ra, rb = SEVERITY_RANK.get(sec_a.get("highest_severity", "NONE"), 0), SEVERITY_RANK.get(sec_b.get("highest_severity", "NONE"), 0)
    if rb > ra or (sec_b.get("open_findings", 0) or 0) > (sec_a.get("open_findings", 0) or 0):
        sec_v = "REGRESSION"
    elif rb < ra or (sec_b.get("open_findings", 0) or 0) < (sec_a.get("open_findings", 0) or 0):
        sec_v = "IMPROVEMENT"
    else:
        sec_v = "UNCHANGED"
    # dependencies
    da = {p["name"]: p for p in (sa.get("DEPENDENCY") or {}).get("packages", [])}
    db = {p["name"]: p for p in (sb.get("DEPENDENCY") or {}).get("packages", [])}
    dep = []
    for name in sorted(set(da) | set(db)):
        if name not in da:
            dep.append({"item": name, "change": "ADDED", "severity": "HIGH" if db[name].get("vuln") not in (None, "none") else "INFO",
                        "after": db[name]})
        elif name not in db:
            dep.append({"item": name, "change": "REMOVED", "severity": "INFO"})
        elif da[name] != db[name]:
            dep.append({"item": name, "change": "CHANGED", "severity": "MEDIUM" if db[name].get("vuln") not in (None, "none") else "INFO",
                        "before": da[name].get("version"), "after": db[name].get("version"), "vuln": db[name].get("vuln")})
    dep_v = "REGRESSION" if any(x["severity"] == "HIGH" for x in dep) else ("CHANGED" if dep else "UNCHANGED")
    # permission
    pa = {x for x in set((sa.get("PERMISSION") or {}).get("scopes", [])) if x != "net:none"}
    pb = {x for x in set((sb.get("PERMISSION") or {}).get("scopes", [])) if x != "net:none"}
    perm_add = sorted(pb - pa)
    perm_rm = sorted(pa - pb)
    perm_v = "EXPANSION" if perm_add and not perm_rm else ("REDUCTION" if perm_rm and not perm_add else ("MIXED" if perm_add or perm_rm else "UNCHANGED"))
    # evidence
    qa, qb = evidence_quality(history, a), evidence_quality(history, b)
    if qb["independent_ratio"] < qa["independent_ratio"] or qb["public_hashed"] < qa["public_hashed"]:
        ev_v = "DEGRADED"
    elif qb["independent_ratio"] > qa["independent_ratio"] or qb["public_hashed"] > qa["public_hashed"]:
        ev_v = "IMPROVED"
    else:
        ev_v = "SAME"
    return {
        "from": a, "to": b, "dimensions_changed": sorted({x["dimension"] for x in changes}),
        "verdict": ("REGRESSION" if sec_v == "REGRESSION" or dep_v == "REGRESSION" or perm_v == "EXPANSION"
                    else ("IMPROVEMENT" if sec_v == "IMPROVEMENT" and not any(x["severity"] in ("HIGH", "MEDIUM") for x in cap + dep)
                          else "MIXED")),
        "changes": changes, "capability": cap, "capability_verdict": (
            "REGRESSION" if any(x["change"] == "DEGRADED" or x["change"] == "REMOVED" for x in cap) else
            ("CHANGED" if cap else "UNCHANGED")),
        "security": {"before": sec_a, "after": sec_b, "verdict": sec_v},
        "dependency": {"changes": dep, "verdict": dep_v},
        "permission": {"added": perm_add, "removed": perm_rm, "before_egress": (sa.get("PERMISSION") or {}).get("network_egress"),
                       "after_egress": (sb.get("PERMISSION") or {}).get("network_egress"), "verdict": perm_v},
        "evidence_quality": {"before": qa, "after": qb, "verdict": ev_v},
        "basis": {
            "from_provenance": provenance_summary(history, a),
            "to_provenance": provenance_summary(history, b),
            "target_independent": (provenance_summary(history, b)["INDEPENDENT"] > 0),
        },
        "limitations": [
            "comparison is over synthetic scenario records, not live verification",
            "a missing capability is a state change, not proof that it never existed",
            "no score is computed: verdicts are per-dimension and do not sum to trust",
        ],
    }


def remediation_verification(history):
    out = []
    for f in failures(history):
        verified = f["status"] == "VERIFIED_FIXED"
        out.append({
            "failure_id": f["failure_id"],
            "remediation_event": f["remediation_event"],
            "verification_event": f["verification_event"],
            "status": "VERIFIED" if verified else ("CLAIMED_UNVERIFIED" if f["remediation_event"] else "OPEN"),
            "basis": "linked independent re-evaluation with hashed evidence" if verified else
                     ("remediation claimed without independent re-evaluation" if f["remediation_event"] else "no remediation record"),
            "still_in_history": True,
        })
    return out


def build_report(history):
    chain = verify_chain(history["events"])
    f = failures(history)
    cur = current_view(history)
    versions = version_order(history)
    comps = []
    for a, b in zip(versions, versions[1:]):
        c = compare_versions(history, a, b)
        c["kind"] = "VERSION_TO_VERSION"
        comps.append(c)
    # dedicated comparison kinds over the most significant pair
    if len(versions) >= 3:
        pair = (versions[1], versions[2])
    elif len(versions) >= 2:
        pair = (versions[0], versions[1])
    else:
        pair = (versions[0], versions[0])
    c = compare_versions(history, *pair) if pair[0] != pair[1] else None
    if c:
        comps.append({"kind": "SECURITY_REGRESSION", "from": pair[0], "to": pair[1],
                      "verdict": c["security"]["verdict"], "detail": c["security"]})
        comps.append({"kind": "CAPABILITY_REGRESSION", "from": pair[0], "to": pair[1],
                      "verdict": c["capability_verdict"], "detail": c["capability"]})
        comps.append({"kind": "EVIDENCE_QUALITY", "from": pair[0], "to": pair[1],
                      "verdict": c["evidence_quality"]["verdict"], "detail": c["evidence_quality"]})
        comps.append({"kind": "DEPENDENCY_CHANGE", "from": pair[0], "to": pair[1],
                      "verdict": c["dependency"]["verdict"], "detail": c["dependency"]})
        comps.append({"kind": "PERMISSION_CHANGE", "from": pair[0], "to": pair[1],
                      "verdict": c["permission"]["verdict"], "detail": c["permission"]})
    rem = remediation_verification(history)
    counts = {k: 0 for k in ["VERIFIED", "CLAIMED_UNVERIFIED", "OPEN"]}
    for r in rem:
        counts[r["status"]] += 1
    comps.append({"kind": "REMEDIATION_VERIFICATION", "from": versions[-1], "to": versions[-1],
                  "verdict": "VERIFIED" if counts["VERIFIED"] == len(rem) and rem else
                             ("UNVERIFIED" if counts["CLAIMED_UNVERIFIED"] else "OPEN"),
                  "detail": {"counts": counts, "items": rem}})
    open_fail = [x for x in f if x["status"] != "VERIFIED_FIXED"]
    highest = max([SEVERITY_RANK.get(x["severity"], 0) for x in open_fail] or [0])
    risk = {5: "CRITICAL", 4: "HIGH", 3: "MEDIUM", 2: "LOW", 1: "INFO", 0: "NONE"}[highest]
    return {
        "schema": "uibc-longitudinal-report/1",
        "history_id": history["history_id"],
        "subject": history["subject"],
        "as_of": history["as_of"],
        "chain": {"valid": not chain, "problems": chain, "head": history["chain_head"],
                  "events": history["event_count"]},
        "current_view": cur,
        "risk": {"open_failures": len(open_fail), "highest_open_severity": risk,
                 "lifetime_failures": len(f), "failures_never_erased": True},
        "versions": versions,
        "comparisons": comps,
        "remediation": {"items": rem, "counts": counts},
        "failures": f,
        "dimensions": {d: {"events": history["dimension_counts"].get(d, 0),
                            "present": history["dimension_counts"].get(d, 0) > 0} for d in DIMENSIONS},
        "provenance": provenance_summary(history),
        "evidence_quality": evidence_quality(history),
        "declared_gaps": history.get("declared_gaps", []),
        "limitations": [
            "hISTORICAL_RECORDS_ARE_NOT_CURRENT_VERIFICATION",
            "a PASS at one version does not transfer to a later version",
            "self-reported events remain labelled and are not promoted by count",
            "synthetic scenario data; no real vendor or registry entry",
            "open registry is empty; absence of registry entry is UNKNOWN, not clean",
        ],
    }


def build_all():
    doc = load_set()
    reports = [build_report(h) for h in doc["histories"]]
    return doc, reports


if __name__ == "__main__":
    doc, reports = build_all()
    with open(os.path.join(HERE, "history_report.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"schema": "uibc-longitudinal-report-set/1", "as_of": doc["as_of"],
                   "reports": reports}, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    for r in reports:
        print(r["subject"]["id"], r["chain"]["valid"], r["current_view"]["status"],
              r["risk"]["lifetime_failures"], len(r["comparisons"]))
