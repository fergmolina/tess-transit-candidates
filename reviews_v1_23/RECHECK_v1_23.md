> Public copy (2026-12-10 (v1.23.1)): 3 local temporary paths replaced by "[reviewer temporary path redacted]". No other change.

# Re-check of the assembled v1.23 release

**Date:** 2026-12-07 UTC. **Reviewer/tool:** OpenAI Codex auditor. **Instruction:** [PROMPT_recheck_v1_23.txt](/Users/fernando/Desktop/NASA/results/PROMPT_recheck_v1_23.txt). This is a review of the assembled release and retained evidence, without another download or scoring run.

**Verdict: publish these bytes as v1.23**

The assembled release faithfully reports the recorded S109 outcome, PARTIAL, and the computational reproduction's failure of exact equality. The numerical claims, copied records, declared redactions and preservation of v1.22 pass the checks below. The late monitoring interval, limitations of the nominal uncertainty, same-host reproduction and absence of a combined decision rule are disclosed. I found no blocking change or undisclosed replacement of a scientific record. Item 276's “all additions” is inaccurate; I regard it as a minor description of an unpublished draft's rebuild, not a reason to withhold this release. Preserve the dated correction in local item 278 for the next public log. This verdict covers only the pinned bytes below, **for publication on 2026-12-07 UTC**; it does not cover a later-date rebuild or authorize me to publish anything.

## Sources and exact scope

Paths abbreviated below are relative to these opened sources:

- **P:** [public_release/](/Users/fernando/Desktop/NASA/public_release/), compared with its local `v1.22` Git tree, commit `ab7493277b8f261fab9dc68dd4dcc665d68425fb`.
- **C:** P's [scoring_317134140_s108_s110/](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/).
- **O:** [results/test_317134140/S109/](/Users/fernando/Desktop/NASA/results/test_317134140/S109/), **text/JSON files only**.
- **A:** [results/reproduction_317134140_S109_auditor/](/Users/fernando/Desktop/NASA/results/reproduction_317134140_S109_auditor/), **text/JSON files only**, and [REPRODUCTION_S109_auditor.md](/Users/fernando/Desktop/NASA/results/REPRODUCTION_S109_auditor.md).
- The current and archived assembler source, [build-history directory](/Users/fernando/Desktop/NASA/results/v1_23_build_history/), local and public DECISIONS, [release notes](/Users/fernando/Desktop/NASA/zenodo_upload/RELEASE_NOTES_v1.23.md), selection JSONs, saved orbit/target-list CSVs, QLP HTTP-header records, prior review and prompts. No external URL was fetched in this review.

I independently calculated these full SHA-256 values; all equal the current prompt's pins:

| Artifact | Verified SHA-256 |
|---|---|
| `scripts/assemble_v1_23.py` | `290147b4cfae9464280343eaed7851e628608c669141fc28641890498b212d19` |
| `public_release/MANIFEST_v1.23.md` | `b1e7a83ff45dfe7906335091f5f5ef2f00e5fbd035292146d544d1a8654ba5d3` |
| `zenodo_upload/RELEASE_NOTES_v1.23.md` | `9d16c6276827ab9dd2aae0d5f935b42e9335bbd15cbce51343fd51329d02617c` |

The assembler was read as source only, never run or imported. The independent checks are retained temporarily in `[reviewer temporary path redacted]` and `evidence.py`, with detailed results in `integrity.json` and `evidence.json` in that directory. They use standard-library file, Git, hash, JSON, CSV and arithmetic operations; they do not execute the project's photometric code.

## 1. Manifest and release inventory — pass

I parsed every manifest row, independently hashed its file, and compared the set with `git -C public_release status --porcelain=v1 -z --untracked-files=all`.

- **72/72 hashes match**, with no duplicate manifest path.
- The manifest set is exactly **6 modified + 66 new files**. The additional untracked manifest itself is correctly excluded from its own table.
- No deletion or tracked mode change is reported. A filename inventory of the public tree, excluding `.git`, found **1,031 files and no FITS/FIT/FZ file**, including compressed forms checked by the audit.
- Local HEAD and the resolved `v1.22` commit both equal the pinned `ab749327…` baseline.

