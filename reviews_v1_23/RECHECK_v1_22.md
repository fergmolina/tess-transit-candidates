> Public copy (2026-12-07 (v1.23)): 4 local temporary paths replaced by "[reviewer temporary path redacted]". No other change.

# Re-check of the assembled v1.22 release

**Date:** 2026-11-23 UTC. **Reviewer/tool:** OpenAI Codex auditor. **Instruction:** [PROMPT_recheck_v1_22.txt](/Users/fernando/Desktop/NASA/results/PROMPT_recheck_v1_22.txt). This is a review of the assembled local bytes, without another acquisition or scoring run.

**Verdict: publish these bytes as v1.22**

This verdict assumes publication on **2026-11-23 UTC**, as requested and as specified in DECISIONS 260. I found no publication-blocking discrepancy in the requested checks. The release preserves the original outcome, reports the auditor's failure to achieve exact numerical equality, implements the forecast wording corrections, and accurately distinguishes the two re-executions. The evidence and limits are below. If publication slips to another UTC date, follow item 260: rebuild the date-dependent release and check the resulting bytes; this verdict does not cover a different build.

## Exact build reviewed

I read the assembler but did not execute or import it. Independent byte comparisons used Python's `hashlib`, `git status --porcelain=v1 -uall`, `git show v1.21:<path>`, and `git ls-tree -r v1.21`. Temporary audit programs and their detailed results are `[reviewer temporary path redacted]`, `[reviewer temporary path redacted]`, `[reviewer temporary path redacted]` and `[reviewer temporary path redacted]`; the substantive results are also recorded here.

| Artifact | Independently calculated SHA-256 |
|---|---|
| [Assembler](/Users/fernando/Desktop/NASA/scripts/assemble_v1_22.py) | `3a66bec0d6ddf0a59fe226a6f85afebfd1905e9506a474228b6c96e8c4c9e447` |
| [Public manifest](/Users/fernando/Desktop/NASA/public_release/MANIFEST_v1.22.md) | `96439826c55acdcb971a7cc0f954f23fa7889f21769238b5bd80e5d7298e2d4d` |
| [Release notes](/Users/fernando/Desktop/NASA/zenodo_upload/RELEASE_NOTES_v1.22.md) | `efcc113b101803f15e999d97ea87d2e45fc4f09290f0bb9680defec0c088fa3b` |

Both `HEAD` and `v1.21^{commit}` resolve to `efc6b62818757edd24e13f34fe2a47eea60a18b8`. There are no staged changes. The release is still uncommitted. Evidence: the Git commands above, run inside `/Users/fernando/Desktop/NASA/public_release`.

## Requested checks

