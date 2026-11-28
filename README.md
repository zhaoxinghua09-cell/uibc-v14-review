# UIBC Longitudinal Trust History v1.4 — Public Review Packet

**Status: `REFUSE` / `can_stake_new=False`.** This repository is a runnable review packet, not a certification and not an external endorsement.

UIBC is an append-only, replayable event history over 12 dimensions. v1.4 contains 40 events, 2 histories, 5 Merkle checkpoints, a verified RFC3161 TSA timestamp, an 18-item best-practice table, and a research snapshot of 30 platforms plus 3 standards in `research/`. The runnable `packet/` is the original 22-platform 82-file snapshot; `research/` is the later 30-platform expansion and does not alter the packet hash. The point is not to produce a trust score. The point is to keep verifiable change, preserve failures after they are fixed, and prevent an old PASS from being reused as a current PASS.

Current alpha state is `VERIFIED_PASS_CURRENT`, event `EV-ALPHA-0028`, v2.0.1, 42/42, `valid_until 2027-05-19`. Beta is `SELF_REPORTED_ONLY`, vendor 18/20, no evaluator, no case log, no validity date, with one HIGH incident still `OPEN`.

## Why the verdict is REFUSE

The internal checks pass. The external gates do not.

| Gate | State | Evidence |
|---|---|---|
| Internal six-command suite | **PASS** | 11/11 history, 15/15 checkpoint, 6/6 gate, 9/9 competitor, 12 regression cases / 6/6, TSA 3/3 |
| Live citation probe | **PASS** | 66/66 URLs in the 30-platform `research/` corpus returned 2xx on 2026-11-28; network-dependent, rerun to confirm |
| Self-contained visual | **PASS** | `research/history.html`: `svg=1`, external loadable resources `=0` |
| External AI full execution | **FAIL** | One external model reviewed 21 claim summaries as text only: 17 PASS / 4 NA / 0 FAIL. It did not execute any script. Text review is not E1. |
| Independent outsider fresh clone | **FAIL (independence)** | Muse returned a six-command receipt: `overall_pass=true`, packet 82/82, all exits 0. But the receipt declares the reviewer is the owner's advisor and `independent_of_author=false`; it is not a non-collaborator receipt. |
| Expert sign-off | **FAIL** | No expert has signed the six-step `signed_at` record. |
| Overall | **REFUSE** | `can_stake_new=False` |

The honest summary is: **internally reproducible, 30-platform research with 66/66 live citations, visual self-contained; Muse ran six commands but is the owner's advisor, not independent; external AI only text; expert not signed. Therefore the artifact has not passed pre-release review.**

## Run it

Requirements: Python 3.9+, `git`, and the four packages in `packet/requirements.txt` (`jsonschema`, `cryptography`, `pyasn1`, `rfc3161ng`).

Windows PowerShell:

```powershell
git clone https://github.com/zhaoxinghua09-cell/uibc-v14-review.git
cd uibc-v14-review
python -m pip install -r packet/requirements.txt
pwsh ./RUN_MINIMAL.ps1
```

Linux / macOS:

```bash
git clone https://github.com/zhaoxinghua09-cell/uibc-v14-review.git
cd uibc-v14-review
python3 -m pip install -r packet/requirements.txt
bash ./RUN_MINIMAL.sh
```

The runner writes `receipt.json` in the repository root. It records each command's exit code, duration, stdout/stderr, and the product bytes it observed. It also verifies `PACKET_MANIFEST.sha256`.

Expected results:

- `history_lint.py` → `11/11 checks passed`
- `checkpoint_lint.py` → `15/15`
- `uibc_gate.py --selftest` → `6/6`
- `competitive_lint.py` → `9/9`
- `regression_pack.py` → `"cases": 12`, `"selftest": "PASS"`, `"can_change_current_status": false`
- `verify_tsa.py` → `imprint True`, `signature True`, `chain True`, serial `177833467`

If any command exits non-zero, `overall_pass` is `false`. Do not edit the output into a PASS.

## What a receipt does and does not mean

A receipt means **you ran these six commands on this packet and got these results**. It does not mean UIBC is certified, validated, or endorsed. It does not cover the rest of the 82-file packet, the 22-platform matrix, the live-link probe, the PDF, or any claim not exercised by the six commands.

For an outsider receipt, fill in `operator`, `affiliation`, and `independent_of_author`. If you are the author or a collaborator, set `same_operator=true`; the run is still useful as portability evidence, but it is not E2.

The built-in runner leaves those fields empty on purpose. It will not invent an identity.

## Layout

- `packet/` — the 82-file v1.4 review snapshot. Original packet ZIP SHA-256: `e797e0c0c872b3544440d317432300c712d228a19f9f7e492b78a581798d4690`.
- `research/` — the 30-platform + 3-standard research snapshot: `competitive_research.md` / `.json`, `competitive_validation.json` (9/9), `links_probe_20261128.json` (66/66), `history.html` (svg=1, external=0), and `preview.png`. This is additive; it does not replace or re-hash `packet/`.
- `PACKET_MANIFEST.sha256` — per-file SHA-256 over the extracted snapshot.
- `RUN_MINIMAL.ps1` / `RUN_MINIMAL.sh` — thin wrappers.
- `run_minimal.py` — cross-platform runner and receipt writer.
- `RELEASE_STATUS.md` — gate-by-gate status and exact limits.
- `RECEIPT_TEMPLATE.json` — receipt shape for a reviewer who does not use the runner.
- `extras/external_text_review_receipt_20261126.json` — the text-only external model review; explicitly not an execution receipt.
- `extras/second_machine_rerun_20261126.log` — a second Windows machine’s six-command run; portability evidence, not independence.
- `NOTICE.md`, `SECURITY.md` — rights and reporting.

The packet's own `packet/README.md` records the state at snapshot time, including “no repository was created or modified; nothing published.” That sentence describes the packet snapshot, not this repository. This repository is the public release wrapper created afterward.

## Scope and limits

- All histories, evidence, and provenance labels are synthetic.
- Chain integrity is internal. A local checkpoint catches a full rewrite only when the anchor receipt itself is not also rewritten. N07 records that boundary.
- The RFC3161 TSA binds `anchor_target.txt` to an external time; `verify_tsa.py` checks imprint, CMS signature, and direct issuer chain. OTS calendars returned 404, so no OTS/Bitcoin proof is claimed.
- The `research/` matrix records vendor-published claims, not independently benchmarked performance. There is no overall score and no “beats every platform” claim.
- No production trace, no paid tenant, no independent benchmark, no independent expert signature, and no international-organization submission are included.
- The `uibc-core` registry remains `DRIFT` (latest check 2026-11-28: repo 0.5.6 / registered 0.5.5), so no new IP standing is asserted.

## Citation

Zhao Xinghua (Steven Zhao), *UIBC Longitudinal Trust History v1.4 — Public Review Packet*, 2026-11-26. `https://github.com/zhaoxinghua09-cell/uibc-v14-review`.

If you cite a result, cite the exact command and exit code from your own `receipt.json`, not this README.