Evidence: `integrity.json`, checks `anchors`, `base`, `manifest_hashes`, `manifest_set`, `no_deletion`, `no_fits`; `git diff --summary` was empty. The six modified paths are exactly CITATION.cff, DECISIONS.md, root README.md, monitoring/README.md, TIC317134140's PREREGISTRATION.md and the scoring README.md.

## 2. Preservation of published bytes — pass

I checked the content of **all 964 files in the v1.22 tree**, independently comparing current Git blob hashes with `git ls-tree -r -z v1.22`, rather than relying solely on an unstaged diff. Exactly the six expected paths differ; the other **958 are identical**.

| File | Verified preservation |
|---|---|
| C/README.md | All 7,744 old bytes are an exact prefix; 2,164 bytes appended. |
| P/monitoring/README.md | All 8,526 old bytes are an exact prefix; 4,758 appended. |
| P/preregistration/TIC317134140/PREREGISTRATION.md | All 11,834 old bytes are an exact prefix; 1,461 appended. |
| P/DECISIONS.md | All 326,223 old bytes are an exact prefix; 29,218 appended. |
| P/README.md | Exactly one insertion, 27 lines, and no replacement or deletion. |
| P/CITATION.cff | Only `1.22` → `1.23` and `2026-11-23` → `2026-12-07`. |

All **68 prediction CSVs** under the published registrations also pass separate old-versus-current SHA-256 comparisons. The local `results/vet/317134140/PREREGISTRATION.md` equals its public copy exactly, SHA-256 `a182f0a9b637d74476e150ae62a2b3d0fdaf5d1546db52df59bef301d467f0aa`. No previously published lock, config, scorer, validator, S108 result/reproduction artifact or other scientific record changed. The current local scorer, helpers, selector, validator, S109 config and prediction CSV also match the hashes pinned in the public S109 config/lock.

Evidence: `integrity.json` (`all_prior_blobs`, `append_only`, `root_insertion`, `citation`, `predictions`, `local_registration`), and `evidence.json` (`locked_sources`, `predicted_events`).

## 3. S109 result, interpretation and reproduction — pass

### Numbers and outcome

I recalculated the arithmetic from the original `result_S109.json`, read the locked config and scorer definitions, and counted the S109 rows in the frozen prediction CSV. I did **not** recalculate photometric measurements from a light curve.

| Claim in C/results/S109/RESULT_S109.md | Independently checked value/source |
|---|---|
| Stacked depth 207.1 ppm | JSON: **207.0728665077848 ppm**. |
| Random-phase sigma 63.8 ppm | JSON: **63.823163186790886 ppm**. |
| Depth/sigma 3.24 | Division: **3.2444782766680778**. |
| Nominal interval 82.0–332.2 ppm | `depth ± 1.96 sigma`: **81.97946666167466–332.1662663538949 ppm**. |
| Frozen band and clause A | Config/scorer: **145–225 ppm**; interval overlaps it and depth/sigma exceeds 2, so **A_CONSISTENT**. |
| 25/47 eligible; 22 ineligible | JSON gives 25/47; frozen CSV contains **47 S109 rows**; subtraction gives **22**. Causes of ineligibility are not established by these counts. |
| Minimum 10; 200 usable shifts | Minimum is 10 in scorer/config; JSON records **200** shifts. |
| 10,964 cadences; 451 masked | Exact agreement with JSON's `n_cadences` and `toi_mask_removed`; no new flux-level verification. |
| Three peak periods | **0.9902509263381545, 0.5753627340939813, 4.287983594864557 d**; all printed roundings agree. |
| Three SDEs | **5.793283265604951, 4.756853248206576, 4.724095574611133**; printed 5.79, 4.76, 4.72 are correct. |
| Closest peak misses the tolerance | Offset from **0.5718634 d** is **0.6119178275758363%**, outside **0.1%**. Thus B_NOT_TOP3. Independent checks against P/2 and 2P likewise yield no alias hit. |
| PARTIAL | The ordered scorer rule gives **PARTIAL** for A_CONSISTENT / B_NOT_TOP3. It is neither PASS nor FAIL. |

