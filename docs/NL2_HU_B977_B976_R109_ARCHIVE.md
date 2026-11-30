# B977 — exact rank109 B976 native negatives, no re-solve

B976 [native run 46349798318](https://github.com/tetracycline/poker-trainer/actions/runs/46349798318) and [full audit 46349798281](https://github.com/tetracycline/poker-trainer/actions/runs/46349798281) completed success on 0f48076b5cc659cefc92f5c9741c5636245b584a. Both matrix jobs executed and replayed saved outputs. Downloaded both raw artifacts, independently checked ZIP SHA-256 and integrity. Four native GTO jobs completed; none is a CERT-eligible board.

| Exact flop/turn/river | Flop GTO exploitability % | Subgame GTO exploitability % | Parent compatible pairs | River strict legal hero combos | River GTO pairs | Displayed GTO target combos |
|---|---:|---:|---:|---:|---:|---:|
| 9h5h2h/4c/7d | 0.436520 | 0.420839 | 3373 | 0 | 0 | 0 |
| 9h5h3c/4h/7d | 0.496965 | 0.436850 | 995 | 6 | 195 | 0 |

Both skipped NL2 lock because the displayed GTO target never had a physical-pair witness. The second has positive generic GTO reach, not zero joint reach, but no target action/class combo. Do not convert either into a two-policy negative or CERT; no 50%-pot comparison was established. First artifact 15345208976 SHA-256 6b73a749c61a43120526c79dec756d2c81fa2a2d19da7b79543c645fce7e8966; second 15345423888 SHA-256 7c2f7d4072f37a148dae4f3eaafcf613d4caef4c4d4cd6d5b610d0023069c39b.

B977 rechecks the frozen original root and subgame inputs, actor, exact 650→1626 pot and 9262/1626 river SPR, source ZIP/inner SHA, GTO policies, exact rendered action/class and both job receipts. No driver or build. After independent audit, prepares a detached archive commit for later expected_sha fast-forward; never updates the ref itself. No global rank109 exhaustion claim. Do not re-run these four native jobs. Rank114 was already screened in B946/B947: five archived paired roots, zero weighted exported x-x boundary witnesses. Rank115 B948 has three historical collision leads; no new eligible dispatch inferred here. No additional broad historical scan or new native candidate without positive exact ingress.

Rejoined 392 frozen weights with current registry (blob 59d02d3c7b5ed05515ec94bc1753300264598346, weights 7519db4affc935040f07d455e090ce9d3bc07138): 158 CERT / 234 APPROX / 0 EST, modeled node opportunity coverage 84.700987%, 30 high-frequency APPROX >=0.2%/hand. No formal promotion, lock or half-pot addition. B977 pending independent audit. PR #2 remains open draft; no merge or force push.
