# B979 — fix authenticated GTO job schema in B978 replay

B978 replay run [46370070944](https://github.com/tetracycline/poker-trainer/actions/runs/46370070944), job 141684611991, failed at line 166: KeyError: 'hero'. The separate full audit [46370070998](https://github.com/tetracycline/poker-trainer/actions/runs/46370070998) succeeded. No replay result exists; do not interpret the error as a rank115 negative.

The original B470 source authenticator used by B532 already validates GTO jobs with job.get("hero") is None, not job.get("locks"), and null hero gap. Omitted hero is valid for a GTO job. B979 aligns the redundant check with that source schema, explicitly checks both root and subgame are unlocked GTO, records the presence of the hero key and the actual lock state, and retains all original SHA, exact line, pot/SPR and paired reach gates. No acceptance gate is weakened for NL2 or CERT. The same original B532 artifact is replayed; no native job is rerun. Missing exported river remains unknown.

Current registry independently recomputed at parent 9e02d8132d8c1e7d514996b8f0efa9d37c6fa8f3: 158 CERT, 234 APPROX, 84.700987% modeled node opportunity coverage, 30 above-threshold APPROX. No registry edits, new lock, nonpolarized evaluation or promotion. B979 audit pending. PR #2 remains open draft; no merge or force push.