Evidence: RESULT note §§Outcome and What PARTIAL means, lines 7 and 22; C/configs/317134140_spoc_S109.json; C/scripts/prereg_spoc_317134140.py, clauses at lines 24–46 and implementation at lines 100–126; `evidence.json`.

I also recounted the stored calibration trials in C/calibration/calibration_v1.3.json, retaining S6/S87/S107 and excluding S98, rather than merely checking the diagnostics prose:

| Trial type | PARTIAL recount | Percentage before rounding |
|---|---:|---:|
| 130 ppm | 82/150 | 54.6667% |
| 185 ppm | 175/300 | 58.3333% |
| 240 ppm | 52/150 | 34.6667% |
| Noise only | 107/6000 | 1.7833% |

These reproduce the note's **55%, 58%, 35%, 2%** and the diagnostics table. The note correctly identifies them as conditional descriptive frequencies in selected training noise realizations, mentions the excluded period band, and draws no likelihood ratio or calibrated S109 false-alarm probability. Evidence: RESULT note lines 39–54; calibration JSON and diagnostics; `evidence.json: calibration_frequencies`.

The result note, appended registration, scoring README, root README and release notes all keep PARTIAL's meaning narrow. They do not average S108 and S109 depths or assign joint significance. “No combined rule” is appropriate here as **no combined outcome/decision rule**: the locked config also contains a secondary pooled S108–S110 readout, explicitly never the outcome, which this release does not calculate or invoke. The advance “mostly PARTIAL” expectation is correctly described as a conditional extrapolation, not a verified predictive probability. Evidence: C/configs/317134140_spoc_S109.json (`scope`, `secondary_readout`, `advance_expectation`) and the new prose.

### Acquisition, sequence and procedural qualifications

The five public S109 result-folder files match their local text/JSON/log sources exactly. The result JSON remains `2f44635d8fa6c51a7e54f88792f6231f08052cbb9112b13dc5888b3738e618f3`; RESULT_S109.md remains `a7cfd0b5dc2484274b4dfdcd8d8f1516a947230b4315df2939380f24620a6879`.

The selected record has one observation, two product rows (LC and TP metadata), and **one eligible LC candidate**. Its 2026-12-04 **21:44:53.683736 UTC** query precedes the locked cutoff of 2027-02-28 18:55 UTC. Acquisition's selection hash, filename, recorded **1,955,520-byte** size and recorded light-curve hash agree across selection, acquisition, result and auditor download record. The JSON provenance agrees with every quoted header value: PROCVER `spoc-6.1.1-20261030`, DATA_REL 147, DATE 2026-11-19, camera 2, CCD 2. These are checks of retained records, not a new FITS-header inspection. MJD 61377 converts arithmetically to **2026-12-03 UTC**; it does not establish the first public availability time.

The run log records acquisition completion at **21:48:21.108846**, scoring start at **21:48:21**, and binding at **21:48:23 UTC**, with three return codes of zero, PARTIAL and BOUND. The precheck log contains **196 PASS lines**, no FAIL line, and `196/196 passed`. The four saved training rerun JSONs in the build-history directory equal their public S6/S87/S98/S107 counterparts byte-for-byte. The retained journal extract corroborates the plan-command timestamp **21:48:04.934** preceding the execution command at **21:48:14.885**; as the release says, local timestamps do not prove absence of unrecorded activity or provide a public timestamp.

The earlier review's two qualifications are carried forward: public item 270 corrects “two attempts” to **four failed selector invocations in two batches**, and acknowledges both the missing failure-label guard and failure to stop on a failed validator. The shorter RESULT/README summaries mention the first wrapper defect; the complete second point is present in public item 270 and the unchanged auditor report. No contrary claim of a fully enforced stop rule remains in the new summaries. The actual successful PARTIAL/BOUND run is unaffected. Evidence: RESULT lines 56–93; public DECISIONS 267–270; A/author_journal_check.json; inspected scorer `finish()` at line 161; logs and `evidence.json`.

