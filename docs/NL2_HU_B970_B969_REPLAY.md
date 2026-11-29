# B970 — B969 native source results and read-only replay

B969 commit 0c579b75b0e55be75c7832e8abf5700e413fbe47, native workflow [46314431613](https://github.com/tetracycline/poker-trainer/actions/runs/46314431613) and full audit [46314431549](https://github.com/tetracycline/poker-trainer/actions/runs/46314431549) completed successfully. All four native job logs show one GTO continuation and zero NL2 locked continuations. Four ZIPs independently downloaded and their SHA-256 matched artifact metadata. Raw job/result inspection: all four use CO_BB original x b50 c boundary, pot 1100, stack 9475 in source units. Raw convergence gaps 0.353906%, 0.394262%, 0.380206%, 0.391975% respectively. No new native flop.

| Flop/turn | GTO gap % | local OOP b33 combos | local IP call vs b33 | local OOP b50 combos | rank92 extracted zero reach | rank93 extracted zero reach |
|---|---:|---:|---:|---:|---:|---:|
| 7h6h2c/Ac | 0.353906 | 103 | 197 | 0 | 12 | 12 |
| 7h6h2c/Ad | 0.394262 | 138 | 189 | 0 | 12 | 12 |
| 8h7h3c/Ac | 0.380206 | 69 | 214 | 0 | 12 | 12 |
| 8h7h3c/Ad | 0.391975 | 148 | 202 | 0 | 12 | 12 |

The local turn counts are independently computed from raw action-major strategy arrays using the existing maximum/40%+70% acceptance rule; they are not sequential two-seat proof. Rank92's local turn b33 does not establish full-history legal pairs. All 96 extracted rank/river records across rank92 and rank93 report ZERO_JOINT_REACH. Rank94 has **zero extracted river rows**, not 48 negative tests. No NL2 node-lock or b50 assessment is justified. The B970 read-only workflow compares the original root receipt/hash, actual source route, pot/stack and raw turn output using the established full-street reach function, then prepares a detached candidate containing the four original ZIPs and receipts only after full audit. No native solves or ref update in this workflow. Archive acceptance awaits completed B970 audit. Do not repeat these four native jobs or expand the same high-turn sweep without distinct new evidence.

Current frozen registry and weights independently joined by model_id: 158 CERT, 234 APPROX, 392 models, 84.700987% model-node opportunity coverage, 30 remaining at or above 0.2%/hand. No promotions, locks, or nonpolarized additions. The coverage is not unique observed dealt hands. The next feasible high-priority candidate must be established independently; no blind dispatch from the above local counts.
