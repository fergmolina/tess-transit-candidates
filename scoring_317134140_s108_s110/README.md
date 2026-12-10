# Scoring for the TIC 317134140 S108-S110 test (locked 2026-10-24 23:40:31 UTC, before any S108-S110 photometry of this star is examined)

The frozen registration (`preregistration/TIC317134140/PREREGISTRATION.md`, frozen 2026-10-17) states a qualitative test: the stacked
depth at the predicted phase in each of S108, S109 and S110 should be about 185 +- 40 ppm, and a blind BLS of each sector should rank
0.5719 d near the top. This bundle is a dated operationalization of that test, declared before the data. The prediction CSV is
unchanged (SHA-256 `63e98fc87ebc6ce65198e066028d7f9ea58d24b51b35771d9fc551c41f59deb3`).

## What is locked
- **Scorer** `scripts/prereg_spoc_317134140.py` v1.3 (SHA-256 `f3f55c0d74733f8aa4ee6264b99c29c547990d885d5cfdd2c29c43c47baa1613`), on SPOC 2-min PDCSAP_FLUX. It reuses the
  published `scripts/tsearch.py` and `scripts/search_pipeline.py` unchanged.
  - **Clause A (stacked depth):** compatibility with the frozen depth plus positive-depth evidence, with a nominal 1.96-sigma interval
    whose coverage under real systematics is not established.
  - **Clause B (blind BLS):** 0.5719 d within the top 3 peaks of the original per-sector search, to 0.1 %.
  - **Ordered outcome:** INSUFFICIENT, then FAIL (A_LOW, whatever B says), then PASS, PARTIAL, INCONCLUSIVE. Only PASS meets both
    frozen clauses. FAIL is adverse evidence under this measurement model, not proof that the signal is absent.
  - **Post-freeze choices:** every number not in the frozen text is listed as such in the scorer docstring and the registration.
- **Release of record** `scripts/spoc_selection.py`:
  - `select` is metadata-only: it saves the MAST product list and its hash. Exactly one SPOC 2-min `s_lc.fits` is required;
    otherwise the status is NONE, AMBIGUOUS or INCOMPLETE and nothing is chosen.
  - `acquire` downloads exactly the selected file.
  - The selected version is the eligible version listed at the first recorded check. An earlier, replaced delivery cannot be
    excluded.
- **Binding** `scripts/validate_nonclock_inputs.py --lock configs/LOCK_2026-10-24_317134140.json` (lock SHA-256 `58df364513d9d2bd3f2d0c7474d069b55737420614b10eb631cf82e4eba0db41`):
  - stage `pre`: before any data;
  - stage `selection`: recomputes the response hash, re-derives the selection from the saved rows, and checks parsed UTC
    timestamps;
  - stage `result`: binds selection, acquisition, light curve and output.
- **Scope:** each sector is scored and reported separately, never pooled and never replaced. A pooled depth is a secondary readout
  only.

## Cutoffs and monitoring
| Sector | Sector end (UTC) | Inclusive cutoff (end + 120 d) | Status at the lock |
|---|---|---|---|
| S108 | 2026-10-04 20:30:00 | 2027-02-01T20:30:00Z | observed 2026-09-07 to 10-05 |
| S109 | 2026-10-31 18:55:00 | 2027-02-28T18:55:00Z | being observed 2026-10-05 to 10-31 |
| S110 | 2026-11-26 04:15:00 | 2027-03-26T04:15:00Z | future sector (2026-10-31 to 11-26) |

- **Before the cutoff:** a SELECTED record made at or before the cutoff permits scoring at any later time.
- **No selection by the cutoff:** the sector is UNAVAILABLE. No other product replaces it, and a later listing is a secondary readout
  only. UNAVAILABLE means no SELECTED record was made by the cutoff, not that no archive product ever existed.
- **Monitoring:** prospective, starting at the later of the lock time and the sector end. Checks are made at least weekly until the
  first SELECTED record, plus a final check within 24 h before the cutoff, and every record is kept. It is periodic, not continuous.
  S108 ended before the lock; no S108 selection record was made before it.

## Advance expectation
On the four training sectors (S6, S87, S98, S107), where the signal is assumed present, the locked procedure gives 1 PASS, 2 PARTIAL
and 1 INCONCLUSIVE. Under a real signal the expected S108-S110 outcomes are therefore mostly PARTIAL. This is a conditional
extrapolation, not a calibrated probability. See `design_sectors/README.md` for the version history: outcomes are identical in every
version, the v1.0 results were logged before any change, and a byte-exact copy of the reviewed v1.2 scorer is included.

## Tests and limits
- **Tests:** `scripts/test_317134140_lock.py` gives 196/196 (`tests/`) on ARTIFICIAL fixtures and artificial MAST responses. They
  cover the outcome truth table, malformed inputs, INSUFFICIENT paths, and selection/acquisition binding, substitution, cutoff and
  observation-id refusals.
- **Fixture bias check** (`scripts/fixture_bias_check_317134140.py`): no bias was detected in a small idealized white-noise check.
  It does not establish unbiased real-data depths or calibrated error rates.
- **Not covered:** real SPOC systematics and the power of the tests on real data.

Review chain: `reviews_317134140/`. The first review covered an earlier combined draft; its findings were resolved over three
re-checks, the last of which recommends "publish as v1.18". Superseded drafts were never published and are not included (DECISIONS
176-182). The S111 tests of TIC 80387959 and 120517801 are not in this release (v1.19).


---

## Results