### Auditor's result and quoted account

My new exact comparison of the two retained JSONs finds **20/22 top-level fields and 49/56 leaves equal**, with exactly the same seven differing leaves: sigma, and depth/SDE for each BLS peak. Maximum absolute difference is **4.533262654149439 × 10⁻¹²**, safely below the quoted upper bound **4.54 × 10⁻¹²**. The auditor JSON remains `638d326dfed88a8eccc42a9191c89ad544001d06a1a2cb0dfabc46c1e664b18e`. The retained inventories match all ten scientific/support package versions, including Numba **0.68.0**; this does not prove identical binaries or explain the residual differences.

The short account matches the original auditor report **word for word and punctuation for punctuation, allowing soft line wrapping**, in RESULT_S109.md, the reproduction README, root README, release notes, and public item 270. The scoring README is an accurate paraphrase. The release correctly says exact equality failed and that a same-host computational reproduction adds no independent observational test. Evidence: direct JSON comparison and whitespace-normalized quotation comparison in the two audit scripts; A's environment inventories and unchanged report.

## 4. Public copies and privacy — pass

The report at C/reproduction/S109/REPRODUCTION_S109_auditor.md is unchanged, SHA-256 `86ef06d81afad9f56bfa76554c8521d332b44016524ededa609f231c03948dbd`.

All **38 original root-level auditor files** are represented. Independently transforming each original and comparing the entire resulting byte sequence confirms only the declared changes: **46 temporary-path occurrences in 18 files**, and **one session filename in author_journal_check.json**. PUBLIC_COPY_NOTE.md's per-file counts also agree. All redacted JSON/JSONL files parse. The public copy adds PUBLIC_COPY_NOTE.md and correctly omits the light curve and empty failed-download directory.

ARTIFACT_SHA256.json is unchanged and explicitly labelled as hashes of the **unredacted originals**. I verified **38 of its 39 entries** against the original non-photometric files; the sole excluded entry is the FITS, which I did not read. The public manifest correctly hashes the redacted copies instead. Evidence: `integrity.json: auditor_file_set/auditor_redactions/auditor_report`; `evidence.json: original_artifact_hashes/redacted_JSONs_parse`; PUBLIC_COPY_NOTE.md.

I read **all of public author_journal_check.json**, including the timestamps, source line numbers, hashes and command excerpts. Its contents concern the disclosed selection/precheck/acquisition/scoring sequence; I found no unrelated conversation, private account/session path, session link, address or credential requiring another redaction. The short event hashes and line numbers support traceability without making the private journal independently accessible. Publication is acceptable in the authorized scope. The extract is still selected local evidence, not an authenticated public chronology. Project-root paths deliberately remain elsewhere in the audit records, consistently with the stated redaction policy.

## 5. Monitoring, rebuild and release wording — pass, with the minor qualification below

I recomputed the saved response digests and candidate/status summaries for **11 S109 and six S110 selection records**, using their saved metadata and an independent implementation of the relevant matching rules. All agree. No network query or photometry was involved. The new-record subset is exactly three S109 plus six S110 records.

The intervals printed in P/monitoring/README.md, lines 129–133, agree with these calculations; its whole-minute displays truncate seconds:

| Interval, UTC | Calculated duration |
|---|---|
| S109 Nov 23 → Nov 30, first check | **7 d 00:15:12.121297**, late by **15 min 12.121297 s** |
| S109 Nov 30 first → second check | 00:34:24.501288 |
| S109 Nov 30 second → Dec 4 SELECTED | 4 d 07:13:20.572694 |
| S110 locked sector end → first Nov 30 check | 4 d 09:42:10.020612 |
| S110 Nov 30 first → second check | 00:34:27.282673 |
| S110 Nov 30 second → Dec 4 first check | 4 d 07:13:27.868643 |
| S110 Dec 4 first → second check | 00:43:21.845452 |
| S110 Dec 4 second → Dec 5 | **17:18:45.663768** |
| S110 Dec 5 → Dec 7 | 1 d 23:07:55.526171 |

