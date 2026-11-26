# UIBC Longitudinal Trust History v1.4

An append-only, replayable event history over 12 dimensions. It records verifiable change, derives a current view only from the latest independent and fresh evaluation, and keeps failures after they are fixed. v1.4 adds a 22-platform competitor matrix, an 18-item best-practice adoption table, Merkle checkpoints, a verified RFC3161 TSA anchor, a user-owned threshold policy, an OpenTelemetry admission bridge, a CI gate, a failure-to-regression pack, and a PDF report.

## Files

| File | Role |
|---|---|
| `00_UIBC纵向信任历史_v1.md` | Audit, model, current-state rules, comparisons, limits |
| `交付验收单_v1.4.md` | Final acceptance sheet, checks, hashes, open items |
| `final_audit_v14_clean.log` | Full v1.4 rerun log, TSA verification included |
| `history_rules.json` | 12 dimensions, event model, 7 comparisons, H01–H13, registry/API contracts |
| `uibc-history-event.schema.json` | One event |
| `uibc-longitudinal-history.schema.json` | History bundle |
| `build_history.py` | 32-event alpha + 8-event beta + hashed evidence bundles |
| `history_events.json` | Two histories with chained events |
| `history_engine.py` | Verify, replay, snapshot, compare, failures, current view, report |
| `history_report.json` | Current view, risk, 9 comparison records, failure register |
| `history_lint.py` | Schema, H01–H13, 5 negative cases |
| `history_validation.json` | 11 checks, negative detections, metrics |
| `registry_adapter.py`, `registry_link.json` | Read-only registry status: empty = UNKNOWN |
| `history_api.py`, `history_api_selftest.json` | Read-only function API, 10/10 self-test |
| `history_api_contract.json` | API envelope and forbidden operations |
| `render_example.py`, `example_report.md` | Human-readable alpha report |
| `report_template.md` | Report template |
| `build_history_visual.py`, `history.html`, `preview.png`, `history.pdf` | Single-page v1.4 visual and PDF |
| `competitive_research.md` / `.json` | 22 platforms + 3 standards, public-doc claims only |
| `competitive_lint.py`, `competitive_validation.json` | 9/9 matrix integrity checks |
| `build_checkpoints.py`, `checkpoints.json` | 5 Merkle checkpoints (every 8 events) |
| `anchor_receipt.json`, `anchor_status.json` | Local synthetic anchor; external=false |
| `checkpoint_lint.py`, `anchor_validation.json` | 15/15 checks, N06 + N07 known limitation |
| `external_anchor_submission.json`, `anchor_target.txt.tsr`, `freetsa_cacert.pem` | RFC3161 TSA receipt, verified; serial 177833467 |
| `verify_tsa.py` | Verify imprint, CMS signature and direct issuer chain |
| `risk_policy.example.json`, `risk_policy.py`, `risk_policy_result.json` | User-owned thresholds; ALLOW_WITH_DISCLOSURE / DENY |
| `uibc_gate.py`, `gate_result.json`, `ci_gate_example.yml` | CI gate: exit 0 allow / 1 deny / 2 unknown, 6/6 |
| `regression_pack.py`, `regression_cases.jsonl`, `regression_pack_result.json` | 12 review cases; never changes current status, 6/6 |
| `best_practice_adoption.json` | 18 best practices: 7 adopted / 5 partial / 6 not adopted |
| `external_anchor.py`, `external_anchor_status.json` | Anchor status: SUBMITTED_TSA_VERIFIED |
| `external_review/REQUEST.md`, `external_review/receipt_template.json` | Review request and receipt schema; no receipt yet |
| `external_review/dispatch_status.json`, `external_review/delivery_record.json` | Package sent via Muse channel; 0 receipt |
| `external_review/UIBC_v1.4_外审包_20261126.zip` | 83-file runnable review packet (sha256 6cc95e09...) |
| `otel_spans.example.jsonl`, `otel_bridge.py`, `telemetry_bridge_result.json` | OTel GenAI admission gate, 6/6 |
| `evidence/` | Synthetic evidence bundles, hashes referenced by events |
| `external_review/packet.md` | R1–R21 (no receipt) |

## Reproduce

```bat
python build_history.py
python history_engine.py
python history_lint.py
python registry_adapter.py
python render_example.py
python history_api.py
python build_checkpoints.py
python checkpoint_lint.py
python risk_policy.py
python uibc_gate.py --selftest
python regression_pack.py
python otel_bridge.py
python competitive_lint.py
python external_anchor.py
python verify_tsa.py
python build_history_visual.py
```

Expected: alpha 32 events / beta 8; 11/11 checks; 5/5 negative cases; API 10/10; registry 0 entries / UNKNOWN; checkpoints 5 / 15/15; policy ALLOW_WITH_DISCLOSURE / DENY; gate 6/6; regression 12 cases / 6/6; OTel 6/6; competitive 9/9; TSA verified; external_anchor=true.

## Read the result

- `VERIFIED_PASS_CURRENT` only means the latest evaluation is independent, hashed, fresh and PASS. A PASS in v1.0.0 is `HISTORICAL_ONLY_STALE` at as_of 2026-11-25.
- `lifetime_failures` includes verified-fixed failures. Fixes do not erase incidents.
- `SELF_REPORTED_ONLY` cannot be promoted by counting events or by relabelling the source.
- Comparison verdicts are per-dimension. There is no overall trust score.
- `UNLINKED` history + empty registry = `UNKNOWN`, not clean.

## Boundaries

- All histories, evidence and provenance labels are synthetic.
- Chain integrity is internal; the local checkpoint + anchor receipt catches a rewrite only when the receipt itself is not changed. N07 confirms that a rewritten local receipt is undetectable by local checking alone. The RFC3161 TSA receipt (serial 177833467) binds `anchor_target.txt` to an external time; its signature and direct issuer chain verify with `verify_tsa.py`. OTS calendars returned 404, so no OTS proof is claimed.
- The competitor matrix records vendor-published claims, not independently benchmarked performance.
- No repository was created or modified; nothing published.
- External review request and receipt schema exist, but no external reviewer has returned a receipt; do not call this externally reviewed.