| Check | Finding and evidence |
|---|---|
| **1. Manifest and release membership** | **Pass.** All **53/53** SHA-256 entries match the actual files. The manifest set equals the Git modified/untracked set, excluding the manifest itself: **7 modified files + 46 added files**, with the manifest an additional new file. No missing entry, extra entry or deletion. A filename inventory of the public tree found no `.fits`, `.fit`, `.fz` or their `.gz` variants. No FITS was opened. |
| **2. Preservation** | **Pass.** The complete v1.21 bytes are a prefix of all five specified appended files; details below. Root README has exactly one insertion and no replacement/deletion. CITATION changes only version `1.21` → `1.22` and release date `2026-11-14` → `2026-11-23`. I independently compared **287 protected files** to their Git blobs, encompassing all tracked Python files, config/lock paths, prediction CSVs and `result_S108.json`: no mismatch. This includes **68 prediction CSVs**. The exhaustive changed set independently excludes changes to other frozen records. |
| **3. Auditor quotation and interpretation** | **Pass.** The entire short quotation from the original auditor report occurs verbatim, once each, in the RESULT appendix, reproduction README, root README and release notes. I compared the literal string, without whitespace normalization. The surrounding text retains the same-host/shared-code limitations, the seven differences, and the failed exact comparison. Positive claims of byte identity for these re-executions apply to the same-operator run. The auditor's run is expressly described as not byte-identical. |
| **4. Auditor records** | **Pass.** All 23 original non-FITS files have corresponding public copies. Exactly eight differ, solely by the stated 16 temporary-path redactions; all other bytes are identical. The only extra file is the explanatory PUBLIC_COPY_NOTE. No `lc/` copy is present. The auditor report itself is byte-identical. The original ARTIFACT_SHA256 list still verifies all **23 non-FITS entries**, including the report; I deliberately did not rehash its FITS entry. The note correctly distinguishes original hashes from public-copy hashes. |
| **5. Run/acquisition history** | **Pass within the retained-record limits.** The four current narrative documents containing the historical single-run/no-reproduction statements now have dated updates. The records support **three complete scorer executions** on this light curve: original 2026-11-13, author 2026-11-19, auditor 2026-11-19. They support a **second successful light-curve download**, not a second observational test. The additional exploratory recomputation through scorer functions is explicitly disclosed. Historical review quotations and log statements remain dated records; the release does not silently rewrite them. See the evidence below. |
| **6. S107 forecast corrections and checked version** | **Pass.** Unsupported probability wording is replaced, timing bases are separated, and DECISIONS 255 corrects the noise-figure statement while preserving item 252. The optional more precise orbit/DRN discrepancy is also adopted. The `as_checked_by_auditor` file is the exact earlier checked text, verified against the archived audit tool output as well as the retained local copy; details below. |
| **7. Auditor acknowledgement row** | **No error found.** Compared the row with the archived auditor session's provider and model configuration records. I have no requested change to the author's short form. This does not independently certify the other systems' histories. |
| **8. Public log/privacy** | **No publication blocker found.** The suffix contains precisely items **237–260**, in order. I read it in full and scanned for email addresses, home/temp paths, private session/service links and signer names. None appeared in that suffix. See the assessment of the DDT passages below. |
| **9. New numerical statements and copied sources** | **Pass for the checked statements.** I recalculated the JSON differences, forecast counts, timing distances and selection intervals; inspected the saved QLP status and DDT/orbit metadata; and directly compared **16 additional public source copies** with their local originals, with no differences. Those copies comprise the five forecast files, three new selection records, two orbit snapshots, QLP status, DDT CSV, acknowledgement draft and three review/prompt files. No archive query or photometry access was needed. |

The seven modified paths are CITATION, DECISIONS, root README, monitoring README, scoring README, exploratory README and RESULT. All other manifest paths are additions. Evidence: the independently parsed manifest and Git status, not the assembler's assertions.

Prefix comparisons against v1.21 gave:

| File under the public tree | Preserved prefix, bytes | Appended bytes |
|---|---:|---:|
| `scoring_317134140_s108_s110/results/S108/RESULT_S108.md` | 9,194 | 2,610 |
| `scoring_317134140_s108_s110/README.md` | 6,780 | 964 |
| `scoring_317134140_s108_s110/exploratory/S108/README.md` | 4,471 | 477 |
| `monitoring/README.md` | 5,403 | 3,123 |
| `DECISIONS.md` | 291,667 | 34,556 |

Root README's insertion is 3,410 bytes. The local and public RESULT files are also identical. Evidence: byte comparisons with `git show`, and comparison with `/Users/fernando/Desktop/NASA/results/test_317134140/S108/RESULT_S108.md`.

## Re-execution evidence and redactions

I compared the original [result JSON](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/results/S108/result_S108.json), [same-operator JSON](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/reproduction/S108/same_operator/rerun_result_S108.json) and [auditor JSON](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/reproduction/S108/auditor/result_S108.json), rather than accepting the comparison summaries:

- Original and same-operator SHA-256: `bc62b2495c66d18c86ec5078f44abb14d965d9f2ff7dc3c02e2742d46d316b54`; exact byte identity and 22/22 equal top-level fields.
- Auditor SHA-256: `7ad62764472ad88fadb651c6526b49d527e3e13244803cd16a70430607900f26`; 20/22 equal top-level fields and 49/56 equal leaves. Every saved comparison leaf agrees with my recalculation, including types, equality flags and signed differences.
- Exactly seven differing leaves: `sigma_ppm`, and each of the three BLS peaks' `depth_ppm` and `sde`. Largest absolute difference: **8.753886504564434 × 10⁻¹²**, consistent with “at most 8.8 × 10⁻¹².” Main stacked depth **206.33598689023813 ppm**, **28/48** eligible/predicted events, **11,862** cadences, **200** null shifts, all peak periods, both clauses and **PARTIAL** are identical.

The saved auditor environment inventories support Numba **0.68.1 versus 0.68.0** while matching the five recorded versions. They do not establish the cause of the numerical differences or a complete historical dependency lock. The release correctly preserves that limitation. Evidence: `environment_fresh.json`, `environment_original_current.json` and the original [auditor report](/Users/fernando/Desktop/NASA/results/REPRODUCTION_S108_auditor.md).

