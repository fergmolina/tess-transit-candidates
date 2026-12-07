# TIC 317134140, Sector 109: outcome PARTIAL (scored 2026-12-04)

This is the second of three per-sector results of the test locked in v1.18 (`../../README.md`). Sector 108 was PARTIAL
(`../S108/RESULT_S108.md`). Sector 110 is scored separately when its SPOC 2-min light curve is listed. Results are never pooled and
never replaced.

## Outcome

**PARTIAL**: clause A is met, clause B is not.

| Clause | Result | Measured |
|---|---|---|
| A, stacked depth at the frozen times | `A_CONSISTENT` | depth 207.1 ppm, random-phase sigma 63.8 ppm (depth/sigma 3.24); nominal 1.96-sigma interval 82.0 to 332.2 ppm, which overlaps the frozen band 145 to 225 ppm |
| B, blind BLS of the sector | `B_NOT_TOP3` | top three peaks 0.99025 d (SDE 5.79), 0.57536 d (SDE 4.76), 4.28798 d (SDE 4.72); none within 0.1 % of 0.5718634 d |

- Events: 25 of the 47 predicted events were eligible (the minimum is 10). 200 random shifts were usable.
- Cadences: 10,964 after preprocessing; 451 removed by the TOI-2514.01 mask.
- The second peak, 0.57536 d, is 0.61 % from the frozen period. The locked tolerance is 0.1 %, so it does not count, and it is not
  reported as a detection of the period.
- Aliases: the scorer reports none (`alias_hits` is empty). Aliases do not count toward clause B in any case.

## What PARTIAL means

- Only PASS meets both frozen clauses. **PARTIAL is not a confirmation.**
- The frozen text asked for two things: a stacked depth of about 185 +- 40 ppm at the predicted phase, and 0.5719 d near the top of
  a blind BLS. In Sector 109, as in Sector 108, the first holds under the locked measurement and the second does not.
- The 1.96-sigma interval and the depth/sigma ratio are nominal. The random-phase sigma is an empirical spread, and its coverage
  under real systematics is not established. Neither is a significance claim.
- Two sectors with the same outcome are two separate results. The lock has no combined decision rule, and none is applied here: the
  two depths are not averaged and no joint probability is drawn. The same locked measurement, the same star and the same frozen
  times are used in both, so the two results share every systematic of the method.
- The advance expectation of the lock was "mostly PARTIAL expected under a real signal". That was a conditional extrapolation from
  four training sectors, not a calibrated probability. A PARTIAL outcome is consistent with that qualitative expectation; it does
  not establish its frequency, calibrate its predictive accuracy, or demonstrate a real signal.
- Sector 110 remains a separate prospective test; its outcome may also be inconclusive and does not by itself identify the host or
  validate a planet.
- A dip at the predicted phase would not distinguish a planetary transit from a blended eclipsing binary.

## Conditional frequencies from the v1.18.1 calibration

The registration's calibration note of 2026-10-25 says each test-sector outcome is reported with these. They are the frequencies of
the outcome PARTIAL in the training-sector trials (`../../calibration/calibration_diagnostics_v1.3.md`; pooled S6 + S87 + S107):

| Trial type | PARTIAL |
|---|---:|
| Injected signal, 130 ppm | 82/150 (55 %) |
| Injected signal, 185 ppm | 175/300 (58 %) |
| Injected signal, 240 ppm | 52/150 (35 %) |
| Noise only | 107/6000 (2 %) |

These describe three selected training noise realizations. They are **not** calibrated probabilities for Sector 109, and no
likelihood ratio or combined conclusion is drawn from them, for this sector or for Sectors 108 and 109 together. The trial periods
avoided the band that contains the candidate period, and each training sector contributes one noise realization. All limits listed
in the calibration diagnostics apply.

## Sequence and records

| Time (UTC) | Step | Record |
|---|---|---|
| 2026-11-30 14:31:33 | selection check: `NONE` | `../../../monitoring/selection_records_317134140/S109/sel_20261130T143132Z.json` |
| 2026-12-04 21:44:53 | selection check: `SELECTED`, exactly one candidate | `../../../monitoring/selection_records_317134140/S109/sel_20261204T214453Z.json` |
| 2026-12-04 21:48:21 | download of exactly the selected file | `acquisition_S109.json` |
| 2026-12-04 21:48:21 | locked scorer v1.3, one run | `result_S109.json` |
| 2026-12-04 21:48:23 | validator, stage `result`: `BOUND` | `score_317134140_S109_20261204.log` |

- **File of record:** `tess2026277215959-s0109-0000000317134140-0311-s_lc.fits`, 1,955,520 bytes, SHA-256
  `ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1`. Header: PROCVER `spoc-6.1.1-20261030`, DATA_REL 147,
  DATE 2026-11-19, camera 2, CCD 2. The file is public at MAST and is not copied here.
- **Lock:** `../../configs/LOCK_2026-10-24_317134140.json` (SHA-256 `58df364513d9d2bd...`); config `317134140_spoc_S109.json`;
  scorer SHA-256 `f3f55c0d74733f8a...`. Stages `pre` and `selection` were `BOUND` before the download.
- **Checks made before the download:** the lock tests gave 196/196 (`test_317134140_lock_20261204_precheck.log`; two earlier
  invocations stopped on usage errors before testing anything and are not in that file). The four training sectors, re-scored on
  the same machine, were byte-identical to `../../design_sectors/insample_v1.3b_S*.json`.
