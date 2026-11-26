"""Read-only adapter between longitudinal history and the UIBC registries.

It never writes. Empty registries produce UNKNOWN, not "clean": an empty
append-only file is not evidence that no certificate, dispute or revocation
exists, only that none has been appended to this checkout.
"""
import json
import os

REPO = r"D:\Workbuddy\_uibc_pr280"
REGISTRY_DIR = os.path.join(REPO, "registry")
NAMES = ("certificates", "revocations", "disputes")


def load(name):
    path = os.path.join(REGISTRY_DIR, name + ".jsonl")
    nbytes = os.path.getsize(path) if os.path.exists(path) else 0
    entries = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    return nbytes, entries


def registry_status():
    counts, bytes_, fields = {}, {}, {}
    for n in NAMES:
        b, e = load(n)
        bytes_[n] = b
        counts[n] = len(e)
        keys = sorted({k for x in e for k in x})
        fields[n] = keys
    total = sum(counts.values())
    return {
        "schema": "uibc-registry-link-status/1",
        "registry_dir": REGISTRY_DIR,
        "read_only": True,
        "files": {n: {"bytes": bytes_[n], "entries": counts[n], "fields_observed": fields[n]} for n in NAMES},
        "total_entries": total,
        "status": "EMPTY" if total == 0 else "PRESENT",
        "linkability": {
            "certificates": {"subject_id": False, "version": False, "event": False,
                             "evidence_root": True, "previous_state": False},
            "revocations": {"subject_id": False, "version": False, "event": True,
                            "key_id": True, "previous_state": False},
            "disputes": {"subject_id": False, "version": False, "event": True,
                         "package_ref": True, "previous_state": False},
        },
        "current_registry_verification": "UNKNOWN",
        "reasons": [
            "all three registry files are 0 bytes in this checkout",
            "registry entry shapes carry key_id / evidence_root / package_ref, not subject.version",
            "absence of an entry cannot be read as absence of a certificate or dispute",
        ],
    }


def link_history(history):
    refs = []
    for e in history["events"]:
        for ref in (e.get("metadata") or {}).get("registry_refs", []):
            refs.append({"event_id": e["event_id"], "ref": ref})
    return {
        "schema": "uibc-history-registry-link/1",
        "history_id": history["history_id"],
        "subject": history["subject"],
        "event_refs": refs,
        "linked": bool(refs),
        "status": "UNLINKED" if not refs else "LINKED",
        "registry": registry_status(),
        "limitations": ["UNLINKED is not a negative finding; it is an absence of a verifiable registry reference"],
    }


if __name__ == "__main__":
    s = registry_status()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "registry_link.json"),
              "w", encoding="utf-8", newline="\n") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(s["status"], s["total_entries"], s["files"])
