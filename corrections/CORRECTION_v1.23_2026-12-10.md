# Corrections and notes to v1.23 (2026-12-10)

v1.23 (tag `v1.23`, commit `90765ecda97d63e02b161ffc007fb1dffb2fddc5`) is preserved as published. These are dated additions. None
changes the Sector 109 result (PARTIAL), its result note, any lock, config, scorer, validator, registration or prediction file.
C1 and C2 come from the auditor's re-check of the v1.23 bytes before publication (`../reviews_v1_23/RECHECK_v1_23.md`), which gave
the verdict "publish these bytes as v1.23" and judged both points minor and not blocking. The wording in quotation blocks is the
auditor's.

## C1. Log item 276: the rebuild was not "all additions"

Public log item 276 describes the rebuild of v1.23 on 2026-12-07 as "Changes against the 2026-12-04 assembly, all additions". That
is inexact. The assembly of 2026-12-04 was never published.

> The rebuild added the listed records and also updated dates, counts, monitoring deadlines and descriptive wording; the scientific records were unchanged.

The replaced wording is listed in log item 278.

## C2. The short summaries of the run-wrapper gap are incomplete

The summaries of the wrapper qualification in the root README, the scoring README, the release notes of v1.23 and
`scoring_317134140_s108_s110/results/S109/RESULT_S109.md` say that the wrapper did not test the scorer's output label before
validating. They omit a second point, which is in public log item 270 and in the auditor's reproduction report:

> It also did not stop on a failed validator return code.

As stated in v1.23, neither gap mattered in the run of record: the output was `PARTIAL`, the validator answered `BOUND` and every
return code was 0. The result note is not edited; this file is its correction.

## C3. An interval printed two ways

Public log item 274 gives the time between the Sector 110 checks of 2026-12-04 and 2026-12-05 as "about 17 h 19 min". The
monitoring README of v1.23 prints "0 d 17 h 18 min". The interval is 17 h 18 min 45 s; the log rounded it and the README truncates
to whole minutes. Neither is a departure.

## C4. v1.23 has no Zenodo record at the time of writing

Earlier releases of this repository were archived by Zenodo within minutes of the GitHub release. The GitHub release of v1.23 was
published at 2026-12-07 17:57:01 UTC. Queries of the Zenodo records API on 2026-12-07, 2026-12-09 and 2026-12-10 (the last at
14:35:48 UTC) show v1.22 (10.5281/zenodo.24471113) as the latest version. The cause is not established. Nothing was re-triggered and no second v1.23 was
made. v1.23 is citable by its tag and commit. v1.23.1 contains every file of v1.23 unchanged except the files named in
`MANIFEST_v1.23.1.md`, so an archive of v1.23.1 preserves the v1.23 content. Whether Zenodo archives v1.23.1, and whether a v1.23
record appears later, is not known at the time of writing; either will be recorded in the log. This file and v1.23.1 were first
assembled on 2026-12-07 and not published that day; they were rebuilt on 2026-12-10 (log items 284-287).
