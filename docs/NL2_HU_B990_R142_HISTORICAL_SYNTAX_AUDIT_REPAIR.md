# B990 — repair B989 historical syntax audit without native reruns

Parent: 1ecae3e30812580415332e2c69a7ae60be4d6556. PR #2 observed open draft, unmerged, exact authorized head branch; no active run among the 30 most recent branch runs when read.

## Observed results
- [B989 full batch audit](https://github.com/tetracycline/poker-trainer/actions/runs/46488972435): success.
- [B989 source review](https://github.com/tetracycline/poker-trainer/actions/runs/46488972498): failure, job 142096060346. The downloaded archives, immutable solver pin and wrapper prechecks preceding the generator loop did not raise; the source audit did **not** complete. Python 3.11 failed at line 72 of the audit script while parsing a historical generator, reporting an unterminated string at line 82 of that historical source. No review artifact was uploaded. This is a source-audit failure, not a native solve failure.
- Current authoritative registry Git blob 59d02d3c7b5ed05515ec94bc1753300264598346 independently parsed: 158 CERT / 234 APPROX; weight total 1.5293188403; modeled opportunity coverage 84.700987%; 30 APPROX at or above 0.2% per-hand estimated opportunity. No actual distinct-hand coverage claim.

## Repair
Historical source bytes remain unchanged. The reviewer records each blob SHA, raw-byte SHA-256, parse status and precise syntax error, with lexical-only matching lines kept separately. Invalid Python is not a negative proof of runtime overlap; it remains unresolved. All 33 generator rows must still be accounted for; successful AST review is static-only. A synthetic regression fixture checks both parseable and broken input. Existing checks on archives, source pins, job actor and board, and other workflow callsites remain in place. The workflow runs source-only; it does not import or execute historic solver code.

No new native job, CERT promotion, measured lock or b50 addition. Dispatch remains false. This repairs the audit crash, not the remaining dynamic history uncertainty; B990 independent CI has not been accepted. No other branch, merge, or force update.
