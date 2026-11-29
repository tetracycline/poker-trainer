# B971 — fix B970 original native archive identity, no solver rerun

B970 source replay [46320499453](https://github.com/tetracycline/poker-trainer/actions/runs/46320499453) failed at the first root archive SHA assertion (line 53); the separate full audit [46320499435](https://github.com/tetracycline/poker-trainer/actions/runs/46320499435) passed. The failed replay did not produce an archive candidate. Do not call B970 source replay PASS.

Root cause: B970 copied the plan ZIP paths from B941 PINS instead of the original native root archive paths used by B969 inputs. The B964 frozen per-flop manifests explicitly identify the two original B844 archives:
- 7h6h2c: NL2_B844_CO_BB_7H6H2C.zip (SHA-256 790ef957e607ee6b5e78a770a58a1d98b4b15e5ce7d9a7acd918565be601b129).
- 8h7h3c: NL2_B844_CO_BB_8H7H3C.zip (SHA-256 026c6b4de189a1c29c56d3edc8a51bd6121850c8c62991af4cb41a55b33aeb34).

B971 separates the replay parent SHA from the immutable native B969 source SHA. It pins both frozen manifest blobs, requires the original B844 successful run, validates archive SHA against both frozen manifest and raw B969 receipt, and verifies every original job SHA. It preserves all existing independent replay, reach, convergence and full audit gates. The workflow creates a detached candidate only after passing all checks, and never updates a ref or invokes a solver. Archive directory remains b970_b969_archive for continuity. No existing native solves are repeated.

Independently rejoined the current 392 registry records with the frozen prerank weights: 158 CERT, 234 APPROX, weighted opportunity sum 1.5293188403, CERT sum 1.2953481584, coverage 84.700987%, 30 APPROX >= 0.2%/hand. No new certifications, locks or b50 assessments. No new native dispatch: exact candidates must be novel and justified. Pending B971 source replay is not PASS. PR #2 must remain open draft.
