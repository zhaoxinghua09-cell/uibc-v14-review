"""Checkpoint and anchor verification for the longitudinal history.

C01 checkpoint Merkle roots recompute
C02 checkpoints cover every event, with no gap
C03 checkpoint-to-checkpoint linkage is intact
C04 latest checkpoint roots match the anchor receipt
C05 anchor receipt honestly declares that it is not external
C06 full-chain rewrite that rehashes every event is caught by the anchor
"""
import copy
import json
import os

import build_checkpoints as bcp
import history_lint as hl

HERE = os.path.dirname(os.path.abspath(__file__))


def audit_cp(doc, cps, anchor):
    checks = []

    def add(cid, name, ok, detail):
        checks.append({"id": cid, "name": name, "passed": bool(ok), "detail": detail})

    by_history = {}
    for cp in cps["checkpoints"]:
        by_history.setdefault(cp["history_id"], []).append(cp)
        root = bcp.merkle_root(cp["event_hashes"])
        add("C01", "root %s" % cp["checkpoint_id"], root == cp["merkle_root"],
            {"expected_prefix": cp["merkle_root"][:16], "actual_prefix": root[:16]})
        body = {k: v for k, v in cp.items() if k != "checkpoint_hash"}
        if bcp.sha_obj(body) != cp["checkpoint_hash"]:
            add("C01", "hash %s" % cp["checkpoint_id"], False, "checkpoint hash mismatch")

    for h in doc["histories"]:
        hid = h["history_id"]
        cs = by_history.get(hid, [])
        covered = sum(len(c["event_hashes"]) for c in cs)
        last_height = cs[-1]["height"] if cs else 0
        add("C02", "coverage %s" % hid,
            covered == len(h["events"]) and last_height == len(h["events"]) and
            all(c["height"] == (i + 1) * 8 for i, c in enumerate(cs)),
            {"events": len(h["events"]), "covered": covered, "last_height": last_height})

    for hid, cs in by_history.items():
        for i in range(1, len(cs)):
            add("C03", "link %s/%s" % (hid, cs[i]["checkpoint_id"]),
                cs[i]["previous_checkpoint_root"] == cs[i - 1]["merkle_root"],
                "previous root must equal prior Merkle root")

    anchors = {a["history_id"]: a for a in anchor["anchored_checkpoints"]}
    for hid, cs in by_history.items():
        a = anchors.get(hid)
        add("C04", "anchor %s" % hid,
            bool(a) and a["height"] == cs[-1]["height"] and a["merkle_root"] == cs[-1]["merkle_root"]
            and a["checkpoint_hash"] == cs[-1]["checkpoint_hash"],
            {"height": cs[-1]["height"], "root": cs[-1]["merkle_root"][:16]})

    add("C05", "external anchor disclosure",
        anchor.get("external_anchor") is False and anchor.get("verifiable_by_third_party") is False
        and "no OpenTimestamps" in anchor.get("statement", ""),
        anchor.get("statement"))

    # C06: delete a failure and rewrite the whole chain + checkpoints, but keep the anchor receipt.
    h = copy.deepcopy(doc["histories"][0])
    removed = [e for e in h["events"] if e.get("failure_ref") == "INC-ALPHA-001"][0]
    h["events"] = [e for e in h["events"] if e["event_id"] != removed["event_id"]]
    hl.rechain(h["events"])
    new_cp = bcp.make_checkpoints(h)
    latest = new_cp[-1]
    expected = anchors[h["history_id"]]
    detected = (latest["height"] != expected["height"] or latest["merkle_root"] != expected["merkle_root"])
    add("C06", "N06 full rewrite detected by anchor", detected,
        {"rewritten_height": latest["height"], "anchored_height": expected["height"],
         "rewritten_root": latest["merkle_root"][:16], "anchored_root": expected["merkle_root"][:16],
         "limit": "detected only because the attacker cannot alter the separate anchor receipt; a local synthetic anchor is not third-party proof"})

    # C07: the known limitation. If the attacker rewrites the anchor receipt too, a
    # local synthetic anchor cannot detect it. We record the limitation as a truth,
    # not as a passing security control.
    forged_anchor = copy.deepcopy(anchor)
    for a in forged_anchor["anchored_checkpoints"]:
        if a["history_id"] == h["history_id"]:
            a["height"] = latest["height"]
            a["merkle_root"] = latest["merkle_root"]
            a["checkpoint_hash"] = latest["checkpoint_hash"]
            a["last_event_hash"] = latest["last_event_hash"]
    a2 = {x["history_id"]: x for x in forged_anchor["anchored_checkpoints"]}
    undetected = (a2[h["history_id"]]["merkle_root"] == latest["merkle_root"])
    add("C07", "KNOWN LIMITATION: rewritten anchor receipt is undetectable locally", undetected,
        {"detected": not undetected, "meaning": "C07 passes only when the limitation is confirmed; it is not a security control"})

    return checks


def main():
    doc = json.load(open(os.path.join(HERE, "history_events.json"), encoding="utf-8"))
    cps = json.load(open(os.path.join(HERE, "checkpoints.json"), encoding="utf-8"))
    anchor = json.load(open(os.path.join(HERE, "anchor_receipt.json"), encoding="utf-8"))
    checks = audit_cp(doc, cps, anchor)
    summary = {
        "schema": "uibc-anchor-validation/1",
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["passed"]),
        "checkpoint_count": len(cps["checkpoints"]),
        "histories": len(doc["histories"]),
        "negative_cases": [{"id": "N06", "case": "delete a failure, rehash the chain, rebuild checkpoints",
                            "expected": ["ANCHOR_MISMATCH"], "passed": next(c["passed"] for c in checks if c["id"] == "C06")}],
        "known_limitations": [{"id": "N07", "case": "delete a failure and rewrite both history and anchor receipt",
                               "expected": ["UNDETECTABLE_BY_LOCAL_ANCHOR"],
                               "confirmed": next(c["passed"] for c in checks if c["id"] == "C07"),
                               "mitigation": "external Rekor/OTS/TSA anchor, not present"}],
        "external_anchor": False,
        "status": "UNANCHORED_EXTERNAL",
        "checks": checks,
    }
    with open(os.path.join(HERE, "anchor_validation.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("%d/%d" % (summary["checks_passed"], summary["checks_total"]))
    for c in checks:
        if not c["passed"]:
            print("FAIL", c["id"], c["name"], c["detail"])


if __name__ == "__main__":
    main()
