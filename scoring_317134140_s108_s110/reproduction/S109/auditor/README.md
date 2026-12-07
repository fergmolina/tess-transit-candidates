# S109 auditor reproduction records — 2026-12-04

Start with ../REPRODUCTION_S109_auditor.md (the complete report). The original outcome remains PARTIAL.

One auditor scorer execution returned PARTIAL and the requested validator returned BOUND. Exact equality failed: 20/22 top-level fields and 49/56 leaves equal; seven differing floating-point leaves, maximum absolute difference 4.533262654149439e-12. Original JSON SHA-256 2f44635d8fa6c51a7e54f88792f6231f08052cbb9112b13dc5888b3738e618f3; auditor JSON SHA-256 638d326dfed88a8eccc42a9191c89ad544001d06a1a2cb0dfabc46c1e664b18e.

- audit_plan.json: declaration before acquisition/run, environment pins and protected hashes.
- audit_execution.py: recorded orchestration; not a replacement scoring implementation.
- download1.json/download2.json: failed sandbox request and successful independent MAST request. Only lc_attempt2/ contains the light curve, identical to the original; lc/ is empty.
- attempts.jsonl, *_start.json, *_finish.json and *.log: all setup/download/execution attempts, including failures.
- environment_*.json and requirements_*.txt: complete version inventories and pins. Numba matches 0.68.0; the discrepancy has no established cause.
- result_S109.json and comparison.json: new output and every field comparison. No tolerance/exemption was applied.
- protected_inputs_*.json: original files unchanged.
- check_records.py/record_check.json and author_journal_check.json: chronology, hashes, numerical checks and limited local-journal evidence, including the two failed selector batches/four invocations.
- ARTIFACT_SHA256.json: hashes of retained artifacts and the report, excluding the hash list itself.

Same host, same locked implementation, independently acquired identical observational data. No new observational test or astrophysical validation. No rerun to chase equality. The empty directory and failures are intentionally retained. Do not execute the orchestration again as part of publication or a document re-check.
