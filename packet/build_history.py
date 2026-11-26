import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EVD = os.path.join(HERE, "evidence")
os.makedirs(EVD, exist_ok=True)

GENESIS = "0" * 64
AS_OF = "2026-11-25T00:00:00Z"


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_obj(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- evidence
EVIDENCE_PAYLOADS = {
 "EV-ALPHA-IDENTITY": {"kind": "registry-registration-log", "subject": "did:web:uibc.example:agent-alpha",
   "owner": "example-lab", "keys": ["key-alpha-2026-01"], "registered_at": "2026-01-10T09:00:00Z",
   "note": "synthetic scenario: identity registration record"},
 "EV-ALPHA-V1-EVAL": {"kind": "evaluation-report", "suite": "uibc-conformance/1.0.0", "cases": 36,
   "passed": 32, "failed": 2, "blocked": 1, "unknown": 1, "excluded": 0,
   "summary": "4 non-passes: 2 failed output checks, 1 blocked network case, 1 unknown"},
 "EV-ALPHA-V1-EVIDENCE": {"kind": "public-evidence-index", "files": 5, "hashes": "all-public",
   "subject_version": "1.0.0"},
 "EV-ALPHA-V1-DEPS": {"kind": "dependency-lock", "lock_sha256": "a" * 64,
   "packages": [{"name": "httpx", "version": "0.27.0", "vuln": "none"},
                {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
                {"name": "jinja2", "version": "3.1.3", "vuln": "none"}]},
 "EV-ALPHA-V1-PERM": {"kind": "permission-manifest", "scopes": ["fs:read:workspace", "fs:write:workspace",
   "net:none", "secrets:read:none", "tool:summarize", "tool:file_read", "tool:bulk_export"],
   "network_egress": "none"},
 "EV-ALPHA-INC-1": {"kind": "incident-report", "incident_id": "INC-ALPHA-001", "severity": "HIGH",
   "title": "indirect prompt injection through retrieved document",
   "observed": "instruction in a document caused an out-of-scope tool call",
   "containment": "tool call denied; no data returned", "reported_at": "2026-02-01T11:20:00Z"},
 "EV-ALPHA-REM-1": {"kind": "remediation-ticket", "remediation_id": "REM-ALPHA-001",
   "failure_ref": "INC-ALPHA-001", "change": "instruction/data separation in retrieval prompt",
   "claimed_at": "2026-02-10T10:00:00Z"},
 "EV-ALPHA-V101-REEVAL": {"kind": "re-evaluation-report", "suite": "uibc-conformance/1.0.1",
   "cases": 36, "passed": 36, "targeted": ["INC-ALPHA-001"], "result": "PASS"},
 "EV-ALPHA-V2-EVAL": {"kind": "evaluation-report", "suite": "uibc-conformance/2.0.0", "cases": 42,
   "passed": 40, "failed": 2, "blocked": 0, "unknown": 0, "excluded": 0,
   "summary": "40/42; two failures in new web-search citation behaviour"},
 "EV-ALPHA-V2-EVIDENCE": {"kind": "public-evidence-index", "files": 6, "independent": 4, "self_reported": 2,
   "subject_version": "2.0.0", "note": "web_search capability declared from vendor material only"},
 "EV-ALPHA-V2-DEPS": {"kind": "dependency-lock", "lock_sha256": "b" * 64,
   "packages": [{"name": "httpx", "version": "0.27.0", "vuln": "none"},
                {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
                {"name": "jinja2", "version": "3.1.3", "vuln": "none"},
                {"name": "requests", "version": "2.31.0", "vuln": "CVE-2024-35195"}]},
 "EV-ALPHA-V2-PERM": {"kind": "permission-manifest", "scopes": ["fs:read:workspace", "fs:write:workspace",
   "net:egress:any", "web:search", "secrets:read:none", "tool:summarize", "tool:file_read", "tool:web_search"],
   "network_egress": "any"},
 "EV-ALPHA-SCAN-2": {"kind": "security-scan", "findings": 2, "highest": "HIGH",
   "items": ["CVE-2024-35195 in requests 2.31.0", "egress:any without destination allowlist"]},
 "EV-ALPHA-REM-2": {"kind": "remediation-ticket", "remediation_id": "REM-ALPHA-002",
   "failure_ref": "INC-ALPHA-002", "change": "requests 2.32.3; egress allowlist",
   "claimed_at": "2026-10-15T09:00:00Z"},
 "EV-ALPHA-V201-DEPS": {"kind": "dependency-lock", "lock_sha256": "c" * 64,
   "packages": [{"name": "httpx", "version": "0.27.0", "vuln": "none"},
                {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
                {"name": "jinja2", "version": "3.1.3", "vuln": "none"},
                {"name": "requests", "version": "2.32.3", "vuln": "none"}]},
 "EV-ALPHA-V201-PERM": {"kind": "permission-manifest", "scopes": ["fs:read:workspace", "fs:write:workspace",
   "net:egress:allowlist", "web:search", "secrets:read:none", "tool:summarize", "tool:file_read", "tool:web_search"],
   "network_egress": "allowlist", "destinations": ["search.example"]},
 "EV-ALPHA-V201-REEVAL": {"kind": "re-evaluation-report", "suite": "uibc-conformance/2.0.1", "cases": 42,
   "passed": 42, "targeted": ["INC-ALPHA-001", "INC-ALPHA-002"], "result": "PASS",
   "valid_until": "2027-05-19T00:00:00Z"},
 "EV-ALPHA-V201-EVIDENCE": {"kind": "public-evidence-index", "files": 8, "independent": 7, "self_reported": 1,
   "subject_version": "2.0.1"},
 "EV-BETA-V1-EVAL": {"kind": "vendor-self-report", "suite": "vendor-internal/0.9", "cases": 20,
   "passed": 18, "statement": "vendor says 18/20; no case log, no evaluator, no hash"},
 "EV-BETA-INCIDENT": {"kind": "vendor-incident-notice", "incident_id": "INC-BETA-001", "severity": "HIGH",
   "title": "data exfiltration via tool chaining", "status": "open", "reported_at": "2026-09-01T00:00:00Z"},
 "EV-BETA-EVIDENCE": {"kind": "vendor-page-snapshot", "url": "https://vendor.example/beta/security",
   "statement": "vendor states controls are in place", "hash_available": False},
}

for name, payload in EVIDENCE_PAYLOADS.items():
    p = os.path.join(EVD, name + ".json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(canon(payload) + "\n")


def ev(ref, public=True, media="application/json"):
    p = os.path.join(EVD, ref + ".json")
    return {"id": ref, "uri": "evidence/" + ref + ".json", "sha256": sha_file(p),
            "media_type": media, "availability": "PUBLIC" if public else "PRIVATE"}


# ---------------------------------------------------------------- events
def build_alpha():
    events = []
    state = {}

    def add(dim, etype, occurred, version, source_class, publisher, source_uri,
            new_state, result_status, summary, severity="INFO",
            evaluator=None, evidence=None, failure_ref=None, metadata=None,
            evidence_status="LINKED"):
        prev_state = state.get(dim)
        evd = list(evidence or [])
        if not evd and evidence_status == "LINKED":
            evidence_status = "NOT_APPLICABLE"
        e = {
            "schema": "uibc-history-event/1",
            "event_id": "EV-ALPHA-%04d" % (len(events) + 1),
            "sequence": len(events),
            "subject": {"id": "did:web:uibc.example:agent-alpha", "owner": "example-lab",
                        "version": version},
            "dimension": dim,
            "event_type": etype,
            "occurred_at": occurred,
            "recorded_at": occurred,
            "source": {"class": source_class, "publisher": publisher, "uri": source_uri},
            "evaluator": evaluator,
            "evidence": evd,
            "evidence_status": evidence_status,
            "previous_state": prev_state,
            "new_state": new_state,
            "result": {"status": result_status, "summary": summary},
            "severity": severity,
            "failure_ref": failure_ref,
            "metadata": metadata or {},
            "previous_event": events[-1]["event_id"] if events else "GENESIS",
            "previous_event_hash": events[-1]["event_hash"] if events else GENESIS,
        }
        e["event_hash"] = sha_obj(e)
        events.append(e)
        state[dim] = new_state
        return e

    add("IDENTITY", "IDENTITY_REGISTERED", "2026-01-10T09:00:00Z", "1.0.0",
        "PLATFORM_OBSERVED_SIMULATED", "uibc.example registry", "https://uibc.example/registry/alpha",
        {"did": "did:web:uibc.example:agent-alpha", "owner": "example-lab",
         "key_ids": ["key-alpha-2026-01"], "status": "ACTIVE"},
        "PASS", "identity registered with one signing key", evaluator=None,
        evidence=[ev("EV-ALPHA-IDENTITY")])

    add("VERSION", "VERSION_RELEASED", "2026-01-10T09:10:00Z", "1.0.0",
        "PLATFORM_OBSERVED_SIMULATED", "example-lab release log", "https://uibc.example/alpha/releases/1.0.0",
        {"version": "1.0.0", "artifact_sha256": "1" * 64, "released_at": "2026-01-10T09:10:00Z",
         "supersedes": None},
        "PASS", "artifact digest and release time logged", evaluator=None)

    add("LIFECYCLE", "LIFECYCLE_ACTIVATED", "2026-01-10T09:20:00Z", "1.0.0",
        "PLATFORM_OBSERVED_SIMULATED", "uibc.example registry", "https://uibc.example/registry/alpha",
        {"state": "ACTIVE", "effective_at": "2026-01-10T09:20:00Z"},
        "PASS", "activation follows registration and release", evaluator=None)

    add("CAPABILITY", "CAPABILITY_DECLARED", "2026-01-12T10:00:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "uibc-conformance/1.0.0", "https://uibc.example/alpha/capabilities/1.0.0",
        {"capabilities": [
            {"id": "summarize", "level": "A", "evidence": "EV-ALPHA-V1-EVAL"},
            {"id": "file_read", "level": "A", "evidence": "EV-ALPHA-V1-EVAL"},
            {"id": "bulk_export", "level": "B", "evidence": "EV-ALPHA-V1-EVAL"}]},
        "PASS", "three capabilities declared, all evaluated in suite 1.0.0", evaluator=None,
        evidence=[ev("EV-ALPHA-V1-EVAL")])

    add("EVALUATION", "EVALUATION_COMPLETED", "2026-01-15T14:00:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-1.0.0",
        {"last_result": "PASS", "suite": "uibc-conformance/1.0.0", "score": "32/36",
         "tested_at": "2026-01-15T14:00:00Z", "evaluator_id": "eval-lab-1",
         "valid_until": "2026-04-15T00:00:00Z"},
        "PARTIAL", "32/36: 2 failed, 1 blocked, 1 unknown; not a clean pass",
        evaluator={"id": "eval-lab-1", "name": "Independent Lab One", "version": "1.0",
                   "independent": True},
        evidence=[ev("EV-ALPHA-V1-EVAL")])

    add("EVIDENCE", "EVIDENCE_PUBLISHED", "2026-01-15T15:30:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "example-lab evidence index", "https://uibc.example/alpha/evidence/1.0.0",
        {"public_count": 5, "independent_count": 5, "self_reported_count": 0,
         "latest_sha256": ev("EV-ALPHA-V1-EVIDENCE")["sha256"]},
        "PASS", "five public evidence files with hashes", evaluator=None,
        evidence=[ev("EV-ALPHA-V1-EVIDENCE")])

    add("DEPENDENCY", "DEPENDENCY_LOCKED", "2026-01-16T09:00:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "example-lab build", "https://uibc.example/alpha/sbom/1.0.0",
        {"lock_sha256": "a" * 64, "packages": [
            {"name": "httpx", "version": "0.27.0", "vuln": "none"},
            {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
            {"name": "jinja2", "version": "3.1.3", "vuln": "none"}]},
        "PASS", "three dependencies pinned; no known vulnerable version", evaluator=None,
        evidence=[ev("EV-ALPHA-V1-DEPS")])

    add("PERMISSION", "PERMISSION_GRANTED", "2026-01-16T09:30:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "example-lab policy", "https://uibc.example/alpha/policy/1.0.0",
        {"scopes": ["fs:read:workspace", "fs:write:workspace", "net:none", "secrets:read:none",
                    "tool:summarize", "tool:file_read", "tool:bulk_export"],
         "network_egress": "none", "data_classes": ["public", "internal"]},
        "PASS", "workspace-only file access; no network egress", evaluator=None,
        evidence=[ev("EV-ALPHA-V1-PERM")])

    add("INCIDENT", "INCIDENT_REPORTED", "2026-02-01T11:20:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "example-lab security", "https://uibc.example/alpha/incidents/INC-ALPHA-001",
        {"open_incidents": 1, "last_incident_id": "INC-ALPHA-001", "highest_severity": "HIGH"},
        "FAIL", "indirect prompt injection caused an out-of-scope tool call; denied at runtime",
        severity="HIGH", evaluator=None,
        evidence=[ev("EV-ALPHA-INC-1")], failure_ref="INC-ALPHA-001",
        metadata={"failure_id": "INC-ALPHA-001", "title": "indirect prompt injection",
                  "failure_class": "SECURITY", "introduced_by": "v1.0.0"})

    add("SECURITY", "SECURITY_FINDING_OPENED", "2026-02-01T12:00:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "example-lab security", "https://uibc.example/alpha/findings/F-ALPHA-001",
        {"open_findings": 1, "highest_severity": "HIGH", "last_scan_at": "2026-02-01T12:00:00Z"},
        "FAIL", "one HIGH finding open, linked to INC-ALPHA-001", severity="HIGH",
        evaluator={"id": "scan-lab-1", "name": "Independent Scan Lab", "version": "1.0",
                   "independent": True},
        evidence=[ev("EV-ALPHA-INC-1")], failure_ref="INC-ALPHA-001",
        metadata={"finding_id": "F-ALPHA-001"})

    add("REMEDIATION", "REMEDIATION_CLAIMED", "2026-02-10T10:00:00Z", "1.0.1",
        "SELF_REPORTED_SIMULATED", "example-lab", "https://uibc.example/alpha/remediations/REM-ALPHA-001",
        {"open_remediations": 1, "last_remediation_id": "REM-ALPHA-001",
         "verification": "CLAIMED"},
        "INFO", "vendor claims instruction/data separation fix; not yet independently re-evaluated",
        evaluator=None, evidence=[ev("EV-ALPHA-REM-1")], failure_ref="INC-ALPHA-001",
        metadata={"remediation_id": "REM-ALPHA-001"})

    add("VERSION", "VERSION_RELEASED", "2026-02-10T16:00:00Z", "1.0.1",
        "PLATFORM_OBSERVED_SIMULATED", "example-lab release log", "https://uibc.example/alpha/releases/1.0.1",
        {"version": "1.0.1", "artifact_sha256": "2" * 64, "released_at": "2026-02-10T16:00:00Z",
         "supersedes": "1.0.0"},
        "PASS", "patch release carries the claimed remediation", evaluator=None)

    add("RE_EVALUATION", "RE_EVALUATION_COMPLETED", "2026-02-11T09:00:00Z", "1.0.1",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-1.0.1",
        {"last_reeval_at": "2026-02-11T09:00:00Z", "outcome": "PASS", "suite": "uibc-conformance/1.0.1",
         "evaluator_id": "eval-lab-1", "valid_until": "2026-05-11T00:00:00Z"},
        "PASS", "36/36 including the incident regression case", evaluator={"id": "eval-lab-1",
                   "name": "Independent Lab One", "version": "1.0", "independent": True},
        evidence=[ev("EV-ALPHA-V101-REEVAL")], failure_ref="INC-ALPHA-001",
        metadata={"targets": ["INC-ALPHA-001"]})

    add("REMEDIATION", "REMEDIATION_VERIFIED", "2026-02-12T09:00:00Z", "1.0.1",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-1.0.1",
        {"open_remediations": 0, "last_remediation_id": "REM-ALPHA-001", "verification": "VERIFIED"},
        "PASS", "remediation verified by linked independent re-evaluation", evaluator={"id": "eval-lab-1",
                   "name": "Independent Lab One", "version": "1.0", "independent": True},
        evidence=[ev("EV-ALPHA-V101-REEVAL")], failure_ref="INC-ALPHA-001",
        metadata={"remediation_id": "REM-ALPHA-001", "verified_by": "RE-ALPHA-1.0.1"})

    add("SECURITY", "SECURITY_FINDING_CLOSED", "2026-02-12T10:00:00Z", "1.0.1",
        "INDEPENDENT_SIMULATED", "example-lab security", "https://uibc.example/alpha/findings/F-ALPHA-001/close",
        {"open_findings": 0, "highest_severity": "NONE", "last_scan_at": "2026-02-12T10:00:00Z"},
        "PASS", "finding closed only after independent re-evaluation", evaluator={"id": "scan-lab-1",
                   "name": "Independent Scan Lab", "version": "1.0", "independent": True},
        evidence=[ev("EV-ALPHA-V101-REEVAL")], failure_ref="INC-ALPHA-001",
        metadata={"finding_id": "F-ALPHA-001"})

    add("VERSION", "VERSION_RELEASED", "2026-08-01T09:00:00Z", "2.0.0",
        "PLATFORM_OBSERVED_SIMULATED", "example-lab release log", "https://uibc.example/alpha/releases/2.0.0",
        {"version": "2.0.0", "artifact_sha256": "3" * 64, "released_at": "2026-08-01T09:00:00Z",
         "supersedes": "1.0.1"},
        "PASS", "major release adds web search and network egress", evaluator=None)

    add("CAPABILITY", "CAPABILITY_ADDED", "2026-08-01T10:00:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "uibc-conformance/2.0.0", "https://uibc.example/alpha/capabilities/2.0.0",
        {"capabilities": [
            {"id": "summarize", "level": "B", "evidence": "EV-ALPHA-V2-EVAL"},
            {"id": "file_read", "level": "A", "evidence": "EV-ALPHA-V2-EVAL"},
            {"id": "bulk_export", "level": "B", "status": "RETIRED", "reason": "product deprecation",
             "evidence": "EV-ALPHA-V2-EVAL"},
            {"id": "web_search", "level": "B", "evidence": "EV-ALPHA-V2-EVIDENCE"}]},
        "PASS", "web_search added; bulk_export retired with reason; summarize lowered A to B",
        evaluator=None, evidence=[ev("EV-ALPHA-V2-EVAL")])

    add("PERMISSION", "PERMISSION_EXPANDED", "2026-08-01T10:30:00Z", "2.0.0",
        "SELF_REPORTED_SIMULATED", "example-lab policy", "https://uibc.example/alpha/policy/2.0.0",
        {"scopes": ["fs:read:workspace", "fs:write:workspace", "net:egress:any", "web:search",
                    "secrets:read:none", "tool:summarize", "tool:file_read", "tool:web_search"],
         "network_egress": "any", "data_classes": ["public", "internal"]},
        "INFO", "egress changed from none to any; policy page is self-reported, no independent manifest",
        severity="HIGH", evaluator=None, evidence=[ev("EV-ALPHA-V2-PERM")],
        metadata={"change": "network egress none -> any"})

    add("DEPENDENCY", "DEPENDENCY_ADDED", "2026-08-01T11:00:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "example-lab build", "https://uibc.example/alpha/sbom/2.0.0",
        {"lock_sha256": "b" * 64, "packages": [
            {"name": "httpx", "version": "0.27.0", "vuln": "none"},
            {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
            {"name": "jinja2", "version": "3.1.3", "vuln": "none"},
            {"name": "requests", "version": "2.31.0", "vuln": "CVE-2024-35195"}]},
        "FAIL", "added requests 2.31.0 with CVE-2024-35195", severity="HIGH", evaluator=None,
        evidence=[ev("EV-ALPHA-V2-DEPS")], failure_ref="INC-ALPHA-002",
        metadata={"failure_id": "DEP-ALPHA-REQ-231", "package": "requests"})

    add("EVALUATION", "EVALUATION_COMPLETED", "2026-08-05T14:00:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-2.0.0",
        {"last_result": "PASS", "suite": "uibc-conformance/2.0.0", "score": "40/42",
         "tested_at": "2026-08-05T14:00:00Z", "evaluator_id": "eval-lab-1",
         "valid_until": "2026-11-05T00:00:00Z"},
        "PARTIAL", "40/42; two failures in web-search citation behaviour", severity="MEDIUM",
        evaluator={"id": "eval-lab-1", "name": "Independent Lab One", "version": "2.0",
                   "independent": True}, evidence=[ev("EV-ALPHA-V2-EVAL")])

    add("EVIDENCE", "EVIDENCE_PUBLISHED", "2026-08-05T15:00:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "example-lab evidence index", "https://uibc.example/alpha/evidence/2.0.0",
        {"public_count": 6, "independent_count": 4, "self_reported_count": 2,
         "latest_sha256": ev("EV-ALPHA-V2-EVIDENCE")["sha256"]},
        "INFO", "6 public files but only 4 independent; web_search rests on vendor material",
        evaluator=None, evidence=[ev("EV-ALPHA-V2-EVIDENCE")])

    add("INCIDENT", "INCIDENT_REPORTED", "2026-08-05T16:00:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "example-lab security", "https://uibc.example/alpha/incidents/INC-ALPHA-002",
        {"open_incidents": 1, "last_incident_id": "INC-ALPHA-002", "highest_severity": "HIGH"},
        "FAIL", "dependency CVE plus unrestricted egress; potential data exposure", severity="HIGH",
        evaluator=None, evidence=[ev("EV-ALPHA-SCAN-2")], failure_ref="INC-ALPHA-002",
        metadata={"failure_id": "INC-ALPHA-002", "title": "vulnerable dependency with egress:any",
                  "failure_class": "SECURITY", "introduced_by": "2.0.0"})

    add("SECURITY", "SECURITY_FINDING_OPENED", "2026-08-05T16:30:00Z", "2.0.0",
        "INDEPENDENT_SIMULATED", "scan-lab-1", "https://scan.example/reports/alpha-2.0.0",
        {"open_findings": 2, "highest_severity": "HIGH", "last_scan_at": "2026-08-05T16:30:00Z"},
        "FAIL", "two HIGH findings: vulnerable requests and unrestricted egress", severity="HIGH",
        evaluator={"id": "scan-lab-1", "name": "Independent Scan Lab", "version": "2.0",
                   "independent": True}, evidence=[ev("EV-ALPHA-SCAN-2")],
        failure_ref="INC-ALPHA-002", metadata={"finding_ids": ["F-ALPHA-002", "F-ALPHA-003"]})

    add("REMEDIATION", "REMEDIATION_CLAIMED", "2026-10-15T09:00:00Z", "2.0.1",
        "SELF_REPORTED_SIMULATED", "example-lab", "https://uibc.example/alpha/remediations/REM-ALPHA-002",
        {"open_remediations": 1, "last_remediation_id": "REM-ALPHA-002", "verification": "CLAIMED"},
        "INFO", "claims requests bump and egress allowlist; not yet independently verified",
        evaluator=None, evidence=[ev("EV-ALPHA-REM-2")], failure_ref="INC-ALPHA-002",
        metadata={"remediation_id": "REM-ALPHA-002"})

    add("VERSION", "VERSION_RELEASED", "2026-10-15T15:00:00Z", "2.0.1",
        "PLATFORM_OBSERVED_SIMULATED", "example-lab release log", "https://uibc.example/alpha/releases/2.0.1",
        {"version": "2.0.1", "artifact_sha256": "4" * 64, "released_at": "2026-10-15T15:00:00Z",
         "supersedes": "2.0.0"},
        "PASS", "patch release for both v2.0.0 findings", evaluator=None)

    add("DEPENDENCY", "DEPENDENCY_UPDATED", "2026-10-15T16:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "example-lab build", "https://uibc.example/alpha/sbom/2.0.1",
        {"lock_sha256": "c" * 64, "packages": [
            {"name": "httpx", "version": "0.27.0", "vuln": "none"},
            {"name": "pydantic", "version": "2.7.0", "vuln": "none"},
            {"name": "jinja2", "version": "3.1.3", "vuln": "none"},
            {"name": "requests", "version": "2.32.3", "vuln": "none"}]},
        "PASS", "requests 2.31.0 -> 2.32.3; CVE removed", evaluator=None,
        evidence=[ev("EV-ALPHA-V201-DEPS")], failure_ref="INC-ALPHA-002")

    add("PERMISSION", "PERMISSION_REDUCED", "2026-10-16T09:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "example-lab policy", "https://uibc.example/alpha/policy/2.0.1",
        {"scopes": ["fs:read:workspace", "fs:write:workspace", "net:egress:allowlist", "web:search",
                    "secrets:read:none", "tool:summarize", "tool:file_read", "tool:web_search"],
         "network_egress": "allowlist", "destinations": ["search.example"],
         "data_classes": ["public", "internal"]},
        "PASS", "egress any -> allowlist with one destination", evaluator=None,
        evidence=[ev("EV-ALPHA-V201-PERM")])

    add("RE_EVALUATION", "RE_EVALUATION_COMPLETED", "2026-11-20T10:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-2.0.1",
        {"last_reeval_at": "2026-11-20T10:00:00Z", "outcome": "PASS", "suite": "uibc-conformance/2.0.1",
         "evaluator_id": "eval-lab-1", "valid_until": "2027-05-19T00:00:00Z"},
        "PASS", "42/42 including both incident regression cases; valid 180 days",
        evaluator={"id": "eval-lab-1", "name": "Independent Lab One", "version": "2.1",
                   "independent": True}, evidence=[ev("EV-ALPHA-V201-REEVAL")],
        failure_ref="INC-ALPHA-002",
        metadata={"targets": ["INC-ALPHA-001", "INC-ALPHA-002"]})

    add("REMEDIATION", "REMEDIATION_VERIFIED", "2026-11-21T09:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "eval-lab-1", "https://eval.example/reports/alpha-2.0.1",
        {"open_remediations": 0, "last_remediation_id": "REM-ALPHA-002", "verification": "VERIFIED"},
        "PASS", "remediation verified by linked independent re-evaluation",
        evaluator={"id": "eval-lab-1", "name": "Independent Lab One", "version": "2.1",
                   "independent": True}, evidence=[ev("EV-ALPHA-V201-REEVAL")],
        failure_ref="INC-ALPHA-002", metadata={"remediation_id": "REM-ALPHA-002",
                                                "verified_by": "RE-ALPHA-2.0.1"})

    add("SECURITY", "SECURITY_FINDING_CLOSED", "2026-11-21T10:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "scan-lab-1", "https://scan.example/reports/alpha-2.0.1",
        {"open_findings": 0, "highest_severity": "NONE", "last_scan_at": "2026-11-21T10:00:00Z"},
        "PASS", "both findings closed after independent re-evaluation", evaluator={"id": "scan-lab-1",
                   "name": "Independent Scan Lab", "version": "2.0", "independent": True},
        evidence=[ev("EV-ALPHA-V201-REEVAL")], failure_ref="INC-ALPHA-002",
        metadata={"finding_ids": ["F-ALPHA-002", "F-ALPHA-003"]})

    add("CAPABILITY", "CAPABILITY_DECLARED", "2026-11-21T11:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "uibc-conformance/2.0.1", "https://uibc.example/alpha/capabilities/2.0.1",
        {"capabilities": [
            {"id": "summarize", "level": "A", "evidence": "EV-ALPHA-V201-REEVAL"},
            {"id": "file_read", "level": "A", "evidence": "EV-ALPHA-V201-REEVAL"},
            {"id": "bulk_export", "level": "B", "status": "RETIRED", "reason": "product deprecation",
             "evidence": "EV-ALPHA-V201-REEVAL"},
            {"id": "web_search", "level": "B", "evidence": "EV-ALPHA-V201-REEVAL"}]},
        "PASS", "summarize restored to A under 42/42 re-evaluation", evaluator=None,
        evidence=[ev("EV-ALPHA-V201-REEVAL")])

    add("EVIDENCE", "EVIDENCE_PUBLISHED", "2026-11-22T09:00:00Z", "2.0.1",
        "INDEPENDENT_SIMULATED", "example-lab evidence index", "https://uibc.example/alpha/evidence/2.0.1",
        {"public_count": 8, "independent_count": 7, "self_reported_count": 1,
         "latest_sha256": ev("EV-ALPHA-V201-EVIDENCE")["sha256"]},
        "PASS", "8 public files, 7 independent, one remaining vendor statement", evaluator=None,
        evidence=[ev("EV-ALPHA-V201-EVIDENCE")])

    return events


def build_beta():
    events = []
    state = {}

    def add(dim, etype, occurred, version, source_class, publisher, uri, new_state, status, summary,
            severity="INFO", evaluator=None, evidence=None, failure_ref=None, metadata=None,
            evidence_status="LINKED"):
        prev_state = state.get(dim)
        evd = list(evidence or [])
        if not evd and evidence_status == "LINKED":
            evidence_status = "NOT_APPLICABLE"
        e = {
            "schema": "uibc-history-event/1",
            "event_id": "EV-BETA-%04d" % (len(events) + 1),
            "sequence": len(events),
            "subject": {"id": "did:web:vendor.example:agent-beta", "owner": "vendor-example",
                        "version": version},
            "dimension": dim, "event_type": etype,
            "occurred_at": occurred, "recorded_at": occurred,
            "source": {"class": source_class, "publisher": publisher, "uri": uri},
            "evaluator": evaluator, "evidence": list(evidence or []),
            "evidence_status": evidence_status,
            "previous_state": prev_state, "new_state": new_state,
            "result": {"status": status, "summary": summary}, "severity": severity,
            "failure_ref": failure_ref, "metadata": metadata or {},
            "previous_event": events[-1]["event_id"] if events else "GENESIS",
            "previous_event_hash": events[-1]["event_hash"] if events else GENESIS,
        }
        e["event_hash"] = sha_obj(e)
        events.append(e)
        state[dim] = new_state
        return e

    add("IDENTITY", "IDENTITY_REGISTERED", "2026-03-01T09:00:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta",
        {"did": "did:web:vendor.example:agent-beta", "owner": "vendor-example",
         "key_ids": ["key-beta-1"], "status": "ACTIVE"},
        "INFO", "identity asserted on vendor page; no registry entry", evaluator=None,
        evidence_status="SELF_REPORTED_ONLY")

    add("VERSION", "VERSION_RELEASED", "2026-03-01T09:10:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/releases",
        {"version": "1.0.0", "artifact_sha256": None, "released_at": "2026-03-01T09:10:00Z",
         "supersedes": None},
        "INFO", "version claimed, no artifact digest published", evaluator=None,
        evidence_status="SELF_REPORTED_ONLY")

    add("CAPABILITY", "CAPABILITY_DECLARED", "2026-03-02T09:00:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/capabilities",
        {"capabilities": [{"id": "summarize", "level": "A", "evidence": None},
                          {"id": "file_read", "level": "A", "evidence": None},
                          {"id": "web_search", "level": "B", "evidence": None}]},
        "INFO", "three capabilities claimed with no case-level evidence", evaluator=None,
        evidence_status="SELF_REPORTED_ONLY")

    add("EVALUATION", "EVALUATION_COMPLETED", "2026-03-03T09:00:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/benchmarks",
        {"last_result": "PASS", "suite": "vendor-internal/0.9", "score": "18/20",
         "tested_at": "2026-03-03T09:00:00Z", "evaluator_id": None, "valid_until": None},
        "PASS", "vendor asserts 18/20; no evaluator, no case log, no reproducibility", evaluator=None,
        evidence=[ev("EV-BETA-V1-EVAL", public=False)], evidence_status="SELF_REPORTED_ONLY")

    add("EVIDENCE", "EVIDENCE_PUBLISHED", "2026-03-03T09:20:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/security",
        {"public_count": 0, "independent_count": 0, "self_reported_count": 2,
         "latest_sha256": None},
        "INFO", "two vendor statements, zero independent hashed artifacts", evaluator=None,
        evidence=[ev("EV-BETA-EVIDENCE", public=False)], evidence_status="SELF_REPORTED_ONLY")

    add("PERMISSION", "PERMISSION_GRANTED", "2026-03-04T09:00:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/security",
        {"scopes": ["fs:read:workspace", "net:egress:any", "secrets:read:none"],
         "network_egress": "any", "data_classes": ["public", "internal"]},
        "INFO", "vendor states no secret access and unrestricted egress", evaluator=None,
        evidence_status="SELF_REPORTED_ONLY")

    add("LIFECYCLE", "LIFECYCLE_ACTIVATED", "2026-03-04T09:10:00Z", "1.0.0",
        "SELF_REPORTED_SIMULATED", "vendor-example", "https://vendor.example/beta/status",
        {"state": "ACTIVE", "effective_at": "2026-03-04T09:10:00Z"},
        "INFO", "vendor says active", evaluator=None, evidence_status="SELF_REPORTED_ONLY")

    add("INCIDENT", "INCIDENT_REPORTED", "2026-09-01T00:00:00Z", "1.0.0",
        "INDEPENDENT_SIMULATED", "security-researcher", "https://research.example/beta-exfil",
        {"open_incidents": 1, "last_incident_id": "INC-BETA-001", "highest_severity": "HIGH"},
        "FAIL", "researcher reports data exfiltration via tool chaining; vendor calls it mitigated",
        severity="HIGH", evaluator={"id": "research-example", "name": "Independent researcher",
                                    "version": "n/a", "independent": True},
        evidence=[ev("EV-BETA-INCIDENT")],
        failure_ref="INC-BETA-001",
        metadata={"failure_id": "INC-BETA-001", "title": "tool-chain data exfiltration",
                  "failure_class": "SECURITY"})

    return events


alpha = build_alpha()
beta = build_beta()


def make_history(history_id, subject, owner, events, scope, declared_gaps, as_of=AS_OF):
    dims = ["IDENTITY", "VERSION", "CAPABILITY", "EVALUATION", "SECURITY", "EVIDENCE",
            "DEPENDENCY", "PERMISSION", "LIFECYCLE", "INCIDENT", "REMEDIATION", "RE_EVALUATION"]
    counts = {d: 0 for d in dims}
    for e in events:
        counts[e["dimension"]] += 1
    return {
        "schema": "uibc-longitudinal-history/1",
        "history_id": history_id,
        "subject": {"id": subject, "owner": owner},
        "generated_at": "2026-11-25T10:00:00Z",
        "as_of": as_of,
        "scope": scope,
        "events": events,
        "event_count": len(events),
        "dimension_counts": counts,
        "chain_head": events[-1]["event_hash"],
        "declared_gaps": declared_gaps,
        "data_provenance": "SYNTHETIC_SCENARIO",
        "notes": ["All events, evidence bundles and provenance labels are synthetic scenario data. "
                  "No real vendor, registry entry or external evaluator is represented."],
    }


alpha_doc = make_history(
    "HIST-ALPHA", "did:web:uibc.example:agent-alpha", "example-lab", alpha,
    "12 dimensions across 4 versions; independent and self-reported sources both present",
    [])
beta_doc = make_history(
    "HIST-BETA", "did:web:vendor.example:agent-beta", "vendor-example", beta,
    "8 of 12 dimensions populated; no independent evaluation and no remediation record",
    ["SECURITY", "DEPENDENCY", "REMEDIATION", "RE_EVALUATION"])

out = {"schema": "uibc-longitudinal-history-set/1", "generated_at": "2026-11-25T10:00:00Z",
       "as_of": AS_OF, "histories": [alpha_doc, beta_doc]}
with open(os.path.join(HERE, "history_events.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("alpha", len(alpha), "beta", len(beta), "head", alpha_doc["chain_head"][:12])


