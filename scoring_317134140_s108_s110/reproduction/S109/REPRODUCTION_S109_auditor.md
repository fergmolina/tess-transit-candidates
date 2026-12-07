# Independent computational reproduction: TIC 317134140, Sector 109

**Date:** 2026-12-04 UTC. **Reviewer/tool:** OpenAI Codex auditor. **Instruction:** [PROMPT_reproduction_S109.txt](/Users/fernando/Desktop/NASA/results/PROMPT_reproduction_S109.txt), authorized by the user's request and DECISIONS 269. **Scope:** one execution of the unchanged locked computation, plus verification of its retained records.

## Result: PARTIAL reproduced; exact equality not achieved

I independently downloaded the specified S109 light curve from MAST, verified the identical SHA-256, created a fresh environment with the five recorded software versions **and Numba 0.68.0**, and executed the locked scorer **once**. It returned **PARTIAL**. The requested result-stage validator returned **BOUND**. The output is **not byte-identical**: **20/22** top-level fields and **49/56** scalar/empty-list leaves are exactly equal. Seven floating-point leaves differ by approximately **2.27 × 10⁻¹³ to 4.53 × 10⁻¹²** in their respective units. The stacked depth, all counts, peak periods, clauses and outcome are exactly equal. Evidence: the new scorer/validator logs, result JSON and independently generated comparison, linked below.

The exact-field/byte comparison therefore **does not pass**. The outcome and displayed numerical precision are reproduced. I do not decide which unrounded value is right, exempt any differing field, or rerun to seek agreement. The original result remains the outcome of record. This is a computational reproduction on the **same host with the same implementation**, not a new observation, independent algorithm, blind measurement or confirmation of a planet.

The original run's numerical account in item 268 checks out. The late monitoring interval is correctly disclosed in item 264. Retained local execution-journal entries support that the run plan was appended before the download; this is stronger evidence than the minute-only DECISIONS timestamps alone, but is not an independently authenticated public timestamp. Two procedural wording/implementation qualifications are identified below; neither changes the recorded PARTIAL outcome.

## Records and execution boundaries

In this report:

- **A** is [results/reproduction_317134140_S109_auditor/](/Users/fernando/Desktop/NASA/results/reproduction_317134140_S109_auditor/).
- **O** is [results/test_317134140/S109/](/Users/fernando/Desktop/NASA/results/test_317134140/S109/).
- **D** is [logs/DECISIONS.md](/Users/fernando/Desktop/NASA/logs/DECISIONS.md), principally items 264–269.

Before downloading or scoring, I wrote **A/audit_plan.json at 22:15:23.547263 UTC**, specifying the exact input, environment pins, one scoring execution, exact comparisons without exemptions, and retention of failures. All initial protected hashes matched. Immediately before scoring they matched again; the after-check found **no hash, size, modification-time or permission change among 15 protected files**, including every existing file under O. Evidence: A/audit_plan.json, protected_inputs_before_score.json and protected_inputs_after.json. Nothing under O was written.

I invoked the unchanged source files directly, with `-I -B`, using the fresh environment. `-B` prevented bytecode writes beside project sources. Numba's cache and the search helper's output directory were directed to the auditor's temporary directory; `TSEARCH_SOURCE=spoc` was explicit. These controls changed neither the scientific input nor the scoring code. Commands, environment controls, start/finish times and every attempt are retained in A/audit_execution.py, audit_plan.json, attempts.jsonl and the individual logs. I did not execute any auxiliary photometric analysis.

## Input integrity and acquisition

I calculated the full SHA-256 values before proceeding, cross-checking the lock, config, original result, item 268 and the previously published lock/config copies. The checks included the helper and validator code, not merely the shortened prompt strings.