**Sector 108, 2026-11-13 (v1.20).** Sector 108 outcome: **PARTIAL**. Clause A `A_CONSISTENT` (depth 206.3 ppm, random-phase sigma 55.0 ppm, 28 of 48 predicted events eligible); clause B `B_NOT_TOP3` (top three blind BLS peaks 1.14675, 8.02217 and 0.93024 d). Only PASS meets both frozen clauses; PARTIAL is not a confirmation.
- Record: `results/S108/RESULT_S108.md`, with the bound result, the acquisition record, the scoring log and the checks made before
  the download. The selection records are in `../monitoring/selection_records_317134140/S108/`.
- File of record: `tess2026250081459-s0108-0000000317134140-0310-s_lc.fits` (SHA-256 `cea2619b6228e770064ed39176ad446c02320311dbd3751e15cdc0876b4331a0`), first recorded as
  `SELECTED` at 2026-11-13 19:54:28 UTC, before the cutoff. One acquisition and one scoring run (author-reported; the retained
  records are consistent with that account).
- Review: `../reviews_v1_20/`. It checked the recorded outcome, the bindings and the release bytes, not the photometry analysis.
- Sectors 109 and 110 are not scored yet. Sector 109 checks continue (last `NONE` at 2026-11-13 19:54:46 UTC); Sector 110 checks
  start at 2026-11-26 04:15 UTC.

**Exploratory addendum for Sector 108, 2026-11-14 (v1.21).** After v1.20 the author made a post-outcome, exploratory analysis of the Sector 108
light curve and target-pixel file: `exploratory/S108/` (start with its README). It is not a test result, not an independent
reproduction, and it does not change PARTIAL. `results/S108/RESULT_S108.md` has a dated pointer; its v1.20 text is unchanged.
Reviews: `../reviews_v1_21/`.

**Re-executions of the Sector 108 computation, 2026-11-23 (v1.22).** "One acquisition and one scoring run" above describes the record at v1.20.
Three executions of the locked scorer on this light curve now exist: the run of record (2026-11-13) and the two below (2026-11-19). The exploratory analysis of v1.21 also recomputed the gate through the scorer's functions. The file of record was downloaded a second time, by the auditor, with the same SHA-256. The same-operator run is byte-identical. The auditor's run, by a different operator on the same host, returned PARTIAL and
`BOUND` but is not byte-identical: seven floating-point values differ by at most 8.8 × 10⁻¹² in their units, while the published
precision and the outcome agree. Records: `reproduction/S108/` (start with its README). Not a new test result; PARTIAL is unchanged.
Sector 109 checks continue (last `NONE` at 2026-11-23 13:41:56 UTC); Sector 110 checks start at 2026-11-26 04:15 UTC.

**Sector 109, 2026-12-07 (v1.23).** Sector 109 outcome: **PARTIAL**. Clause A `A_CONSISTENT` (depth 207.1 ppm, random-phase sigma 63.8 ppm, 25 of 47 predicted events eligible); clause B `B_NOT_TOP3` (top three blind BLS peaks 0.99025, 0.57536 and 4.28798 d; none within 0.1 % of 0.5718634 d). Only PASS meets both frozen clauses; PARTIAL is not a confirmation.
- Record: `results/S109/RESULT_S109.md`, with the bound result, the acquisition record, the scoring log and the checks made before
  the download. The selection records are in `../monitoring/selection_records_317134140/S109/`.
- File of record: `tess2026277215959-s0109-0000000317134140-0311-s_lc.fits` (SHA-256 `ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1`), first recorded as `SELECTED` at
  2026-12-04 21:44:53 UTC, before the cutoff. One acquisition and one scoring run by the author's side (author-reported; the
  retained records are consistent with that account).
- Departure: One weekly check was late: the Sector 109 checks at 2026-11-23 13:41:56 and 2026-11-30 13:57:08 UTC are 7 days 0 h 15 min 12 s apart, 15 min 12 s over the locked limit. Both say `NONE`; that does not establish continuous unavailability or exclude a delivery that appeared and was replaced in between. This is the second late interval under this lock.
- Qualification: The shell wrapper of the run stopped on non-zero return codes of the acquisition and the scorer, but did not test the scorer's output label before validating, and the scorer exits with code 0 also for `INVALID_INPUT` and `REFUSED`. The stop rule stated in the plan was therefore not fully enforced. It did not matter in this run (output `PARTIAL`, validator `BOUND`, every return code 0).
- Re-execution: the auditor repeated the computation from its own download: PARTIAL and `BOUND`, not byte-identical (seven
  floating-point values differ by at most 4.54 × 10⁻¹²). `reproduction/S109/`.
- Sectors 108 and 109 are two separate results with the same outcome. They are not pooled, and the lock has no combined rule.
- Sector 110 is not scored yet. Its checks started on 2026-11-30 (last `NONE` at 2026-12-07 14:55:08 UTC).

**Correction and status, 2026-12-10 (v1.23.1).**
- The "Qualification" line of the Sector 109 note above is incomplete. In the auditor's words, the run wrapper "It also did not stop on a failed validator return code."
  As before, it did not matter in the run of record (output `PARTIAL`, validator `BOUND`, every return code 0). The same sentence
  is missing from `results/S109/RESULT_S109.md`, which is not edited. `../corrections/CORRECTION_v1.23_2026-12-10.md`, C2.
- Sector 110 is still not scored. Four more checks (2026-12-07 17:57:55 and 20:23:50 UTC, 2026-12-09 15:47:12 UTC and
  2026-12-10 14:35:45 UTC) say `NONE`.
- The auditor checked the assembled v1.23 before publication: `../reviews_v1_23/RECHECK_v1_23.md`.
