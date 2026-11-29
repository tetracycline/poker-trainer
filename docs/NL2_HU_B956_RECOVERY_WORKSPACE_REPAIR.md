# B956 — B955 workspace correction before acceptance

B955 was dispatched with an absolute checkout path; actions/checkout requires a path under the repository workspace. Correct to a relative checkout and move the read-only pinned source out before the clean-tree audit. The guard now distinguishes B954 original artifact head from the new direct parent B955. No native calls, no changes to provenance gates or registry, no claim about B955 completion. B956 still requires full audit and external expected_sha publication of the detached archive candidate. No polling.
