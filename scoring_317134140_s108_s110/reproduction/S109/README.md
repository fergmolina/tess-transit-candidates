# Re-execution of the locked Sector 109 computation, TIC 317134140. PARTIAL UNCHANGED.

Published 2026-12-07 (v1.23). This folder is **not a new test result**. The Sector 109 outcome of record is PARTIAL
(`../../results/S109/RESULT_S109.md`; `result_S109.json`, SHA-256 `2f44635d8fa6c51a7e54f88792f6231f08052cbb9112b13dc5888b3738e618f3`), and nothing here replaces it. No lock, config, scorer,
validator or prediction file changed. This is a check that the computation can be repeated, not a new observation.

Two complete executions of the locked scorer on this light curve exist: the run of record and the auditor's, both on 2026-12-04. The
file of record was downloaded twice, with the same SHA-256. There is no same-operator re-execution for this sector.

**Re-execution by the auditor (a different operator on the same host, fresh environment, its own download).** In the auditor's words: "On 2026-12-04, the Codex auditor independently downloaded the same Sector 109 light curve and verified its original SHA-256. One execution of the unchanged locked scorer in a fresh environment matching the recorded software versions, including Numba 0.68.0, returned PARTIAL; the binding validator returned BOUND. Exact equality was not achieved: seven floating-point leaves differed by at most 4.54 × 10⁻¹² in their respective units, while all counts, peak periods, clauses, the stacked depth and the outcome agreed exactly. The original result remains the outcome of record. This is a same-host computational reproduction, not another observational test or an independent implementation." The seven differing values are the random-phase sigma and the depth and SDE of the three BLS peaks, as for Sector 108. The declared exact comparison does not pass, and the cause is not established: for Sector 108 a different Numba version was named as a possible lead, but here the Numba versions matched and differences of the same kind remain.

Records: `REPRODUCTION_S109_auditor.md` (the auditor's report) and `auditor/` (start with `PUBLIC_COPY_NOTE.md`).

## What the auditor also checked
The report checks the author's record of the run (DECISIONS 264-268) against the retained files. It confirms the numbers and the late
weekly check, and it adds two points, both accepted (DECISIONS 270):
- Before the two checks of 2026-11-30, four invocations of the selection tool failed on usage errors, not two as first logged. None
  issued a query or wrote a record.
- The shell wrapper of the run stopped on non-zero return codes of the acquisition and the scorer, but did not test the scorer's output label before validating, and the scorer exits with code 0 also for `INVALID_INPUT` and `REFUSED`. The stop rule stated in the plan was therefore not fully enforced. It did not matter in this run (output `PARTIAL`, validator `BOUND`, every return code 0).

## Limits
- Both executions used the same locked code on the same computer. Neither is an independent implementation or independent hardware.
  An error in the code would repeat in both, and in the Sector 108 executions.
- The auditor knew the recorded outcome and values. The re-execution was asked for by the author after the result was known and was
  declared in the log before it was run (DECISIONS 269; author-reported order, minute stamps).
- For the order of the author's steps the auditor used time stamps of the author's local session record. That record is not public
  and is not a public time stamp.
- Nothing here says anything new about the star. PARTIAL is not a confirmation.

## Paths
The reports were written in the author's workspace and name its paths. In this release:

| Path in the reports | Here |
|---|---|
| `results/reproduction_317134140_S109_auditor/` (also "A") | `auditor/` |
| `results/REPRODUCTION_S109_auditor.md` | `REPRODUCTION_S109_auditor.md` |
| `results/test_317134140/S109/` (also "O") | `../../results/S109/` |
| `logs/DECISIONS.md` (also "D") | `../../../DECISIONS.md` |
| `logs/score_317134140_S109_20261204.log`, `logs/test_317134140_lock_20261204_precheck.log` | `../../results/S109/` |
| `results/selection_records/317134140/` | `../../../monitoring/selection_records_317134140/` |
| `results/PROMPT_reproduction_S109.txt` | `../../../reviews_v1_23/PROMPT_reproduction_S109.txt` |

Log entries: DECISIONS 269-270.