The acquisition JSON records the original successful download at **2026-11-13T19:58:47.778676Z**. Auditor `download_attempt2.json` records a successful download starting **2026-11-19T15:37:40.612436Z**, **2,001,600 bytes**, with the same recorded SHA-256 `cea2619b6228e770064ed39176ad446c02320311dbd3751e15cdc0876b4331a0`. Its preceding failed request is retained. These are metadata comparisons in this re-check, not a new verification of FITS contents. Scorer and validator logs, the auditor attempts ledger, and the original auditor report support the two additional executions and BOUND results. They cannot prove that no unrecorded attempt ever occurred.

The eight redacted files and substitution counts are:

| File in the public auditor directory | Occurrences |
|---|---:|
| `attempts.jsonl` | 7 |
| `audit_plan.json` | 1 |
| `env_create.log` | 1 |
| `env_install.log` | 2 |
| `env_install_retry.log` | 2 |
| `environment_fresh.json` | 1 |
| `scorer.log` | 1 |
| `validator.log` | 1 |

I independently replaced only the actual auditor temporary-directory path tokens in the originals and compared the resulting bytes with the public copies. There were no other changes. Evidence: originals under `/Users/fernando/Desktop/NASA/results/reproduction_317134140_S108_auditor/`, corresponding public copies, and [PUBLIC_COPY_NOTE](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/reproduction/S108/auditor/PUBLIC_COPY_NOTE.md).

## S107 corrections and numbers

The [revised forecast note](/Users/fernando/Desktop/NASA/public_release/monitoring/s107_drn145/NOTE_S107_FORECAST_2026-11-19.md) now says that two eligible events for TIC 24526743 are a fragile conditional scenario, not an established expectation, and explicitly denies that the scenarios determine their probability. It labels epoch 188's **0.05987 d** DRN margin and **0.06811 d** orbit-table margin separately. [DECISIONS 255](/Users/fernando/Desktop/NASA/public_release/DECISIONS.md) supplies the requested dated correction that DRN 145 has SPOC precision/noise figures, which do not establish these targets' QLP SAP noise. The note also gives **about 0.00824 d (11.9 min)** for the orbit/DRN discrepancy. All requested substantive corrections are present.

The checked-version copy has SHA-256 `adef4ab4555dbf81ca3cce0d440d8d29091d6106a2ab1bbabd57e214e3db50e0`. Its entire text occurs in the archived auditor tool output timestamped **2026-11-19T15:36:13.521Z**, before the correction logged at 16:04 UTC. Thus this is independently identifiable as the version actually read, not merely a file carrying the author's preferred label. Its differences from the current `d9127a328e982bb6dda53d04a493f527d1d691500195af6b94bf24770e974fe2` note are the disclosed corrections and explanatory section. The earlier pre-item-254 draft is expressly not claimed to be retained.

I recounted the [forecast CSV](/Users/fernando/Desktop/NASA/public_release/monitoring/s107_drn145/s107_forecast_drn145.csv) and compared all 16 scenarios with the saved auditor metadata check:

| TIC | DRN-only eligible count | Seven template counts | Min / median / max | Fewer than two |
|---|---:|---|---|---:|
| 24526743 | 2 | 2, 2, 2, 2, 1, 1, 1 | 1 / 2 / 2 | 3/7 |
| 160330868 | 0 | 0, 0, 0, 0, 0, 0, 0 | 0 / 0 / 0 | 7/7 |

Independent subtraction using the hash-verified frozen prediction rows and the retained segment times gives **0.84788 d** and **1.05132 d** after the relevant starts for epochs 191/192, and **0.48562 d** and **0.05987 d** before the DRN ends for epochs 187/188. The orbit-based last margin is **0.068110724141 d**. Maximum segment discrepancy is **0.008244058561 d = 11.871444327840 min**. The three DRN gaps are **0.20972, 0.20972, 0.20278 d**; the expressly hypothetical even division of 2.03 d is **0.5075 d**. These support the revised rounding.

Evidence: both S107 configs' SHA-linked prediction CSVs, the saved `forecast_metadata_check.json`, the forecast script/text and direct decimal arithmetic. I did not rerun the forecast, open its historical template FITS or independently re-extract their gaps. The current note correctly states that the earlier auditor reconstruction used rounded gap summaries only. The CSV's template coverage fractions are not newly certified raw-data measurements by this review.

## Monitoring chronology and public-log assessment

Parsing the four consecutive S109 query timestamps gives:

| New query, UTC | Exact interval from previous query | Result |
|---|---|---|
| 2026-11-14 15:04:48.752292 | 19 h 10 min 2.576835 s | NONE |
| 2026-11-19 15:11:40.436476 | 5 d 0 h 6 min 51.684184 s | NONE |
| 2026-11-23 13:41:56.488457 | 3 d 22 h 30 min 16.051981 s | NONE |

The preceding query was **2026-11-13 19:54:46.175457 UTC**. All records have empty observation/product/candidate arrays. The README's minute-truncated intervals are correct and all are below seven days. The exact next deadline is **2026-11-30 13:41:56.488457 UTC**; its “no later than 13:41” wording is slightly conservative. The S110 start-of-checking time, **2026-11-26 04:15 UTC**, equals the locked config's sector-end field. Evidence: saved S109 selection JSONs and [S110 config](/Users/fernando/Desktop/NASA/public_release/scoring_317134140_s108_s110/configs/317134140_spoc_S110.json); I did not issue those queries anew.

Other metadata checks:

- [QLP status record](/Users/fernando/Desktop/NASA/public_release/monitoring/qlp_s0107_checks/head_20261123T134940Z.txt): literally `HTTP/1.1 404 Not Found`, dated **Mon, 23 Nov 2026 13:49:40 GMT**. This supports the release's recorded status statement. It is not an independently authenticated proof of past/global archive availability; the monitoring README appropriately says it does not establish every light curve's first availability.
- Orbit snapshots: comparing data rows, Nov 16 adds only `112,235,2026-12-29 03:50:00,2027-01-03 23:10:00` to Nov 11; Nov 23 adds only `112,236,2027-01-04 04:10:00,2027-01-10 18:00:00` to Nov 16. No prior data row is removed. All retain S111's last end at **2026-12-22 08:30 UTC**. The Nov 23 snapshot still lacks orbit 236's second segment and S113. Evidence: the three saved CSVs under `/Users/fernando/Desktop/NASA/public_release/monitoring/orbit_table/`.
- [DDT CSV](/Users/fernando/Desktop/NASA/public_release/monitoring/ddt/DDT104_CTL_09.01_fetched_20261119T151139Z.csv): header explicitly says **DDT 104**, **2m**, **1 target**; its sole target is **80387959**, priority **1.0**. The new prose does not promote that list to a per-sector product designation.

I find no publication-blocking privacy issue in log items 241–246. They retain short administrative statements about observing allocation, acknowledgement requirements and the author's response. There is no sender email, personal address or signer name. Item 242 does identify the signer's official role, so “signer not named” should not be interpreted as anonymity. The small `roland` reference in item 243 reproduces the already-public orbit-table creator comment, which I checked in the saved CSV. Items 247 and 255 explicitly correct the historical erroneous lock/noise statements. This is an assessment of the text supplied for publication, not independent authentication of the private email or the author's sending history.

## Nonblocking wording observations

These do not require rebuilding this release:

1. The appended exploratory README ends “Nothing in this exploratory folder is changed.” Literally its README has gained the 477-byte note. The scientific artifacts and the preceding text are unchanged, which is the evident meaning. “The exploratory scientific artifacts are unchanged” would be more exact in future wording. Evidence: the Git diff and prefix check above.
2. Historical DECISIONS 255 says the forecast's “new SHA-256” is in the note's last section. The current last section identifies the older checked version (`adef4ab4...`); the current complete hash is instead correctly supplied by this release's manifest. Item 260 already explains the checked-version provenance. This does not obstruct verification or misidentify the released bytes. Evidence: item 255, the current note and the independently verified manifest.

## Limits and actions not taken

I did **not** run the assembler, scorer, validator, forecast script or exploratory analysis. I did **not** download anything, make a live MAST/mission query, open or rehash any FITS, or access S109/S110 photometry of TIC 317134140, S107 photometry of either forecast star, or any other frozen target's test photometry. The prior auditor report documents the earlier authorized S108 reproduction; this check verifies its release representation and retained records, not a new computation of the light curve.

No new DRN/PDF examination, raw-template reconstruction, independent software implementation, astrophysical validation or test-outcome reassessment was performed. Historical non-examination, completeness of attempt histories and declaration order remain limited by the evidence and attestations described in the retained reports. I have not checked a future GitHub/Zenodo archive or any publication transaction. No commit, push, upload or contact was made. Only this report was written in the project; audit scratch files were written under `/tmp`.