| Input | Verified SHA-256 |
|---|---|
| Scorer, `scripts/prereg_spoc_317134140.py` | `f3f55c0d74733f8aa4ee6264b99c29c547990d885d5cfdd2c29c43c47baa1613` |
| S109 config | `15ee54949875d1b6f5b8e9026916921d82d984d59649adc0db4cfe4f44e32ffd` |
| `LOCK_2026-10-24_317134140.json` | `58df364513d9d2bd3f2d0c7474d069b55737420614b10eb631cf82e4eba0db41` |
| Frozen S108/S109/S110 prediction CSV | `63e98fc87ebc6ce65198e066028d7f9ea58d24b51b35771d9fc551c41f59deb3` |
| `scripts/tsearch.py` | `3b691ffc47054cb898b199fa19f0e952a04c3574833de0154eb03ae9bbe54b05` |
| `scripts/search_pipeline.py` | `34e56bb1016ac31c45c73aed4115301cdcbab46977363dbb57ab060178ef2415` |
| `scripts/spoc_selection.py` | `600e9504a811ac14c10c8129324e9f5707c3103be85bd1d5961d47bafac4ac05` |
| `scripts/validate_nonclock_inputs.py` | `f3bca6924c16216c9bbc745b4a5b4f169e525a45417645681d72ec250dca7e01` |
| Original and freshly downloaded S109 light curve | `ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1` |

The filename is `tess2026277215959-s0109-0000000317134140-0311-s_lc.fits`. The original file has **1,955,520 bytes**. My successful request to the [MAST Download API](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3ATESS%2Fproduct%2Ftess2026277215959-s0109-0000000317134140-0311-s_lc.fits) returned HTTP 200, redirected to the corresponding `stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0109/0000/0003/1713/4140/` object, and yielded exactly the same size and hash. The successful request ran **22:16:37.229483–22:16:38.233163 UTC**. Evidence: A/download2.json and my SHA-256 checks. Only this exact light curve was requested; no product-list query or target-pixel download was made by this audit.