- **Conduct (author-reported):** the run plan was recorded in the log (DECISIONS 267) before the download, and there was one
  acquisition and one locked scoring run. The retained records are consistent with that account. The order rests on local time
  stamps, not on a public time stamp, and the records do not exclude unrecorded activity. Apart from byte-integrity checks and
  validation, no additional photometric analysis is reported.
- **Trigger:** the `SELECTED` check was made after a daily metadata monitor reported, at 2026-12-04 13:32 UTC, that the light curve
  was listed. The selection of record is the check above, not the monitor's sighting.

## Departures and qualifications

- **A weekly check was late.** The lock requires a selection check at least weekly. The Sector 109 checks at 2026-11-23 13:41:56
  and 2026-11-30 13:57:08 UTC are 7 days 0 h 15 min 12 s apart, 15 min 12 s over the limit. Both say `NONE`. That does not
  establish continuous unavailability or exclude a delivery that appeared and was replaced in between. It is the second late
  interval under this lock (the first, for Sector 108, is in `../../../corrections/CORRECTION_v1.19.1_2026-11-10.md`, C1). Later
  checks do not cure it. Before the two checks of 2026-11-30, four invocations of the selection tool failed on usage errors (two
  refused an existing output directory, two lacked a module); none issued a query or wrote a record (DECISIONS 264, 270).
- **The run wrapper did not fully enforce the stated stop rule.** The plan said that any exception, `INVALID_INPUT` or `REFUSED`
  stops the work. The shell wrapper stopped on a non-zero return code of the acquisition and of the scorer, but it did not test the
  scorer's output label before validating, and the scorer exits with code 0 also for `INVALID_INPUT` and `REFUSED`. It did not
  matter in this run: the output was `PARTIAL`, the validator answered `BOUND`, and every return code was 0. Found by the auditor
  (DECISIONS 270).

## Re-execution by the auditor

In the auditor's words: "On 2026-12-04, the Codex auditor independently downloaded the same Sector 109 light curve and verified its
original SHA-256. One execution of the unchanged locked scorer in a fresh environment matching the recorded software versions,
including Numba 0.68.0, returned PARTIAL; the binding validator returned BOUND. Exact equality was not achieved: seven floating-point
leaves differed by at most 4.54 × 10⁻¹² in their respective units, while all counts, peak periods, clauses, the stacked depth and
the outcome agreed exactly. The original result remains the outcome of record. This is a same-host computational reproduction, not
another observational test or an independent implementation."

- Two complete executions of the locked scorer on this light curve now exist (the run of record and the auditor's), and two
  successful downloads of the file with the same SHA-256. There is no same-operator re-execution for this sector.
- The seven differing values are the random-phase sigma and the depth and SDE of the three BLS peaks, as for Sector 108. The
  declared exact comparison does not pass. The cause is not established. For Sector 108 a different Numba version was named as a
  possible lead; here the Numba versions matched and differences of the same kind remain.
- Records: `../../reproduction/S109/` (start with its README).

## Limits

- **Release of record:** it is the version listed at the first recorded `SELECTED` check. An earlier, replaced delivery cannot be
  excluded, in particular within the late interval above.
- **Eligible events:** why 22 of the 47 predicted events were not eligible has not been examined. The scorer records counts only.
- **No additional analysis reported:** the file was read by the locked scorer, by the validator and by byte-integrity (hash)
  checks, in the run of record and in the auditor's re-execution. No figure, fold, centroid test or other periodogram of Sector 109
  is reported. Any later look is exploratory and cannot change this outcome.
- **First availability:** the retained query results changed from `NONE` to `SELECTED` between the checks of 2026-11-30 and
  2026-12-04; they do not establish the first public availability time. Neither the header DATE nor the archive's release field
  (`t_obs_release` 61377.0, that is 2026-12-03) establishes it.
- **Scope of the data statement:** for Sector 109 of this star, only the selected `s_lc.fits` was downloaded (twice: by the author's
  run and by the auditor); the target-pixel file was not. No Sector 110 data of this star have been downloaded or opened; that is
  the authors' attestation. (The 2026-10-20 erratum on Sector 106 data availability is unaffected.)
- **Same code, same computer:** both executions used the same locked code on the same host. Neither is an independent
  implementation. An error in the code would repeat in both, and in Sector 108.

## To reproduce

Download the file of record from MAST (`mast:TESS/product/tess2026277215959-s0109-0000000317134140-0311-s_lc.fits`), compare its
SHA-256, then:

```
python -I scripts/prereg_spoc_317134140.py --config configs/317134140_spoc_S109.json --lc <file> --out result.json
python scripts/validate_nonclock_inputs.py --lock configs/LOCK_2026-10-24_317134140.json --stage result \
    --config configs/317134140_spoc_S109.json --selection <selection record> --acquisition acquisition_S109.json \
    --lc <file> --result result.json
```

Exact locked reproduction requires the original absolute-path layout and unmodified scorer, helpers, config and prediction CSV. Run
these commands from `scoring_317134140_s108_s110/`, supplying absolute paths to the saved selection/acquisition records and an output
path that does not exist. Editing embedded paths changes the recorded hashes and will not pass the published binding checks. A
portable adaptation must be documented separately as a reproduction experiment, not substituted for the outcome of record.
Software as run: Python 3.12.15, numpy 2.5.4, scipy 1.18.1, astropy 8.0.2, wotan 2.0 (Numba 0.68.0 in the environment).

Log entries: DECISIONS 264-271.
