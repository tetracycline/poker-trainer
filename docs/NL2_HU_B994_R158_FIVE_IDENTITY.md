# B994 — B993 completed gate; five new rank158 static positives

B993 [source PASS](https://github.com/tetracycline/poker-trainer/actions/runs/46531154488), [full audit PASS](https://github.com/tetracycline/poker-trainer/actions/runs/46531154501), both at 396befc323ca989cc05e7d659819c20848219d82. Read the completed gate job 142245100124 directly; registry and frozen weights independently recomputed in that completed source: 158 CERT / 234 APPROX, 84.700987% modeled node-opportunity coverage, 30 high-frequency APPROX. Not unique-hand coverage. B993 artifact 15432685591 advertises c20a4f11c06a6fece4f6c2c439a158ef3882746719c4596a8962cf93b0b463d7; raw ZIP verification is pending B994, not asserted here.

Rank157: 0/8 static witnesses in the frozen four-turn cohort; target explicitly rendered bet alternative, not a fabricated check. Not an exhaustive negative. Rank158: 5/8 static witnesses (both ranks 0.202705% per hand). The positive rows preserve both exact physical hands, preflop weights and rendered cell path:
- Ac3d2h/5c/7d: hero 6d Ad, opponent 3h Ah, river check.
- Ac4d2h/5c/7d: hero 6d Ad, opponent 3h Ah, river check.
- Kc3d2h/5c/4d: hero Td Kd, opponent 3c Ac, river check.
- Qc3d2h/5c/4d: hero Td Qd, opponent 3c Ac, river check.
- Jc3d2h/5c/4d: hero Td Jd, opponent 3c Ac, river check.

These are five distinct flop suit orbits, not five native solves. B895 already retains two positive native candidate flop families (Ac8d3h and As9d4c). B994 keeps all five new rows in frozen order; prepares root job specifications for GTO and measured partial EXP OOP independently using pinned ranges and current lock guard, exact 50%-only flop tree, x b50 c, 433-cent turn lead continuation, target river pot 2166 stack 8992. No original root is re-solved. One combined all-five history / retained raw job / artifact metadata review, rather than repeated one-board static scans. Any known successful root must be reused; unresolved indirect history blocks new native dispatch. B994 does not claim global clearance, native reach, or new CERT. No formal lock or b50 additions. Source and full audits for B994 pending. PR #2 remains open draft.