The fresh file is retained in **A/lc_attempt2/**. The first attempt failed DNS resolution before obtaining a file; its empty **A/lc/** directory and failure record were retained. The requested validator binds identical data bytes to the **original** selection/acquisition record. Its BOUND output is not a new acquisition timestamp; A/download2.json documents my independent acquisition.

## Environment and all attempts

The base interpreter was the installed `/opt/homebrew/bin/python3.12`, reporting **Python 3.12.15**. I created a new virtual environment rather than running the scorer in the project's `.venv`. The five result-recorded versions and the explicitly recorded Numba version all match:

| Component | Run-of-record documentation | Auditor environment |
|---|---|---|
| Python | 3.12.15 | 3.12.15 |
| numpy | 2.5.4 | 2.5.4 |
| scipy | 1.18.1 | 1.18.1 |
| astropy | 8.0.2 | 8.0.2 |
| wotan | 2.0 | 2.0 |
| Numba | 0.68.0, D267 and pre-run journal output | 0.68.0 |

I also pinned the remaining scientific dependencies from a package-metadata inventory of the project's environment taken before this audit's run. That inventory is not an independently timestamped historical lock. All **ten scientific/support package versions** installed in the fresh environment match the contemporaneous project inventory; pip is additional installation tooling. Full inventories are A/environment_fresh.json and environment_original_current.json; exact requests and installed pins are requirements_requested.txt and requirements_fresh.txt. Fresh inventory:

| Distribution | Version |
|---|---|
| `astropy` | `8.0.2` |
| `astropy-iers-data` | `0.2026.10.12.1.3.27` |
| `llvmlite` | `0.50.0` |
| `numba` | `0.68.0` |
| `numpy` | `2.5.4` |
| `packaging` | `26.3` |
| `pip` | `26.2.2` |
| `pyerfa` | `2.0.1.5` |
| `PyYAML` | `6.0.3` |
| `scipy` | `1.18.1` |
| `wotan` | `2.0` |

Unlike the earlier S108 audit, **there is no Numba version mismatch here**. Nevertheless, seven numerical leaves differ. I have not established why. Matching version strings does not itself establish identical binary builds, runtime state or floating-point execution. No dependency was changed after seeing this result and no second scoring run was performed. Evidence: the inventories, the pre-run plan and the attempts ledger.

| Attempt | Result and retained evidence |
|---|---|
| Fresh environment creation | Success; A/env_create.log. |
| First MAST download in sandbox | Failed with `URLError(gaierror(8, ...))`; no file obtained. A/download1.json. |
| Network-enabled MAST retry | Success; exact original SHA/size. A/download2.json. |
| First pinned installation in sandbox | Failed: pip reported no available matching numpy distribution. A/env_install.log. This log alone does not establish the underlying network cause. |
| Network-enabled pinned-install retry | Success with every requested version, no substitution. A/env_install_retry.log. |
| Locked scorer, **one invocation** | Exit 0, PARTIAL; **22:17:31.661210–22:17:54.341522 UTC**. A/scorer.log. |
| Result validator, **one invocation** | Exit 0, BOUND; **22:17:58.249646–22:17:58.280101 UTC**. A/validator.log. |

The complete command arrays are in A/attempts.jsonl. In abbreviated form, both executed from the project root:

```text
<fresh-python> -I -B scripts/prereg_spoc_317134140.py
  --config configs/conformance/317134140_spoc_S109.json
  --lc <absolute A/lc_attempt2/tess2026277215959-s0109-0000000317134140-0311-s_lc.fits>
  --out <absolute A/result_S109.json>

<fresh-python> -I -B scripts/validate_nonclock_inputs.py
  --lock configs/conformance/LOCK_2026-10-24_317134140.json
  --stage result --config configs/conformance/317134140_spoc_S109.json
  --selection <absolute results/selection_records/317134140/S109/sel_20261204T214453Z.json>
  --acquisition <absolute O/acquisition_S109.json>
  --lc <the freshly downloaded file>
  --result <absolute A/result_S109.json>
```

## Every numerical difference

Original JSON SHA-256: **`2f44635d8fa6c51a7e54f88792f6231f08052cbb9112b13dc5888b3738e618f3`**.

Auditor JSON SHA-256: **`638d326dfed88a8eccc42a9191c89ad544001d06a1a2cb0dfabc46c1e664b18e`**.

I compared exact types and values, without tolerances or rounding. Dictionary keys and list lengths agree. The only differing top-level fields are `sigma_ppm` and `top3`; their seven differing leaves are below. Difference means **auditor minus original**. Source: direct comparison of O/result_S109.json and A/result_S109.json, implemented and retained as A/compare_outputs.py and comparison.json.

| Field | Original | Auditor | Difference |
|---|---:|---:|---:|
| `/sigma_ppm` | `63.823163186790886` | `63.82316318679542` | `+4.5332626541494392e-12` |
| `/top3/0/depth_ppm` | `362.59970932482844` | `362.5997093248268` | `-1.6484591469634324e-12` |
| `/top3/0/sde` | `5.793283265604951` | `5.793283265605756` | `+8.0468964824831346e-13` |
| `/top3/1/depth_ppm` | `266.0927933803799` | `266.0927933803837` | `+3.808509063674137e-12` |
| `/top3/1/sde` | `4.756853248206576` | `4.75685324820732` | `+7.4429351570870494e-13` |
| `/top3/2/depth_ppm` | `682.984873348377` | `682.9848733483773` | `+2.2737367544323206e-13` |
| `/top3/2/sde` | `4.724095574611133` | `4.724095574611664` | `+5.3113069498067489e-13` |

The maximum absolute difference is **4.533262654149439 × 10⁻¹²**. It does not alter any quoted precision or decision, but it remains an exact-comparison failure. A complete 56-leaf table follows in the appendix.

## Check of the original run record, D264–268

I independently recomputed the response hashes and candidate/status summaries of **14 retained selection records**: 11 for S109 and three for S110. All agree with their saved rows and with the locked selector's pure derivation; every new record hash quoted in D264–266 matches. I did not query MAST anew for selection or obtain S110 data. Evidence: A/check_records.py and record_check.json, using the saved JSONs and hash-verified `spoc_selection.py`.

### Monitoring chronology and the late check

| Record/query, UTC | Status | Interval or implication |
|---|---|---|
| S109, 2026-11-23 13:41:56.488457 | NONE | Last check before the late interval. |
| S109, 2026-11-30 13:57:08.609754 | NONE | **7 d 00:15:12.121297** later: late by **15 min 12.121297 s**. |
| S110, 2026-11-30 13:57:10.020612 | NONE | First check, **4 d 09:42:10.020612** after the locked sector end, within the first weekly interval. |
| S109, 2026-11-30 14:31:33.111042 | NONE | 34 min 24.501288 s after its earlier check. |
| S110, 2026-11-30 14:31:37.303285 | NONE | 34 min 27.282673 s after its earlier check. |
| S109, 2026-12-04 21:44:53.683736 | SELECTED | **4 d 07:13:20.572694** since the preceding check, within seven days and before the 2027-02-28 18:55 UTC cutoff. |
| S110, 2026-12-04 21:45:05.171928 | NONE | Within seven days; next deadline **2026-12-11 21:45:05.171928 UTC**. |

The late interval in D264 is arithmetically exact and is explicitly acknowledged as a departure. The warning that two NONE records do not establish continuous unavailability or exclude a replaced intervening delivery is correct. It must remain in the eventual public result/account; later checks do not cure the missed deadline. The earlier S108 late interval is documented in C1 of [the v1.19.2 correction](/Users/fernando/Desktop/NASA/public_release/corrections/CORRECTION_v1.19.1_2026-11-10.md), consistent with D264 calling this the second late interval of the lock. I found no other over-seven-day interval among the retained S109/S110 records. This does not prove an absence of omitted records or operations elsewhere.

One minor completeness correction is needed in D264: its “two earlier attempts” were **two failed shell batches, each invoking the selector for both S109 and S110: four failed selector invocations**. The first pair refused existing directory output paths; the second pair failed importing astroquery. Inspection of the selector and the retained execution-journal results confirms that none reached a MAST query or wrote a selection record. Proposed dated clarification:

> The two unsuccessful preparatory command batches each attempted S109 and S110, for four failed selector invocations in total. Two refused existing output directories and two failed on the missing astroquery import; none issued a MAST query or wrote a record.

Evidence: local journal command/result pairs at **2026-11-30 13:56:34.945/37.114 UTC** and **13:56:46.680/49.028 UTC**, summarized in A/author_journal_check.json. This is a counting clarification, not a new scientific or selection failure.

D264's orbit-table statements also match the saved metadata: the Nov 30 snapshot hash is `d25d7a896fc63e7c82e2015ebf166aae72511e629e211ef25bb7029c6980f66d`; relative to Nov 23 it adds only `112,236,2027-01-10 23:00:00,2027-01-17 16:35:00`. S111's final listed end is unchanged and S113 is absent. Keep the stated designation-completeness condition: I have not treated this snapshot as an executed designation. Evidence: the two orbit CSVs and A/record_check.json.

### Plan before download, prechecks and invocation count

The minute timestamps in D267 and D268 alone cannot establish their order within 21:48. I therefore examined the relevant entries in the **locally retained author execution journal**, without copying unrelated conversation content. Its command/result sequence is:

| Event | Retained UTC timestamp |
|---|---|
| Command appending the complete D267 plan; followed only by `acquire --help` | 21:48:04.934 |
| Successful return of that command | 21:48:06.040 |
| Command initiating the actual acquire → score → bind sequence | 21:48:14.885 |
| Acquisition start in the retained run log | 21:48:19 |
| Completed-download timestamp in acquisition_S109.json | 21:48:21.108846 |
| Scorer start in run log | 21:48:21 |
| Result validator start in run log | 21:48:23 |

This supports **plan written before download** in the retained local execution history. It is not a separately witnessed or immutable public timestamp. The journal details and source event hashes are in A/author_journal_check.json; the matching execution log is [score_317134140_S109_20261204.log](/Users/fernando/Desktop/NASA/logs/score_317134140_S109_20261204.log), SHA-256 `4693da8d9ccb7f10e3f421660d9214741d13110d78f24be63b53cd3f42c06520`.

That command contains one real acquisition, one scorer invocation without `--insample-check`, and one result-stage validator. The log contains one start and one rc=0 for each, followed by PARTIAL and BOUND. No same-operator S109 rerun is evidenced before this audit. This establishes the retained sequence, not the universal absence of unrecorded attempts.

D267's prechecks are also substantiated:

- The original pre/selection validator results are both BOUND in the journal before download.
- The supplied precheck log has **196 PASS lines, no FAIL lines, and the final `196/196 passed`**; hash `1e4e9e28530cd8ff95d28e6947133b98d7740b7f25270063f46b15bf3bd8f1b8`. The journal retains the two earlier failed setup invocations: missing arguments, then an already-existing scratch directory. Both precede the successful test run. The named log itself was overwritten by the later attempts and contains only the successful run; the journal is the evidence for those errors.
- The four retained scratch **JSON outputs**, compared directly with their saved S6/S87/S98/S107 JSONs, are byte-identical, with the stated PARTIAL/INCONCLUSIVE/PASS/PARTIAL outcomes. I did not open their FITS or rerun these checks. A/author_journal_check.json records the comparisons and hashes.

### Item 268 numerical and interpretive accuracy

All the following were recalculated from O/result_S109.json, and the outcome was reproduced by my single run:

| Statement | Independently checked value |
|---|---|
| Stacked depth | **207.0728665077848 ppm**, correctly rounded to 207.1 |
| Original random-phase sigma | **63.823163186790886 ppm**, correctly rounded to 63.8 |
| Depth/sigma | **3.2444782766680778**, correctly rounded to 3.24 |
| Original nominal 1.96-sigma interval | **81.97946666167466–332.1662663538949 ppm**, correctly rounded to 82.0–332.2 |
| Eligibility and null calculations | **25/47** predicted events; **200** shifts |
| Preprocessed cadence count and TOI-mask removals | **10,964**, **451** |
| Top-three periods | **0.9902509263381545, 0.5753627340939813, 4.287983594864557 d** |
| Original SDE values | **5.793283265604951, 4.756853248206576, 4.724095574611133** |
| Nearest listed peak's fractional period offset | **0.6119178275758363%**, outside **0.1%**; 0.61% is correct |
| Clauses / ordered outcome | **A_CONSISTENT / B_NOT_TOP3 / PARTIAL**; `alias_hits=[]` |

Evidence: A/record_check.json, A/comparison.json, the frozen config and inspected scorer. The original S108 result JSON has the same two clauses and outcome, as D268 states; I did not pool the sectors. The original result's header provenance is reproduced exactly by the scorer: DATA_REL 147, DATE 2026-11-19, camera 2, CCD 2, and the stated PROCVER. I did not separately parse FITS headers outside the locked scorer.

The retained S109 selection has one observation and **two product rows** (LC and TP), but exactly **one eligible light-curve candidate**, as D266 says. Merely retaining the TP metadata row is not a TP download. Its release field `t_obs_release=61377.0` corresponds arithmetically to **2026-12-03 UTC**; this field and the bot's reported sighting are not proofs of first public availability. The selected-record time, not the filename's timestamp or bot sighting, is correctly used by the binding rule.

The three original data/result/acquisition files have mode **0444**, consistent with D268's read-only statement. The retained command shows no additional S109 photometric analysis. Global claims about no other downloads or access remain conduct attestations supported by the inspected records, not something a local audit can prove universally.

## Qualifications to preserve in publication or future execution

1. **Retain the late-check departure, exact-comparison failure and conduct limitations.** The eventual result must not say that weekly monitoring was fully satisfied, that both executions were byte-identical, or that this reproduction adds observational evidence. Preserve D268 as the historical run account and add a dated reproduction note: there are now **two complete S109 scorer executions and two successful light-curve acquisitions** in these retained records. Do not replace the outcome of record.
2. **The original shell wrapper did not fully enforce the stated failure-label stop rule.** Static inspection of the journal command shows guards on process return codes, but no explicit test of scorer output labels before validation. The locked scorer's `finish()` exits 0 even for `INVALID_INPUT`/`REFUSED` labels; the result validator verifies binding, not a successful scientific outcome. This did **not** affect this run, whose actual output was PARTIAL and whose validator returned BOUND. For a future execution wrapper, explicitly stop and retain outputs on those labels before proceeding; also propagate a failed validator return code. Do not alter the locked scientific code or rerun S109 for this procedural improvement. Evidence: the run command retained in A/author_journal_check.json and the inspected scorer/validator source. No attack case or extra scoring run was performed here.
3. **Keep the meaning of PARTIAL and the error estimate narrow.** D268 already says only PASS satisfies both frozen clauses and that the 1.96 multiplier and depth/sigma are nominal, with no established coverage or significance interpretation. Those qualifications are appropriate and must remain. This audit does not calibrate the statistic or establish the signal's astrophysical origin.

An accurate short account is:

> On 2026-12-04, the Codex auditor independently downloaded the same Sector 109 light curve and verified its original SHA-256. One execution of the unchanged locked scorer in a fresh environment matching the recorded software versions, including Numba 0.68.0, returned PARTIAL; the binding validator returned BOUND. Exact equality was not achieved: seven floating-point leaves differed by at most 4.54 × 10⁻¹² in their respective units, while all counts, peak periods, clauses, the stacked depth and the outcome agreed exactly. The original result remains the outcome of record. This is a same-host computational reproduction, not another observational test or an independent implementation.

## Limits and actions not taken

No second scorer run, dependency experiment after seeing differences, alternative detrending, fold, period search, timing fit, centroid analysis, injection test or other photometric analysis was performed beyond the locked scorer's own computation. The binding validator reads/hashes the same authorized file; it does not perform an independent photometric measurement. Neither an exact cause for the numerical discrepancies nor bitwise portability has been established.

I did not download, open or analyse S110 photometry of TIC 317134140, its S109 target-pixel file, any S107 data of TIC 24526743 or TIC 160330868, or test-sector photometry of any other frozen star. Reading S110 selection JSONs here was metadata verification only. I did not reopen the S108 light curve or any training FITS. I did not repeat the author's 196 tests. Statements about the author's prior conduct are limited to the retained records and local journal; the journal is not a public timestamping authority. The detailed cause asserted for the missed session/check is not independently proven by the selection records alone.

I did not edit the scorer, helpers, config, lock, predictions, original result files or log. No publication, push, upload or contact was made. All new project artifacts are confined to A and this report; temporary environment/scratch work is under `/tmp`. This is not approval of a future assembled release whose exact files have not been reviewed.

## Appendix: field-by-field comparison

Every scalar or empty-list leaf is listed. “Same” means identical type and value. Slash paths identify nested fields; array indices are zero-based. The full values and differences also remain in A/comparison.json. Empty `alias_hits` counts as one leaf. All key sets and array lengths agree; equality was not decided by rounding.

| Field | Original value | Auditor value | Exact comparison |
|---|---|---|---|
| `/alias_hits` | `[]` | Same | equal |
| `/clause_a` | `"A_CONSISTENT"` | Same | equal |
| `/clause_b` | `"B_NOT_TOP3"` | Same | equal |
| `/config_sha256` | `"15ee54949875d1b6f5b8e9026916921d82d984d59649adc0db4cfe4f44e32ffd"` | Same | equal |
| `/depth_ppm` | `207.0728665077848` | Same | equal |
| `/helper_sha256/search_pipeline` | `"34e56bb1016ac31c45c73aed4115301cdcbab46977363dbb57ab060178ef2415"` | Same | equal |
| `/helper_sha256/tsearch` | `"3b691ffc47054cb898b199fa19f0e952a04c3574833de0154eb03ae9bbe54b05"` | Same | equal |
| `/lc_file` | `"tess2026277215959-s0109-0000000317134140-0311-s_lc.fits"` | Same | equal |
| `/lc_sha256` | `"ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1"` | Same | equal |
| `/n_cadences` | `10964` | Same | equal |
| `/n_eligible` | `25` | Same | equal |
| `/n_null` | `200` | Same | equal |
| `/n_predicted` | `47` | Same | equal |
| `/outcome` | `"PARTIAL"` | Same | equal |
| `/provenance/BJDREFF` | `"0.0"` | Same | equal |
| `/provenance/BJDREFI` | `"2457000"` | Same | equal |
| `/provenance/CAMERA` | `"2"` | Same | equal |
| `/provenance/CCD` | `"2"` | Same | equal |
| `/provenance/DATA_REL` | `"147"` | Same | equal |
| `/provenance/DATE` | `"2026-11-19"` | Same | equal |
| `/provenance/ORIGIN` | `"NASA/Ames"` | Same | equal |
| `/provenance/PROCVER` | `"spoc-6.1.1-20261030"` | Same | equal |
| `/provenance/SECTOR` | `"109"` | Same | equal |
| `/provenance/TICID` | `"317134140"` | Same | equal |
| `/provenance/TIMEREF` | `"SOLARSYSTEM"` | Same | equal |
| `/provenance/TIMESYS` | `"TDB"` | Same | equal |
| `/provenance/TIMEUNIT` | `"d"` | Same | equal |
| `/script_sha256` | `"f3f55c0d74733f8aa4ee6264b99c29c547990d885d5cfdd2c29c43c47baa1613"` | Same | equal |
| `/sector` | `109` | Same | equal |
| `/sigma_ppm` | `63.823163186790886` | `63.82316318679542` | **different** |
| `/software/astropy` | `"8.0.2"` | Same | equal |
| `/software/numpy` | `"2.5.4"` | Same | equal |
| `/software/python` | `"3.12.15"` | Same | equal |
| `/software/scipy` | `"1.18.1"` | Same | equal |
| `/software/wotan` | `"2.0"` | Same | equal |
| `/spoc_pipeline_field` | `"0311"` | Same | equal |
| `/toi_mask_removed` | `451` | Same | equal |
| `/top3/0/depth_ppm` | `362.59970932482844` | `362.5997093248268` | **different** |
| `/top3/0/duration_h` | `1.0` | Same | equal |
| `/top3/0/n_transits` | `16` | Same | equal |
| `/top3/0/period` | `0.9902509263381545` | Same | equal |
| `/top3/0/sde` | `5.793283265604951` | `5.793283265605756` | **different** |
| `/top3/0/t0` | `4319.4492736727425` | Same | equal |
| `/top3/1/depth_ppm` | `266.0927933803799` | `266.0927933803837` | **different** |
| `/top3/1/duration_h` | `1.0` | Same | equal |
| `/top3/1/n_transits` | `28` | Same | equal |
| `/top3/1/period` | `0.5753627340939813` | Same | equal |
| `/top3/1/sde` | `4.756853248206576` | `4.75685324820732` | **different** |
| `/top3/1/t0` | `4319.378440339409` | Same | equal |
| `/top3/2/depth_ppm` | `682.984873348377` | `682.9848733483773` | **different** |
| `/top3/2/duration_h` | `1.5` | Same | equal |
| `/top3/2/n_transits` | `4` | Same | equal |
| `/top3/2/period` | `4.287983594864557` | Same | equal |
| `/top3/2/sde` | `4.724095574611133` | `4.724095574611664` | **different** |
| `/top3/2/t0` | `4319.801357006076` | Same | equal |
| `/version` | `"1.3"` | Same | equal |