All six S110 checks say NONE. The last included record is **2026-12-07 14:55:08.207319 UTC**; adding seven days gives **2026-12-14 14:55:08.207319 UTC**. The printed “no later than 14:55 UTC” is conservative. Item 274's “about 17 h 19 min” rounds the same interval that the README truncates to 17 h 18 min; this is **not a numerical error or a blocker**. Local item 277 correctly explains it. Evidence: the selection JSONs, S110 config and `evidence.json: selection_intervals/intervals_and_due`.

The late S109 check remains a departure, not retrospectively cured. Its cause is explicitly **author-reported, not provable from the records** in the monitoring note. The first S108 late interval exists in correction C1, supporting “second late interval under this lock.” Two NONE checks do not imply continuous absence. The monitor's earlier sighting is distinguished from the binding SELECTED record. Evidence: monitoring lines 121–128; RESULT lines 81–88; public DECISIONS 264, 266, 270; corrections/CORRECTION_v1.19.1_2026-11-10.md, C1.

Other metadata statements check out:

| Statement | Verification |
|---|---|
| Nov 30 orbit snapshot | Multiset comparison with Nov 23 adds exactly the S112/orbit-236 segment **2027-01-10 23:00 → Jan 17 16:35 UTC**. No S113 row. |
| Dec 7 orbit snapshot | Against Nov 30, four old 102/215 rows are replaced by six rows labelled 102/215, 102/216 and 103/217, with new breaks **Apr 2 11:25–13:00** and **Apr 15 15:05–20:05 UTC**. One S113/237 segment is added: **2027-01-17 21:35 → Jan 23 21:45 UTC**. That establishes its listed start, not its final end. |
| S111/S112 ends | Listed ends remain **2026-12-22 08:30** and **2027-01-17 16:35 UTC**. |
| S102/S103 are not test sectors of these locks | Inspected published config JSONs: 58 top-level sector configs; neither 102 nor 103 occurs. This does not audit all historical uses of the old orbit labels. |
| S112 target list | CSV contains **12,268 distinct TIC IDs**; **80387959, camera 3, CCD 4** is present; **120517801** is absent. Creation header says Nov 23 **EST**; the fetch is labelled Nov 25. It is correctly treated as an early observation. The designation tool requires a complete snapshot at/after sector end, including a next-sector row; no designation is claimed here. |
| QLP headers | All five included records contain HTTP **404**, with dates **Nov 23 15:43:46 GMT**, **Dec 4 22:32:03 GMT**, or **Dec 7 14:56:06 GMT**, as printed. The revised text reports directory-status requests, not proof that all QLP products were unavailable. |

Evidence: P/monitoring's named orbit-table, target-list and QLP-header files; `evidence.json: orbit_diffs/target_list/QLP_status_records/no_102_103_test_config`; P/scoring_s111_80387959_120517801/README.md, “Product of record,” and target_list_designation.py lines 15 and 113. The claimed contemporaneous absence of the S113/S114 target lists rests on public/local item 263; these two HTTP responses are not among the five QLP-header files and were not independently refetched here.

The archived Dec 4 assembler hashes to `6e8731308af35b81224a2c5c27f9051a39aa6bb232f56c98d3de19b4789b7d75`. Independently running **the text utility `diff`**, not either assembler, reproduces the saved diff exactly (`612267c86e6e153d72cf6c8976c21333ba9ca6298dd435fdce25d414677da6c8`). Its changes match the prompt's additions and wording replacements. The new “Rebuilt” paragraph accurately distinguishes the Dec 4 draft from the Dec 7 assembly and retains the same result/note/auditor evidence. Verification of the latter uses original artifact hashes, old assembler pins, current source copies and item 272's RESULT hash. The claimed four invocation attempts and intervening resets are a retained build account, not events independently witnessed in this re-check; there is no saved complete Dec 4 assembled tree here to compare wholesale.

## 6. Public log and minor wording observations

The appended public log contains **exactly items 261–276, in order**. I read the complete suffix and scanned it for e-mail addresses, private paths, session links and personal names; none requiring removal was found. The earlier public log remains untouched. Items 277–278 are local only, as the prompt states. Evidence: byte-prefix check, numbered-entry extraction, privacy scan and manual reading of P/DECISIONS.md from line 2822.

