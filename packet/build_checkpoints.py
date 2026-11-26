import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GENESIS = "0" * 64


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_obj(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def merkle_root(leaves):
    if not leaves:
        return GENESIS
    level = list(leaves)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest()
                 for i in range(0, len(level), 2)]
    return level[0]


def make_checkpoints(history, size=8):
    events = history["events"]
    out = []
    prev_root = GENESIS
    for end in range(size, len(events) + 1, size):
        batch = events[end - size:end]
        cp = {
            "schema": "uibc-history-checkpoint/1",
            "checkpoint_id": "CK-%s-%02d" % (history["history_id"].replace("HIST-", ""), len(out) + 1),
            "history_id": history["history_id"],
            "height": end,
            "first_event": batch[0]["event_id"],
            "last_event": batch[-1]["event_id"],
            "last_event_hash": batch[-1]["event_hash"],
            "event_hashes": [e["event_hash"] for e in batch],
            "merkle_root": merkle_root([e["event_hash"] for e in batch]),
            "previous_checkpoint_root": prev_root,
            "created_at": batch[-1]["recorded_at"],
            "anchor": {"type": "LOCAL_SYNTHETIC", "external": False,
                       "ref": "anchor_receipt.json"},
        }
        cp["checkpoint_hash"] = sha_obj(cp)
        out.append(cp)
        prev_root = cp["merkle_root"]
    return out


def main():
    doc = json.load(open(os.path.join(HERE, "history_events.json"), encoding="utf-8"))
    all_cp = []
    for h in doc["histories"]:
        all_cp.extend(make_checkpoints(h))
    latest = {}
    for cp in all_cp:
        latest[cp["history_id"]] = cp
    anchor = {
        "schema": "uibc-anchor-receipt/1",
        "mode": "LOCAL_SYNTHETIC",
        "external_anchor": False,
        "verifiable_by_third_party": False,
        "statement": "Demo anchor receipt. It binds checkpoints locally but has no OpenTimestamps, Rekor or RFC 3161 external proof.",
        "anchored_checkpoints": [
            {"history_id": h, "height": cp["height"], "merkle_root": cp["merkle_root"],
             "checkpoint_hash": cp["checkpoint_hash"], "last_event_hash": cp["last_event_hash"]}
            for h, cp in latest.items()
        ],
    }
    status = {
        "schema": "uibc-anchor-status/1",
        "checkpoints": len(all_cp),
        "latest": {h: {"height": cp["height"], "root": cp["merkle_root"]} for h, cp in latest.items()},
        "external_anchor": False,
        "status": "UNANCHORED_EXTERNAL",
        "note": "A full rewrite can be made internally consistent. This anchor detects it only if the attacker cannot change the anchor receipt; because the receipt is local and synthetic, it cannot prove that.",
    }
    for name, obj in [("checkpoints.json", {"schema": "uibc-history-checkpoints/1", "checkpoints": all_cp}),
                      ("anchor_receipt.json", anchor), ("anchor_status.json", status)]:
        with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print("checkpoints", len(all_cp), "alpha latest", latest["HIST-ALPHA"]["merkle_root"][:16])


if __name__ == "__main__":
    main()
