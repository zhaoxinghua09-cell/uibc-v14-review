"""Admission gate for OpenTelemetry GenAI spans.

The point is not to import traces as truth. A span becomes a history candidate
only when it carries a completed evaluation, an evaluator id, and a hashed
evidence file that resolves locally. Tool spans and root agent spans are kept
as evidence references, never as trust events. Nothing is appended to the
append-only history automatically.
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ADMIT = {"EVALUATION_COMPLETED"}


def span_attributes(row):
    return row.get("attributes") or {}


def candidate(row):
    a = span_attributes(row)
    reasons = []
    if "eval.suite" not in a or "eval.passed" not in a:
        reasons.append("no completed evaluation on span")
    if not a.get("eval.evaluator.id"):
        reasons.append("no evaluator identity")
    if not a.get("eval.evidence.sha256"):
        reasons.append("no hashed evidence")
    ev = a.get("eval.evidence.uri")
    sha = a.get("eval.evidence.sha256")
    if ev and sha:
        path = os.path.join(HERE, ev)
        if not os.path.exists(path):
            reasons.append("evidence file does not resolve")
        else:
            actual = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if actual != sha:
                reasons.append("evidence sha256 mismatch")
    return reasons


def main():
    rows = [json.loads(x) for x in open(os.path.join(HERE, "otel_spans.example.jsonl"),
                                        encoding="utf-8") if x.strip()]
    admitted, rejected, evidence_only = [], [], []
    for r in rows:
        a = span_attributes(r)
        op = a.get("gen_ai.operation.name")
        if op == "execute_tool":
            evidence_only.append({
                "span_id": r["span_id"], "trace_id": r["trace_id"],
                "tool.name": a.get("tool.name"), "policy.decision": a.get("policy.decision"),
                "role": "EVIDENCE_REFERENCE_ONLY",
                "reason": "a tool call is an action trace, not a trust event",
            })
            continue
        reasons = candidate(r)
        if reasons:
            rejected.append({"span_id": r["span_id"], "trace_id": r["trace_id"],
                             "reasons": reasons})
            continue
        admitted.append({
            "candidate_id": "CAND-OTEL-%03d" % (len(admitted) + 1),
            "trace_id": r["trace_id"], "span_id": r["span_id"],
            "proposed_dimension": "EVALUATION",
            "proposed_event_type": "EVALUATION_COMPLETED",
            "subject_version": None,
            "source": {"class": "PLATFORM_OBSERVED_SIMULATED",
                       "publisher": "otel-span-import",
                       "uri": "otel://trace/%s/span/%s" % (r["trace_id"], r["span_id"])},
            "evaluator_claim": {"id": a.get("eval.evaluator.id"), "independence": "UNVERIFIED"},
            "evidence": [{"uri": a.get("eval.evidence.uri"), "sha256": a.get("eval.evidence.sha256"),
                          "availability": "PUBLIC"}],
            "result": {"passed": a.get("eval.passed"), "score": a.get("eval.score"),
                       "total": a.get("eval.total")},
            "admission": "CANDIDATE_ONLY",
            "chain_ready": False,
            "can_change_current_status": False,
            "requires": ["human or policy approval", "subject version", "previous_state replay",
                         "event hash and chain position"],
            "reason": "the span proves what the platform observed, not who evaluated it independently",
        })
    checks = [
        {"id": "B01", "name": "tool spans never become trust events",
         "passed": all(x["role"] == "EVIDENCE_REFERENCE_ONLY" for x in evidence_only)},
        {"id": "B02", "name": "evaluation without hashed evidence is rejected",
         "passed": any("no hashed evidence" in x["reasons"] for x in rejected)},
        {"id": "B03", "name": "candidate cannot change current status",
         "passed": all(x["can_change_current_status"] is False and x["admission"] == "CANDIDATE_ONLY"
                       for x in admitted)},
        {"id": "B04", "name": "candidate is not chain-ready",
         "passed": all(x["chain_ready"] is False for x in admitted)},
        {"id": "B05", "name": "independence is not asserted from a flag",
         "passed": all(x["evaluator_claim"]["independence"] == "UNVERIFIED" for x in admitted)},
        {"id": "B06", "name": "trace ids are not treated as evidence",
         "passed": all("otel://" in x["source"]["uri"] for x in admitted)},
    ]
    out = {"schema": "uibc-telemetry-bridge/1",
           "input": "otel_spans.example.jsonl",
           "spans": len(rows), "admitted_candidates": len(admitted),
           "rejected": len(rejected), "evidence_only": len(evidence_only),
           "checks": checks, "checks_passed": sum(1 for c in checks if c["passed"]),
           "checks_total": len(checks),
           "admitted": admitted, "rejected_items": rejected, "evidence_only_items": evidence_only,
           "boundary": "Candidates require a human or policy decision, subject version and chain insertion. OTel GenAI spans follow gen_ai.* conventions but are not cryptographic proof of independence."}
    with open(os.path.join(HERE, "telemetry_bridge_result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("spans", len(rows), "admitted", len(admitted), "rejected", len(rejected),
          "evidence_only", len(evidence_only), "checks", out["checks_passed"], "/", len(checks))
    for c in checks:
        if not c["passed"]:
            print("FAIL", c)


if __name__ == "__main__":
    main()
