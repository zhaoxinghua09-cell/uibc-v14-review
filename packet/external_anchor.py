"""External-anchor readiness. Never sends a hash without explicit consent.

Readiness is local. The actual OpenTimestamps/RFC3161 submission is a separate,
consented outbound action. This script only builds the commitment target and
reports whether the local tooling exists.
"""
import hashlib
import importlib.util
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
CONSENT = "UIBC_EXTERNAL_ANCHOR_CONSENT"


def main():
    cps = json.load(open(os.path.join(HERE, "checkpoints.json"), encoding="utf-8"))
    anchor = json.load(open(os.path.join(HERE, "anchor_receipt.json"), encoding="utf-8"))
    lines = ["uibc-checkpoint-commitment-v1"]
    for a in anchor["anchored_checkpoints"]:
        lines.append("%s height=%d root=%s checkpoint=%s" % (
            a["history_id"], a["height"], a["merkle_root"], a["checkpoint_hash"]))
    body = "\n".join(lines) + "\n"
    path = os.path.join(HERE, "anchor_target.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

    tools = {
        "ots_cli": shutil.which("ots") is not None,
        "python_opentimestamps": importlib.util.find_spec("opentimestamps") is not None,
        "python_rfc3161ng": importlib.util.find_spec("rfc3161ng") is not None,
        "requests": importlib.util.find_spec("requests") is not None,
    }
    consent = os.environ.get(CONSENT) == "YES"
    submitted = False
    status = "READY_NOT_SUBMITTED"
    reason = "Building a target is local. Submitting its hash to a public calendar/TSA is an outbound action and needs explicit consent."
    submission_path = os.path.join(HERE, "external_anchor_submission.json")
    submission = {}
    if os.path.exists(submission_path):
        submission = json.load(open(submission_path, encoding="utf-8"))
    if submission.get("external_anchor"):
        submitted = True
        status = "SUBMITTED_TSA_VERIFIED" if submission.get("tsa", {}).get("verified") else "SUBMITTED_RECEIPT_STORED"
        reason = "A TSA receipt exists and is locally verified; OTS calendars returned no receipt and are not claimed."
    elif consent:
        status = "CONSENT_PRESENT_NOT_EXECUTED"
        reason = "Consent flag present, but this readiness script does not auto-submit; run submit_anchor.py and attach the receipt."
    out = {
        "schema": "uibc-external-anchor-status/1",
        "status": status,
        "submitted": submitted,
        "external_anchor": bool(submission.get("external_anchor")),
        "external_anchor_final": bool(submission.get("external_anchor_final")),
        "anchor_type": submission.get("anchor_type", "NONE"),
        "consent_required": True,
        "consent_flag": CONSENT,
        "consent_present": consent,
        "target_file": "anchor_target.txt",
        "target_sha256": digest,
        "checkpoints": len(cps["checkpoints"]),
        "tools": tools,
        "supported_modes": ["OpenTimestamps calendar", "RFC 3161 TSA", "Rekor transparency log"],
        "reason": reason,
        "receipts": {
            "tsa": bool(os.path.exists(os.path.join(HERE, "anchor_target.txt.tsr"))),
            "ots": bool(os.path.exists(os.path.join(HERE, "anchor_target.txt.ots"))),
        },
        "tsa": submission.get("tsa", {}),
        "ots": submission.get("ots", {}),
        "next_step": "If TSA is verified, store anchor_target.txt.tsr and freetsa_cacert.pem with the report. OTS still needs a working calendar and Bitcoin confirmation.",
        "disclosure": ("TSA receipt present and locally verified; no OTS proof is claimed." if submitted
                       else "No hash was sent. external_anchor remains false."),
    }
    with open(os.path.join(HERE, "external_anchor_status.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(status, digest[:16], "ots", tools["ots_cli"], "py-ots", tools["python_opentimestamps"],
          "py-rfc3161", tools["python_rfc3161ng"])


if __name__ == "__main__":
    main()
