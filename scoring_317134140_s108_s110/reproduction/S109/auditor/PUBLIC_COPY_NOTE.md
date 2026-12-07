# Public copy of the auditor's records (2026-12-07 (v1.23))

These are the auditor's files from its re-execution of 2026-12-04, with these differences from the originals:

- **Temporary paths redacted.** The auditor's temporary directory path is replaced by "[auditor temporary path redacted]" in 18 files
  (46 occurrences): `attempts.jsonl` (14), `audit_plan.json` (3), `env_create.log` (2), `env_create_finish.json` (1), `env_create_start.json` (1), `env_install.log` (4), `env_install_finish.json` (2), `env_install_retry.log` (4), `env_install_retry_finish.json` (2), `env_install_retry_start.json` (2), `env_install_start.json` (2), `environment_fresh.json` (1), `scorer.log` (2), `scorer_finish.json` (1), `scorer_start.json` (1), `validator.log` (2), `validator_finish.json` (1), `validator_start.json` (1).
- **Session file name redacted.** In `author_journal_check.json` the file name of the author's local session record is replaced by
  "[author session journal file name redacted]" (1 occurrence). The record itself is not public.
- **No FITS file.** The light curve the auditor downloaded (`lc_attempt2/`, SHA-256 `ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1`, identical to the file of record) is
  public at MAST and is not copied here. `lc/` was empty (a failed first download) and is not reproduced.

Nothing else is changed. `ARTIFACT_SHA256.json` is the auditor's own list and gives the hashes of the **unredacted originals**; for
the redacted files the copies here have different hashes. The hashes of the files as published are in `MANIFEST_v1.23.md`. The report
is `../REPRODUCTION_S109_auditor.md`, unchanged.
