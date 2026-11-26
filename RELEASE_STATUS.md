# UIBC v1.4 — Release Review Status

**Verdict: `REFUSE` / `can_stake_new=False`.** Public availability does not change the verdict. It creates the conditions for an independent run; it does not supply the independent receipt.

- Release date: 2026-11-26
- Artifact: UIBC Longitudinal Trust History v1.4
- Packet snapshot: 82 files, original ZIP SHA-256 `e797e0c0c872b3544440d317432300c712d228a19f9f7e492b78a581798d4690`
- Packet identity: `UIBC-EXT-20261126-01`

## Gate table

| Gate | Result | What was actually done | What is still missing |
|---|---|---|---|
| S — internal self-proof | **PASS** | Six commands, full stdout, exit codes, durations, product bytes; no empty fast-exit run | Nothing at the internal layer |
| E0 — exit code is not execution | **PASS** | Each command produced stdout and/or files; a 23 ms empty run would fail the rule | None for the six commands |
| E1 — external AI full run | **FAIL** | One external model reviewed a 21-claim text summary: 17 PASS / 4 NA / 0 FAIL; receipt self-labelled `TEXT_ONLY_BRIEF` and `cannot_substitute_muse=true` | No external AI has executed the six commands and returned raw output |
| E2 — independent outsider fresh clone | **FAIL** | This public repository is cloneable and includes a receipt writer | No outsider has returned a receipt; state is `SENT_AWAITING_RECEIPT` / receipt count 0 |
| E3 — citation links reachable | **PASS** | 61/61 URLs in the markdown + JSON corpus returned 2xx on 2026-11-26 after retries | Network-dependent; a later probe may differ |
| E4 — visual self-contained | **PASS** | `history.html` and the review board both report `svg=1`, external loadable resources `=0`; PDF is 6 pages | None at the visual layer |
| E5 — GitHub external reality | **FAIL for this artifact; wider program incomplete** | The v1.4 packet is now a public repo (`uibc-v14-review`), but the author controls it and no non-collaborator has returned a clone receipt; the wider program read 254 repositories, structural 254/254, executable 61/61, about 36 qualified | A strictly unknown third-party runner remains an empty seat |
| E6 — external execution scope | **PASS (wording)** | The text review is labelled text-only; no “validated / certified / endorsed by” claim is made | External execution itself is still absent |
| X — expert sign-off | **REFUSE** | No expert signature exists | Six-step `signed_at` by the expert, in person |
| IO — international-organization submission | **N/A** | This is not an ITU / W3C / IETF submission package | A separate IO0–IO7 package would be required |

## Standing check

`ADMISSION=REFUSE`, `EXTERNAL=REFUSE`, `can_stake_new=False`.

The `uibc-core` registry is `DRIFT`: repository 0.5.5 versus registered 0.4.2. No new IP standing is asserted until that is resolved.

## Portability evidence

The same packet was re-run on a second Windows machine on 2026-11-26: history 11/11, checkpoint 15/15, gate 6/6, competitor 9/9, regression 12 cases / 6/6, TSA 3/3. A second machine proves portability, not independence. It is not E2.

## Exact prohibition

Do not write any of the following:

- “externally reviewed”
- “certified”
- “validated by an independent evaluator”
- “OTS/Bitcoin confirmed”
- “beats all competitors”
- “passed pre-release review”

The accurate sentence is: **internally reproducible, 61/61 citations live, visual self-contained; external AI text-only, outsider receipt 0, expert unsigned; therefore REFUSE.**