| Severity | Issue | Disposition / exact wording for future use |
|---|---|---|
| Minor; **not blocking** | Public item 276, “Changes … all additions,” overlooks replacements of dates, counts, last-NONE/next-due statements and other wording. Verified against the archived/current assembler diff and local item 278. | I do **not** require a rebuild just for this phrase. It describes changes to an unpublished draft; item 276 already describes rebuilding with the new date, and the current scientific evidence and v1.22 prefixes are intact. Publish item 278's dated correction in the next log. Concise correction: **“The rebuild added the listed records and also updated dates, counts, monitoring deadlines and descriptive wording; the scientific records were unchanged.”** |
| Minor completeness suggestion; **not blocking** | The short wrapper summaries mention the missing scorer-label guard but omit failure to stop on a failed validator. Verified in RESULT lines 89–93, README/release-note summaries, versus public item 270 and the unchanged auditor report. | The release as a whole discloses both. In future summaries add **“It also did not stop on a failed validator return code.”** The actual PARTIAL/BOUND run is not invalidated, and no scorer change or rerun is warranted. |

The 17 h 18 min / “about 17 h 19 min” discrepancy is ordinary truncation versus rounding, already reconciled above. I found no other factual or numerical error in the new result account within the checks performed.

## 7. Prior review and prompt copies — pass

P/reviews_v1_23/RECHECK_v1_22.md differs from the local original **only** by the declared two-newline public-copy header and **four temporary-path substitutions**. The source hash is `2efc6c59dd158af82e2df57f29bbfce3e8071f0dfd61f9a03d7b38c1b392c419`; the public-copy hash is `04c74a3ea69624a2b0448f8998031f116b04fbc1fdaba893103eb7a26646c817`.

Both copied prompts are byte-identical to their local sources:

- PROMPT_recheck_v1_22.txt: `537dc45184ff835f9e6f82572d4a0a8467509e9b8e3bb04b2db94e7040cb10bd`.
- PROMPT_reproduction_S109.txt: `263a386d7fe6fbcd3f8a6d535e2487fe3a9d5a6f28333fa159bfdf9c6e8759af`.

Evidence: independent original-to-copy transformations and whole-file comparisons in `integrity.py`; manifest SHA-256 verification.

## Checks performed and limits

The principal reproducible commands were `python3 -I -B [reviewer temporary path redacted]` and `python3 -I -B [reviewer temporary path redacted]`, together with read-only Git status/tree/blob/diff commands and targeted source reads. The completed checks passed. My temporary evidence script initially assumed the two shared helpers were inside the scoring subdirectory; that read failed, I located them in P/scripts/, and corrected only the temporary audit script before the successful run. No project scoring command was invoked by this correction or review.

I did **not** run/import the assembler, scorer or result-stage validator; repeat the 196 tests; download, open or hash any FITS; inspect S110 photometry, the S109 target-pixel file or another frozen target's test photometry; make a new MAST query; create a light-curve plot; or perform new photometric analysis. The stored S109 summaries and prior auditor records are the evidence for the photometric result and its earlier acquisition/reproduction. Recorded LC hashes were cross-checked across those records, not recomputed from the binary file now.

The saved HTTP/selection records cannot prove continuous archive availability, absence of unrecorded activity, or the exact first release time. I did not inspect the full private author journal anew: I verified preservation and appropriate disclosure of the already retained selected extract. The late-check cause, no additional downloads/analysis, and historical unpublished-build/reset claims remain conduct attestations to that extent. I did not independently audit the monitoring job's live scheduling or make fresh observations of the current archive; “last NONE” and deadlines here describe the assembled snapshot. Matching version strings does not establish identical binaries or explain the seven floating-point differences.

No commit, push, upload, publication or contact was made. The only project file written by this re-check is this report; audit scratch files are under `/tmp`. This verdict approves the accuracy of the specified assembled release, not statistical validation of the companion or a change to any locked outcome.
