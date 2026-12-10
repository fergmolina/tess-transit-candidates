# Decision log — TESS multi-year transit search (started 2026-10-17)

1. Environment: Python 3.12 venv (.venv) with lightkurve 2.6.0, astropy 8.0.2, numpy 2.5.4, scipy 1.18.1, batman, TLS 2.0.1, wotan 2.0, emcee, tess-point. Python 3.14 rejected (no batman/distutils).
2. Reference method (Rabtsevich 2026, Zenodo README): searched 126,246 stars (Tmag<=11.5) in S98, traced back to S6/S32 (FFI products), LEO-Vetter + TRICERATOPS FPP, archival false-alarm test with 20,000 fake-period trials, pre-registered S110 transit times (~4 min 1-sigma).
3. Target selection (this work): newest sector with SPOC 2-min LCs on MAST = S107 (12,998 targets, southern field dec -43..-9). Built TIC->sectors map from all 107 MAST bulk scripts (592,581 unique 2-min targets). Kept S107 targets with 2-min data in >=2 calendar years: 9,283. TIC query -> dwarf filter (Tmag<13.5, Teff<6000, R<1 Rsun or (R missing & Teff<4200), logg>4 or missing, lumclass!=GIANT): 1,637 targets, 6,720 LC files (14 GB).
   Rationale: small stars make shallow signals detectable; multi-year baseline is required by the brief; 2-min SPOC data allow 1-hour transits and TPF centroid vetting.
4. Known-signal exclusion set: TOI (8,151), CTOI (5,138), NASA Exoplanet Archive confirmed (6,144 w/ TIC), SPOC TCE stats tables for all 132 single+multi-sector runs (341,351 TCE rows, 75,503 unique TICs). Match by TIC and by period incl. 2x, 0.5x, 3x, 1/3x aliases (1% tol).
5. Search: per-sector biweight 0.5 d detrend, upward-only 5-sigma clip, quality==0, PDCSAP. Per-sector BLS (6-min bins, P 0.5-13 d) + stitched BLS (10-min bins, P 0.5-20 d, log-f grid oversample 2). SDE = (power - running median)/robust MAD. Ranking on stitched SDE, Ntr>=3, per-year depth consistency.
   Speed: 21 s/target after binning (was 150-350 s unbinned). 11 workers.
6. Positive control (TIC 4206066): both reported signals recovered as top-2 stitched peaks (see results/control_TIC4206066/CONTROL_SUMMARY.md). Single-sector SDE 7-9 only.
7. Early TLS attempt with use_threads=12 deadlocked in a multiprocessing pool on macOS; TLS is now run single-threaded and only in narrow period windows for refinement.
8. v1 search (no edge trim) found its SDE>9 'candidates' were all gap-edge ramps repeating at ~13.7 d (TESS orbit). Added trim_edges (0.3 d around gaps >0.25 d and sector ends) and restarted search as v2; v1 outputs kept in results/search_v1_notrim.
9. Ranking bug fixed: astropy BLS `depth_half` is the depth at P/2, not the secondary eclipse; `depth_phased` (model shifted by half a period) is the secondary. With the wrong statistic every known planet failed the "no secondary" cut. Odd/even cut relaxed to <5 sigma (two marginal known TOIs failed at 3 sigma).
10. TLS refinement on multi-year stitched data returned implausible durations (0.06-0.08 h) even for a confirmed planet (TIC 12421862); replaced by a fine-grid BLS refinement (P +-0.5%, 4001 steps, durations 0.5-1.5x). TLS kept behind --tls as an optional cross-check.
11. Mean in/out difference image is dominated by a pointing-jitter dipole for ~1000 ppm signals (seen on the confirmed planet). Replaced by (a) in-vs-out shift of SPOC MOM_CENTR1/2 after masked detrending (known planet: 0.8 sigma) and (b) per-pixel detrended depth map / flux-loss centroid (known planet: 0.46 px from target).
12. Blind test rewritten after advisor review: training years only -> fresh full BLS (same grid) must rank the candidate period in its top 3 -> training-only shape fit, transit times and linear ephemeris -> predicted holdout transits measured against a 1000-trial random-phase null. Known planet: rank 1 in all five holdouts, p<0.001.
13. Null calibration: inverted-light-curve (2-F) search per candidate (vet.py) and on a random subset of each pool (null_calibration.py) sets the empirical SDE threshold; SDE>9 alone is NOT a detection (median noise top-peak SDE ~8).
14. Pool B added: QLP FFI light curves for 3,413 bright dwarfs (Tmag<=11.5, Teff<=5300, R<0.85) in the newest QLP sector (S104); 21,222 files from sectors 1-104. QLP loader handles DET_FLUX/KSPSAP_FLUX and NaN error columns (sectors >=94).
15. Future transit windows use the official tess.mit.edu TESS_orbit_times.csv (through S111); tess-point 0.9.5.post1 has pointings through S134. Control star correctly maps to S110.
16. Pool A outcome: 17 filtered signals with SDE>9; 4 vetted in full. 299903841 = blend (SAP/PDCSAP 466/2738 ppm, centroid 9 sigma, pixel loss 39" off target). 313934283 = noise (inverted margin -0.7, not recovered in training years). 176798599 = 8 clean events in 2025-26 but every odd epoch in Cycle-8 data gaps; 2018 (S4) and 2020 (S31) FFI data exclude a 3000-ppm transit at the predicted phase (5-8 sigma) -> rejected (lesson: BLS over 1e6 periods will place missing epochs in gaps; always test archival sectors).
17. 317134140 (TOI-2514 host): 0.5719-d, ~185 ppm. Season-holdout blind tests pass (4/5 seasons at 2.8-7.6 sigma at exactly the predicted phase), S33 FFI blind BLS top peak, independent lightkurve pipeline recovers it in S98 and S107 alone, pixel/centroid/aperture tests on target, no secondary, odd=even, density consistent. Caveats: S32 non-detection (3 sigma below expectation; TOI-2514.01 is recovered there), depth chi2 18.5/5; TESS cannot exclude a 1.1437-d equal-eclipse EB companion within ~1". Known TOI-2514.01 itself is only recovered in 2020-21.
18. Ephemeris errors: grid-limited at first; fixed with a 2-stage grid + quadratic covariance in grid-step units (unscaled lstsq gave NaN). Jackknife spread of P is 2x the formal error; conservative 1-sigma 6 min quoted for S108-S110.
19. Null calibration v1 (inverted LCs, top peak only) is dominated by stellar-variability bumps (34% > SDE 9); v3 applies the identical physical + 2-year cuts to the inverted peaks.
20. Filtered null (400 inverted LCs, same cuts): max SDE 14.3; >=13.2 in 0.8%, >=14.3 in 0.2% -> ~4 false positives expected at the candidate's SDE across Pool A. Season-holdout blind test applied to the strongest inverted null signal (TIC 120896927) PASSES at 3-7 sigma -> the holdout test is not independent of a multi-year stitched selection. Only data outside the selection (FFI-only S32/S33 for 317134140; future S108-110) count as independent. Report revised (section 7.1).
21. Pool B (QLP) ranking showed strong period clustering (12.7-14.1 d and 18.9-19.9 d; 29% of SDE>9 top peaks in 12.5-14.5 d): FFI scattered-light systematics. Added a period-density flag (0.4% log bins, >5x local median and >6 objects) and the yrs_det>=2 / not-near-orbit cuts -> 106 clean survivors; 80 triaged.
22. triage.py crashed on single-event targets (GridSpec slice with ncol=1); fixed by ncol=min(6,max(2,nev)).
23. vet.py pixel tests are SPOC-TPF only. Wrote scripts/ffi_pixel_test.py (TESScut 11x11 cutout, per-event local-baseline depth map, flux-loss centroid, depth vs aperture radius) and scripts/tesscut_forward_test.py (own aperture photometry of later sectors, prediction vs random-phase null + blind BLS). Added EXCLUDE_SECTORS env var to vet.py for sectors with unusable QLP data.
24. Pool B vetting: 234520293 = 3/2 harmonic of its own SPOC TCE (0.37636 d); 367223147 (0.5303 d, top peak in 5 sectors over 7 years!) = off-target blend by depth map (loss centroid 1.4-1.6 px off, depth rising with aperture) and rho* 3x off; 469939201 = off-target + forward test in S96/S103/S104 with own photometry gives -57+-56 ppm where >=290 expected; 119221437 = off-target (1.15 px); 120707329 vanishes in 2026; 364788827 depth varies 225-3664 ppm (contamination 0.5).
25. TIC 89247735: three 34-41 sigma single-sector transits (S66, S93, S104) at P=18.3231 d. Aliases P/n (n=2..12) excluded by 4-43 covered empty epochs; coprime epoch differences (40, 19) make 18.32 d the longest period. On-target by TESScut depth map in all three sectors (loss centroid <=0.18 px; neighbour at 0.46 px would need 23% eclipses). Shape flat, rho* consistent, no secondary, SAP=DET, Gaia single, no catalog entry (TOI/CTOI/TCE/confirmed/ExoFOP). Classified as candidate pending RV. Ephemeris from 3 timings, predictions frozen (SHA-256 84fbf94d...). TESS will not revisit before S134 -> ground-based follow-up is the falsification route.
26. Pool B inverted null (300 stars, same cuts): max filtered SDE 11.6, 0/300 above 12; but the inverted null underestimates dips from asymmetric scattered-light systematics (clusters at 13.5/19 d), so it is quoted only as a lower bound on the Pool-B false-positive rate.
27. Final review fixes: vet.py per-transit timing errors were grid-floored (121 steps over 1.2 durations = 1.2 min); re-timed TIC 89247735 on a 0.24-min grid with rescaled errors (1.6-2.2 min), ephemeris P=18.323126+-0.000058 d, predictions re-frozen 21:28:13 UTC (SHA af83f110...) with pre-freeze epochs flagged as retrodictions. Depth-vs-aperture cannot separate an 8-9.5" neighbour inside the 1-px aperture; only the loss centroid does (<=0.15 px toward it vs 0.46 px expected). Pool B known-signal recovery broken down (22/54 recovered, 14 outside grid, 12 RV non-transiting, 2 second planets, 1 at 170 ppm, 2 CTOIs without depth).
28. External adversarial review (independent agent; results/external_review/REVIEW.md). Found a FOURTH transit of TIC 89247735 at epoch 118 (S93) hidden by the QUALITY==0 mask (QLP bit 2^30, orbit-start ramp); verified on raw SAP flux (10,500+-360 ppm box, no background excursion); +3.4 min from the v1 prediction. Built v2 ephemeris from four events (scripts/final_ephemeris_89247735_v2.py, raw SAP + local linear baseline): P=18.323077+-0.000070 d, predictions shift <=2 min; v1 kept frozen as test of record. Reviewer's code findings logged in REPORT.md section 9; not re-run: the quality-mask policy (keep bit 2^30 cadences, down-weight) should be adopted before any future Pool-B search. Ground observability: epochs 147-151 are behind the Sun; first full transits 2027-06-25 and 2027-08-19 (Chile); RVs can start now.
29. Single-transit search of Pool B (scripts/single_transit_search.py, single_rank.py, single_null_compare.py, single_injection.py, single_triage.py; results/single*, REPORT.md section 10). Kept QLP bit-2^30 cadences, dropped >50% flux dropouts and TESS bits 2/4/8/32/128. Lessons: (a) EBs must be removed before any field control or they poison the time bins; (b) proportional per-CCD thresholds miss sector-wide systematics - a direct +-0.1 d cross-star coincidence count vs Poisson expectation is the test that works; (c) two-event depth consistency is as common in inverted data as in real data (158 vs 160 matched stars); only >=3 events in different sectors separates TIC 89247735 from the null; (d) own summary JSONs placed in a results dir silently broke the loader glob - keep summaries in a subfolder. Injection completeness: 87-98% detection at SNR>=10, 48-76% after event cuts, 38-59% end to end (field/coincidence controls flag 27% of random times); first 0.5 d of an orbit: 40% detected, 20% end to end (5-15 injections per bin). Outcome: no new candidate.
30. All-sky scale-up (scripts/allsky_targets.py, allsky_driver.py): TIC dwarfs Tmag<=11.5, Teff<=5300, R<0.85, lumclass DWARF (~64k), tess-point sectors 1-105 (QLP on MAST ends at S105 on 2026-10-18), >=2 years required; direct-URL downloads into data/qlp_allsky (flat), results in results/search_allsky + results/single_allsky; env overrides TSEARCH_LC_DIR/TSEARCH_OUT/TSEARCH_SUFFIX added to the pipeline scripts. Quality-policy test: keeping QLP bit-2^30 cadences in the PERIODIC search (DET_FLUX) was tried and rejected - ramp residuals up to 12%, known-signal recovery 22->5 of 40, TIC 89247735 periodogram swamped by a 15-d alias; the periodic search keeps QUALITY==0 (+ >50% dropout cut, results identical to Pool B), and ramp-embedded transits are covered by the single-transit pass run on every batch.
31. Literature review flagged a QLP barycentric timing error for S99-S104 (MAST QLP page, not yet redelivered). Verified: QLP timestamps agree with a target-specific barycentric correction recomputed from FFI spacecraft times to 0.03 min (S66/S93) and <=1 min (S104). But the S104 transit TIME depends on the photometry: QLP TGLC-method 4196.8043 vs TESScut apertures 4196.8077-4196.8132 (5-13 min later); S93/S66 agree across methods to <=1.6 min. Ephemeris v3 (S104 midpoint +-6 min systematic): P=18.323172+-0.000042 d, chi2/dof 0.5/2; predictions +6.5..+8.6 min vs v2, within the +-15 min window. Also from the review: ExoFOP now accepts community candidates only after refereed publication (RNAAS acceptable only if the methodology is refereed) - CTOI submission is not available to us yet; QLP FFI product latency is ~2.7 months, but SPOC 2-min light curves appear ~3 weeks after a sector ends (S104: 23 d, S107: 18 d, file DATE headers), so the S108-S110 2-min test of TIC 317134140 runs late Oct-mid Dec 2026 as originally planned; inverted-light-curve nulls are known (Kepler DR25) to miss one-signed artefacts - use orbit-phase-preserving scrambles for the all-sky null.
32. Literature calibration applied (results/research/RESEARCH.md; REPORT.md section 11): TIC 89247735 relabelled 'transiting companion candidate (giant planet or brown dwarf)'; planet/BD prior ~1:1; Gaia RUWE/non-single-star argument withdrawn (DR3 astrometric sensitivity is at P>=10 d with a peak near 1000 d, blind to 18 d); Gaia DR3 RV diagnostics (N=14, eps 0.544 km/s, p=0.52, GoF -0.16, not variable) -> per-epoch scatter 1.6 km/s, K<~2.2 km/s, M2<~25 MJ (analyst estimate). Depth scatter across QLP sectors attributed to the S94 FIPHOT->TGLC photometry change. TIC 317134140: momentum-dump removal (+-1.5..6 h) leaves the depth unchanged (167->164+-23 ppm); TRICERATOPS installed in .venv_tri (numpy<2) and run as supporting evidence only (FPP not decisive at SNR<15). ExoFOP CTOI route requires a refereed paper (policy 2026-08-19); S108-S110 (2-min) decision expected late Oct-mid Dec 2026; v3 ephemeris script added (final_ephemeris_89247735_v3.py reproduces the frozen SHA); Gaia rv_amplitude_robust 5.7 km/s noted (consistent with noise; bound quoted as M2 <~ 25-30 MJ).

33. **Paper draft and co-author route (2026-10-18).** A refereed paper is the only door to CTOI/TOI/TFOP for TIC 89247735 (item 31). Drafted
    `paper/main.tex` (AASTeX, AJ format, single object, no planet claim; co-author placeholder; AI assistance disclosed in the acknowledgments),
    with figure and tables generated from the frozen v2/v3 JSON files by `paper/make_figure1.py`. Not compiled locally (no LaTeX), not
    committed to `public_release`, not uploaded anywhere, per the user's instruction. References limited to entries with arXiv IDs/DOIs
    fetched in the research memo plus canonical software papers marked `TODO verify`. Co-author channels and a draft e-mail in
    `paper/COAUTHOR_OUTREACH.md` (TFOP general membership, Visual Survey Group, Planet Hunters TESS, duotransit/NGTS and TESS brown-dwarf
    groups, QLP team). TRICERATOPS for TIC 317134140 finished (FPP 0.051, NFPP 0.008; informational only) and was recorded in REPORT §6.9.

34. **All-sky run reprioritised to fields TESS will re-observe (2026-10-18).** Rationale: a candidate in a field with an upcoming sector gets
    its pre-registered test from TESS itself (the Rabtsevich design), independent of any co-author. `scripts/allsky_future_sectors.py`
    (tess-point, sectors > 105) -> `catalogs/allsky_tic2sectors_future.json`: 36,103 of 57,853 targets have a sector through S134; 13,947
    have one in S109-S116 (`catalogs/allsky_priority_tics.txt`, sorted by earliest upcoming sector; 8,583 still unsearched at restart).
    Driver killed mid-batch 12 and relaunched with `--first-tics catalogs/allsky_priority_tics.txt` (resumable; per-star JSONs kept).
    Known gap: stars of the interrupted batch that have a periodic result but no single-transit result are skipped by the driver's `done`
    set; run `single_transit_search.py` on that list at the end. Note: tess-point returns a spurious sector 1751 for some stars; ignore > 134.
    Data-release deadline for freezing predictions: QLP ~2.7 months after sector end (e.g. S110 -> ~Feb 2027); 2-min ~3 weeks.

35. **All-sky priority ranking and first vetting (2026-10-18 evening).** rank.py gained TSEARCH_PARAMS (all-sky TIC table; without it dur_ratio
    was NaN for every non-Pool-B star). `scripts/allsky_testable.py` builds results/allsky_testable_soon.csv: SDE>=9 (1,238 of 36,981 stars),
    period-density flag (one hot bin), shared-time flag = excess over chance (n > max(5, 3 x expected); a plain "any sharing star" flag rejected
    606/615 because chance coincidences at 0.5 % period tolerance are ~12 per candidate), near-orbit flag, future coverage, predicted transits in
    the next sector's orbit windows, 2-min flag (S108-S110 lists; S111+ not published yet), release deadline (+80 d QLP, +21 d 2-min).
    615 candidates have a sector <= 116; 417 clean; 222 with >= 1 predicted transit in the test sector; class A (P >= 3 d, depth <= 5 ppt,
    detected every year, odd/even < 3 sigma, not a Pool-B reject, not TIC 4206066 which appears at 11.13 d = Rabtsevich's second signal) = 28,
    vetted by scripts/vet_runner.sh (vet.py, 3 parallel) -> results/vet_allsky/; one-line summaries by scripts/vet_summary_table.py.
    Rejected so far: 127132777 (rprs 0.24, b 1.15, rho 0.03x: grazing EB), 75582311 (V-shaped, rho 0.02x, SAP/DET 1.66, sector depths chi2 93: blended EB).
    TIC 30832104 (P 9.7141 d, 576 ppm, 2.2 Re, Tmag 9.7, K dwarf, next sector S110 with 3 transits, QLP release ~2027-02-14): SPOC 2-min S8+S9
    (2019) at the QLP ephemeris give 676 +- 56 ppm (12 sigma) and a blind BLS of the 2-min data alone returns 9.7053 d as its top peak
    (scripts/spoc_check_30832104.py) - independent-pipeline confirmation. No TOI/CTOI/TCE/ExoFOP entry. TIC 80387959 (4.1922 d, 757 ppm, 2.4 Re,
    rho 1.06x, blind 4/4, no secondary) also promising. Sector-scrambled null running (scripts/null_scramble.py, 300 stars, cumulative random
    per-sector time shifts 3-25 d -> results/null_scramble_allsky/). Single-transit all-sky ranking done: 1,504 duotransit pairs, inverted
    comparison not yet run. ffi_pixel_test.py now falls back to catalogs/allsky_targets.csv for coordinates.
    **Addendum (19:50 UTC): TIC 30832104 REJECTED** - ffi_pixel_test S62/S89: flux-loss centroid 2.17 / 2.02 px (45.5" / 42.3") from the target
    (+-0.06-0.10 px), same sky direction in two sectors with different orientations; the target pixel shows no loss; depth rises from ~0 at r <= 1.5 px
    to 530-590 ppm at r = 3 px. Source is a faint Gaia star ~40-46" NW (G 16.1 at 38.9" needs a 14 % eclipse; G 17.0 at 45.6" needs 33 %): a
    background EB diluted into the QLP and SPOC apertures. LESSON: a SPOC 2-min recovery of a QLP signal is NOT independent evidence against
    blending (both apertures contain the neighbour); only the pixel-level test discriminates. Run ffi_pixel_test BEFORE any 2-min cross-check or
    pre-registration. TIC 80387959 pixel test: offsets 0.17 / 0.28 / 0.22 px (+-0.10) in S63/S90/S100, depth flat-to-declining with aperture:
    on target. ffi_pixel_test writes to results/vet_qlp/<tic>/ regardless of TSEARCH_SUFFIX (copied to vet_allsky by hand).

36. **TIC 80387959 pre-registered (v1, frozen 2026-10-18 19:40:16 UTC, SHA 4652f7a3...).** TYC 8203-2056-1, K dwarf (Teff 5220 K, R 0.80, Tmag 10.5,
    116 pc, high PM). P = 4.192142 +- 0.000020 d, T0 = BTJD 4082.29250 +- 4.6 min (12 QLP transit times, chi2/dof 25.7/10, one +44-min outlier,
    conservative +-20 min quoted), depth 757 +- 41 ppm, 2.2 h, Rp ~ 2.4 Re, rho_fit/rho_TIC 1.06, odd/even 0.7 sigma, no secondary, blind 4/4,
    pixel test on target (8" G=17.3 neighbour excluded 4.8/2.8/4.3 sigma; 14" G=14.0 at 6.1/7.6/4.7 sigma), no TOI/CTOI/TCE within 60"
    (scripts/known_nearby.py, position-based). Open weakness: two-level depth (850-990 ppm 2021-23 vs ~590 ppm 2025-26, chi2 19/4; same camera,
    CCD mixed) - unexplained; quoted as x1.5 depth uncertainty. Test of record: Sector 111 (2026-11-26 to 12-22; 7 predicted transits, 3 in the
    orbit windows the orbit table covers), then S112-S114; QLP release ~mid-March 2027; check the S111 2-min list in early November.
    Tools: scripts/prereg_candidate.py (generic; restricts predictions to the star's tess-point sectors; sector spans from
    catalogs/TESS_sector_dates_future.csv (MIT Year-9 table) where the orbit table ends, flagged "span only"). NOT deposited publicly yet
    (advisor: wait for TESS-SPOC FFI depth check, the rest of class A, and the user's review). PREREGISTRATION.md wording "S110" -> "Sector 111"
    corrected by hand after the freeze; the hashed CSV is untouched.
    **Addendum: TIC 355658330 REJECTED** - pixel test S63/S89/S90: flux-loss centroid 2.24 / 2.43 / 2.07 px (43-51") from the target in all three
    sectors, target-pixel depth consistent with zero; off-target EB diluted into the aperture (also explains the 9x density mismatch). Class-A
    light-curve-only rejects: 113288623, 126526772, 127132777, 632483638 (grazing: rprs 0.24-0.30, b > 1.1, rho 0.02-0.04x), 75582311 (V-shaped blend),
    73763470 (odd/even 4.2 sigma, depth chi2 122). Parked as noise-level (SNR < 9, blind tests fail/inconclusive): 13071480, 178130889, 234059307,
    279787271, 398543433, 178155658; TIC radius missing: 12377308, 279370402. Pixel tests queued (scripts/pixel_runner.sh, bash) for the 11 that pass
    the light-curve tests: 120444365, 120517801, 140017995, 36568378, 293857021, 33480523, 71096594, 284331183, 268688836, 32077129, 235283074.
    **TIC 80387959 TESS-SPOC check (scripts/tessspoc_check.py):** independent FFI extraction (PDCSAP, S36/S37 at 600 s, S63 at 200 s) gives
    810 +- 79, 905 +- 76, 803 +- 83 ppm at the QLP ephemeris (combined 831 +- 53 ppm, 16 sigma; QLP masked-detrend depth 757 +- 41); blind BLS on
    the TESS-SPOC data alone: top period 4.19224 d, SDE 12.4. Pipeline artefact excluded; blend question rests on the pixel test (done, on target).
    TESS-SPOC has no S90/S100 products, so the 2025-26 depth drop remains untested by a second extraction.
    **Pixel-test outcomes (continued):** 140017995 REJECTED (loss centroid 1.71 / 1.43 px = 30-36" off target in S61/S88). 120444365 ON TARGET
    (0.03 / 0.19 / 0.04 px in S96/S103/S105; isolated star: nearest Gaia source able to mimic the signal is 64" away and would need 58 %);
    5.14808 d, 743 ppm, 2.45 Re, Tmag 11.06, K dwarf, seen 2018/2020/2023/2025/2026; only future coverage is S106 (observed Jul-Aug 2026, QLP
    file not on MAST as of 2026-10-18, not on any 2-min list) -> pre-registered as "sector observed, data not public at freeze"; has SPOC 2-min
    S29 and TESS-SPOC S2/S29/S69 for extraction checks. 120517801 ON TARGET by centroid (0.43 / 0.12 / 0.07 px) but a G=14.7 star 4.2" away
    needing only 1 % cannot be excluded with 21" pixels; crowded field (105 TIC entries within 60"); pre-registered v1 with that caveat
    (ephemeris test only; S111-S113).
    **Pixel-test outcomes (continued 2):** 36568378 REJECTED (1.34 / 2.04 px off in S61/S88); 293857021 REJECTED (1.53 px off in S87).
    120517801 frozen v1 (SHA cbb409bb..., 2026-10-18 20:25:07 UTC; 16 times, chi2/dof 75/14, inflation 2.3; S111 test, 8 predicted transits).
    120444365 extraction checks: TESS-SPOC S2/S29/S69 668 / 998 / 824 ppm and SPOC 2-min S29 1002 +- 116 ppm at the QLP ephemeris (blind BLS on
    the single 2-min sector alone does not find it: SDE 3.2; red noise) -> freeze v1 launched with S106 as the test of record.
    33480523 REJECTED (loss centroid 2.97 / 1.50 px off target in S89/S90; only 2 events per sector).
    **120444365 frozen v1** (SHA 64b5b026..., 2026-10-18 20:26:00 UTC): P = 5.148082 +- 0.000037 d, T0 = BTJD 4213.82117 +- 4.6 min (epoch 555);
    6 predicted transits in Sector 106 (2026-07-12 to 08-07), status "sector observed, data not public at freeze"; QLP S106 expected late Oct 2026.
    Frozen local candidates so far (none deposited publicly): 80387959 (S111), 120444365 (S106, unreleased), 120517801 (S111; crowding caveat).
    **Pixel-test outcomes (final for class A):** 71096594 REJECTED (0.91 / 1.24 / 1.31 px off in S89/S99/S100); 284331183 REJECTED (2.80 px, S87);
    268688836 REJECTED (1.48 px, S87); 32077129 REJECTED (2.44 / 1.38 px, S61/S88); 235283074 UNRESOLVED (0.37 +- 0.1 px in the single testable
    sector S87, 3 events; SNR 12.6, rho 0.17x, blind 2/4) - parked, re-test after S111. Tally: 12 stars pixel-tested, 3 on target (80387959,
    120444365, 120517801), 1 unresolved, 8 off-target blends at 20-60" (plus 30832104 = 9 of 12). Blends from faint EBs inside the large QLP
    apertures of bright targets are the dominant false-positive mode of this sample; the light-curve tests (shape, density, odd/even, blind
    years) do not catch them, only the pixel test does. For the all-sky ranking, run ffi_pixel_test BEFORE vet.py on every survivor.

37. **Sector-scrambled null result (300 random all-sky stars, scripts/null_scramble.py; ranked with rank.py, SUFFIX _nullscr).** After the physical
    cuts (198 stars): SDE 50/90/99th pct 7.2 / 8.1 / 11.3, max 23.3; 6.1 % >= 9, 1.0 % >= 12 (real search: 5.1 % and 1.5 %). The high-SDE null
    entries at P < 3 d are the same stars' REAL signals (e.g. TIC 374608381 P 0.750 d SDE 23.3 in both): shifting whole sectors preserves
    within-sector coherence, so for periods short relative to a sector the scramble is not a null (the Kepler DR25 caveat). Usable regime P > 7 d:
    null 8.2 % >= 9, 0 % >= 12, max 11.1 (n = 49) vs real 11.3 % and 2.9 %; the null does reproduce the 13-20 d orbit-cadence cluster (4 of its
    12 SDE >= 9 entries are at 13.5-19.9 d). Adopted: SDE >= 12 is above the null for P > 7 d; for P <= 7 d the periodogram statistic is not
    calibrated by any scramble and reliability rests on the per-event vetting and the pixel test (which is what decided every class-A outcome).
    A proper short-period null would need a within-sector shuffle (e.g. reversing or block-permuting cadences inside each sector) - not done.

38. **External review of the three all-sky candidates applied (results/external_review_allsky/REVIEW.md + LITERATURE_SURVEY.md).** Verdicts:
    80387959 SURVIVES, 120444365 SURVIVES (cleanest; TRICERATOPS NFPP 0.000, FPP 0.041), 120517801 WOUNDED (host not demonstrable; 4.2" G=14.7
    star; NFPP 0.062). Findings adopted: (1) cross-sector QLP depths are not astrophysical (per-sector normalisation, S94 dilution change) -
    the 80387959 x1.5 depth caveat is withdrawn (fixed-aperture 687 +- 36 ppm constant); (2) v1 ephemerides used 200-s sectors only (vet.py
    min_pts=15 + len<1000 cut dropped every 600/1800-s event and all of S10) -> scripts/prereg_v2.py (one time offset per sector, all sectors,
    cadence-aware batman, SPOC 2-min where present) -> v2 frozen for all three at 22:34 UTC (SHA 5d0e7651 / 32b5e085 / 0e6bd698); v1 kept on
    record; 120517801 v1 S111 predictions were 22-45 min early and would have failed a real signal; (3) QLP S99-S105 timestamp error < 1.5 min
    effect; (4) published pixel floors 7.5-15" - our 0.1-px centroid errors understate sector-to-sector scatter; exclusion of the 7.6" star
    of 80387959 is ~2.7 sigma. Code fixed: vet.py transit_model exp_time = real cadence; sector cut cadence-aware; time_transits min_pts
    cadence-aware. TODO from REVIEW 6: ffi_pixel_test.py background subtraction + PM correction + full-cutout PSF fit (adopt reviewer's
    pixel_review.py); known_nearby.py live VSX/Gaia-variability; 120444365 radius 0.76 Rsun (Rp 2.2 Re); blind test "4 of 5 years".
    Public deposit still withheld pending the user's review.

39. **Public deposit v1.3 (2026-10-18, user decision "go with these two").** GitHub release v1.3 (commit 24cd0de) of fergmolina/tess-transit-
    candidates: pre-registration v1+v2 files, pixel/extraction JSONs and figures for TIC 80387959 and TIC 120444365; external review and
    literature survey; report section 12; class-A outcome and testable-soon tables; pipeline scripts. The third object (wounded, host
    unresolved) is withheld: its TIC is replaced by "[withheld]" in every public copy (REPORT, DECISIONS, REVIEW, tables) and its review section
    body removed. Zenodo archives the release automatically under the concept DOI 10.5281/zenodo.23443245 (new version DOI to be recorded).
    Status wording everywhere: "planet candidate pending the pre-registered test"; not validated; not submitted to ExoFOP (requires a refereed paper).
    **Zenodo check (23:30 UTC):** v1.3 archived as record 23460915 (DOI 10.5281/zenodo.23460915), v1.2 = 23445705, v1.1 = 23443245; concept
    DOI 10.5281/zenodo.23443244 (the README cites the v1.1 version DOI 23443245 as "the DOI" - acceptable, but the concept DOI is the
    version-independent one; fix in the next release). GitHub webhook last response 409 (duplicate delivery), archive nevertheless complete.

41. **Parity package with Rabtsevich's record (user request, 2026-10-18 night).** His set: (1) preprint PDF on Zenodo (RNAAS-style, "No
    statistical validation is claimed"), (2) supporting data+code dataset record with README and md5 (3 zips, 18 MB), (3) separate
    pre-registration record (protocol PDF full+short, SHA256SUMS, frozen code zip, four-outcome rules computed by frozen code), (4) DDT
    program 100, (5) a documented prior-detection sweep ("30+ sources, 550+ searches, 340k+ alerts"). Ours now: (1) note_allsky/note.pdf
    (research-note manuscript on 80387959 + 120444365) and paper/main.tex (AJ draft, 89247735; needs Overleaf), (2) dataset_v1/ bundle with
    README, SHA256SUMS, MD5SUMS, frozen scripts, environments, reviews (third object withheld), (3) prereg_protocol/PREREG_PROTOCOL.pdf +
    scripts/prereg_test.py (frozen evaluator; retrodiction test on 80387959 S100 -> RECOVERED, 870 +- 104 ppm, offset -6 min), (4)
    ddt_80387959/ (user to send), (5) prior-detection sweep running (results/prior_search/). PDFs rendered with scripts/tex2pdf_lite.py
    (reportlab) because tectonic cannot download its bundle on this machine and no TeX is installed. NOTHING new uploaded until the
    prior-detection sweep is in and the user has reviewed.

42. **Prior-detection sweep, interim (2026-10-19 00:xx UTC; results/prior_search/).** (a) github.com/eumemic/exoplanets (pseudonymous,
    Claude-Code-built Rabtsevich-style search; first commit 2026-10-07) lists TIC 317134140's 0.5719-d second signal (first commit 2026-10-08
    03:14 UTC, tier A, with S109/S110 predictions), TIC 120444365 at 5.148151 d (2026-10-09 03:34 UTC, tier C, MES 9.0) and TIC 120517801
    at 3.282292 d (2026-10-09, tier N "neighbour < 15 arcsec"). Neither TIC 89247735 nor TIC 80387959 appears there. Our public record must
    credit these prior listings (README, REPORT 6/12, note, dataset README) -> v1.4 before any further upload. (b) TIC 80387959 has an
    UNPROMOTED TESS-SPOC FFI TCE in the Sector 63 single-sector DV run (P 4.19050 +- 0.0012 d, depth 869 +- 107 ppm, Rp 2.40 Re, MES 7.57,
    SNR 8.0; dvr.xml verified) - an automated alert, never a TOI/CTOI. Our known-signal table covered SPOC 2-min TCEs only; TESS-SPOC FFI
    TCEs must be added to catalogs/known_signals.csv for the all-sky ranking (the sweep is downloading the 51 bulk lists). Honest wording for
    80387959: "no prior candidate report; a TESS-SPOC S63 TCE at the same period exists on MAST". (c) Zenodo file contents are not indexed;
    the sweep is grepping the files of every recent independent TESS-candidate deposit (Tovar Contreras 23134068, Ozturk 23118499, 23249265, ...).
    (d) CONCURRENT (not prior) report of TIC 89247735: github.com/alejandrozarco/tess-candidates-2026, commit 5537855 at 2026-10-18 19:22 UTC
    (repo created 14:21 UTC with two other stars), same four transits, P 18.323173 +- 0.000031 d, T0 4196.80899, TRICERATOPS, Gaia limits,
    predictions to 2027-10, catalogue table; "Zenodo DOI: to be added"; does not cite our record. Our record is earlier: GitHub v1.0 2026-10-17
    23:01 UTC, Zenodo v1.1 (23443245) 2026-10-17 23:05 UTC, v1.2 2026-10-18 03:48 UTC. Priority stands on timestamps; note the concurrent
    report in the public record and consider a courteous e-mail pointing to our DOI.

43. **Prior-detection sweep final (results/prior_search/PRIOR_SEARCH.md, VERDICTS.md, query_log_all.csv): 32 services, 1,585 logged queries,
    558,074 automated alerts (341,351 SPOC TCE rows + 216,723 TESS-SPOC DV targets), 101 GitHub repos and 157 Zenodo records grepped by content.**
    Verdicts: 89247735 no prior report (concurrent Zarco report 20 h after ours); 80387959 unpromoted TESS-SPOC S63 TCE only; 120444365 listed
    earlier by eumemic (2026-10-09, tier C); 317134140 second signal listed earlier by eumemic (2026-10-08, tier A); 120517801 listed by eumemic
    (2026-10-09) and brahle (2026-10-18). Ecosystem: at least eight independent Rabtsevich-style amateur deposits in October 2026. Applied: a
    "Prior and concurrent reports" section in public README, REPORT (before section 12), dataset README, note, protocol; sweep copied to
    public_release/prior_search/ (third object's ID withheld); TESS-SPOC TCE hosts appended to catalogs/known_signals.csv (source TESSSPOC_TCE,
    period NaN). Novelty claims now read "independent rediscovery" for 120444365 and 317134140. To publish as v1.4.

44. **Three Zenodo records published 2026-10-19 (scripts/zenodo_deposit.py; result in zenodo_upload/DEPOSIT_RESULT.json):** preprint note
    10.5281/zenodo.23462434; supporting data and code 10.5281/zenodo.23462438; pre-registration protocol v1 + bundle 10.5281/zenodo.23462442.
    All CC BY 4.0, linked to the concept DOI 10.5281/zenodo.23443244 and the v1.4 release. README updated with the links. v1.4 release
    (535519a) archives automatically. Token stored by the user in ~/.zenodo_token (never echo it). DDT proposal and the two e-mails remain
    with the user (ddt_80387959/README.md, zenodo_upload/EMAIL_zarco_draft.md, paper/COAUTHOR_OUTREACH.md).
    **2026-10-19:** DDT proposal e-mailed by the user to the TESS DDT office (proposal.pdf + target_list.csv; TIC 80387959, S111-S114).
    Courtesy notice to the concurrent TIC 89247735 author filed as GitHub issue
    https://github.com/alejandrozarco/tess-candidates-2026/issues/1 (no e-mail address exists for him). The prior-detection sweep agent was
    stopped by the user with its last background job (Zenodo content grep, 32 of 157 records) unfinished; PRIOR_SEARCH.md stands as written.
    2026-10-19: TFOP general-member application e-mailed by the user to the TFOP chair.
    Note v1.1 (e-mail added) published as 10.5281/zenodo.23462857; preprint concept DOI 10.5281/zenodo.23462433.

45. **Referee review of the TIC 89247735 manuscript (results/referee_89247735/REFEREE_REPORT.md): MAJOR REVISION.** Ten major points.
    M1 is a project-wide error: every prediction file's UTC column was Time(BJD_TDB).utc without the light-travel term (geocentric arrival
    differs by up to +-8 min; e.g. 89247735 epoch 159 is 02:09 UTC, not 02:17). BJD_TDB/BTJD and all hashes unaffected; TESS tests
    unaffected; e-mailed documents (DDT, TFOP) carry dates only. Fixed: scripts/prereg_utc_fix.py produced *_utcfix.csv for all seven
    frozen files (originals untouched); prereg_candidate.py / prereg_v2.py now write geocentric UTC; public_release/preregistration/
    CORRECTION_UTC_2026-10-19.md; clock times corrected in README, REPORT, STATUS, protocol, note, manuscript. Other majors to apply in the
    manuscript: M2 (2P twin-EB not closed by the 4th transit; it is closed by flux/shape on the target and by the pixel test for the
    neighbour), M3 (depth/dilution/radius: fit on DET_FLUX vs raw depths; dilution never stated; R* error; T14 4.57 h vs "4.0"; LD coefficients),
    M4 (pixel exclusion overstated; neighbour needs 37-40 % not 23 %; calibrate centroid errors on off-transit windows; published floors),
    M5 (S104 event is 4.8 d into orbit 220, not an orbit-start ramp; flagged cadences after egress + RW-calibration windows; 6-min systematic
    ad hoc), M6 (search context: 763/3,411 SDE>12 raw, 165 pass filters, candidate rank 3; two 18.09-d look-alikes), M7 (secondary limit
    empirical scatter 298 ppm -> 2-sigma ~1,000 ppm, Teff < 2850 K), M8 (bit 31 facts: present since S56 EM2 products, 19 % in S66; MAST
    documents it as bit 13 "low precision points"), M9 (RV bound arithmetic: 2.2 km/s = 22 MJ; priors' period ranges; Gaia astrometric
    table; <1" channel quantified), M10 (4th-transit narrative: found within hours from already-downloaded data). Minor: abstract 286 words,
    UAT 2119 wrong, deluxetable* for Table 1, Figure 2 remake, TARS/Boyle bib entry, 5 wrong bib identifiers (refs_corrected.bib provided).
    Referee's own tectonic compile warmed the bundle cache: tectonic now compiles paper/main.tex locally (AASTeX, 7 pages).

46. **TIC 89247735 manuscript revised per the referee (paper/main.tex; AASTeX-compiled 9 pp via tectonic, cache warmed by the referee).**
    New computations: scripts/refit_89247735_raw.py (joint raw-SAP fit, LD 0.52/0.18: rprs 0.0977 +0.0018/-0.0012, a/R* 33.0, b 0.27 +- 0.17,
    T14 4.52 h, T23 3.66 h, rho 1.43 = TIC 1.43, model depth 11,740 ppm, Rp 8.4 +- 0.7 Re (TIC R*) / 7.9 +- 0.4 (SED R*); secondary 229 +- 127
    ppm formal, random-phase scatter 331 ppm, p = 0.14 -> 2-sigma ~900 ppm, Teff < ~2800 K); scripts/pixel_calib_89247735.py (injection of
    the real depth into 60 off-transit windows: per-window centroid scatter 0.16/0.17/0.19 px; relative formulation; chi2 target 4.0 vs
    neighbour 9.7 for 6 dof -> neighbour disfavoured at ~2.4 sigma by pixels alone; pure-noise windows give 0.5-0.7 px and are the wrong
    calibration); fig2_pixel_89247735.py (1x3 significance maps). Text: abstract <= 250 words, UAT fixed, deluxetable*, M2 twin-EB logic,
    M5 S104 description + RW windows + uniform-inflation alternative fit, M6 search context, M8 bit-31 facts, M9 RV-bound arithmetic + Gaia
    astrometric diagnostics + <1" channel, M10 narrative, TARS/QLP HLSP citations, refs_corrected.bib adopted. Required-neighbour eclipse
    37-40 %. Second referee pass launched (results/referee_89247735/REFEREE_REPORT_round2.md). Preprint NOT deposited; rev1 PDF staged.
    **Round-2 referee (REFEREE_REPORT_round2.md): MINOR REVISION, 14 required edits, all applied:** uniform-inflation fit = v2 (18.323077
    +- 0.000070, 1.2 sigma, 8 min at epoch 159); neighbour separation 7.1-7.5" at TESS epochs (8.0" at 2016.0), not 8-9.5"; centroid rms
    described as rms about the WCS target (random part 0.09-0.11 px); peak-pixel S/N 11-21; "consistent with the target"; dilution arithmetic
    (host >= 56 % of light; diluting companion >~ 1.2 mag fainter); like-for-like k comparison with Zarco (0.0977 vs 0.1075; 7.9 vs 8.7 Re on
    the SED radius; difference unexplained); Zarco cited (zarco2026, Zenodo 10.5281/zenodo.23453967); sweep stats to a footnote; Sec 6 UTC
    statement + single concept DOI; stale 0.76 RJup / 16 S / 540-560 K / 4-h fixed; per-window secondary values (+51, +320, +236 ppm);
    refs (kunimoto2025 AJ 170, 280; boyle2026 authors; claret2017; gaiadr3docs; kunimoto2022faint for TOI promotion); Figure 1 replotted
    with the raw-flux fit (legends on all panels); acknowledgments environment -> \section* (AASTeX line-number glitch). Compiled: 9 pp.
    Staged as zenodo_upload/Molina2026_TIC89247735_preprint_rev2.pdf; NOT deposited pending the user's reading.

47. **All-sky run complete (2026-10-19 ~10:40 UTC): 57,835 of 57,853 stars searched (periodic + single-transit passes).** Re-ranked with the
    TESS-SPOC-inclusive known list: known-host recovery 384/764 (50 %); 36,388 pass physical cuts; 1,737 at SDE >= 9. Testable-soon
    (S <= 116): 656, 446 clean, 253 with a predicted transit in the test sector. Round-2 class A (SDE >= 9, P >= 3 d, depth <= 5 ppt, every year,
    odd/even < 3, not near-orbit, no known source, not previously vetted): 94 near-term + 39 later (S117-134) + 36 with no future sector = 169,
    of which 18 already listed by eumemic (queued last). Pixel test FIRST via scripts/pixel_runner2.sh (two parallel queues, 3 latest 200-s
    sectors each); scripts/pixel_collect.py classifies ON/OFF/AMBIGUOUS; vet.py only for ON_TARGET. Scheduled cron for the continuation deleted
    (work started directly on the driver's completion notice).

48. **All-sky round 2 (2026-10-19 11:00-11:50 UTC): 169 new class-A -> pixel test first: 95 off-target blends, 20 ambiguous (0.5-0.9 px), 26
    unique on-target (7 no data). Full vetting of the 26 (results/allsky_classA_round2_outcomes.csv).** New CANDIDATES: TIC 183374279 (11.738 d,
    ~970 ppm, 2.5 Re, isolated K dwarf, blind 4/4, rho 1.45x, SPOC 2-min S29 1380 +- 235 ppm; nothing in the sweep corpus; v2 frozen 11:44 UTC,
    SHA 069d8298, test S106 unreleased - same timing as 120444365) and TIC 61310956 (16.538 d, ~1,140 ppm, 2.7 Re, isolated, SPOC 2-min S22+S45
    1068 +- 95 ppm = 11 sigma; no TESS coverage through S134, ground-based only; not frozen). TIC 258006047 (10.022 d, 920 ppm, 2.3 Re) passes
    everything but (a) a G=15.95 star 2.6" away (needs 7 %) is unresolvable and (b) scripts/prior_grep.py found it listed on 2026-10-08 in
    B. Murray's Zenodo 23230562 bundle ("2.1 Re on a 10.0-d orbit") -> REDISCOVERY; v2 frozen (SHA 48805ca7) as an ephemeris-only S114 test,
    note added to its PREREGISTRATION_v2.md. Eight further on-target stars are eumemic/ahrazzle rediscoveries (parked), four rejected on
    density (rho 10-30x), four on odd/even, the rest weak (SNR < 9) or marginal. Lesson: run prior_grep.py on every survivor BEFORE freezing
    (258006047 was frozen 40 min before its prior listing was found). Nothing published.

49. **v1.6 deposited (user: "Go with 279").** GitHub release v1.6 (1ba1f67): TIC 183374279 pre-registration (v2 CSV with geocentric UTC,
    ephemeris JSON, pixel and 2-min checks, vetting report, figures), README dossier, REPORT section 12.5, round-2 outcome table and
    testable table with the two withheld IDs masked ([withheld] = crowded 3.28-d object; [withheld-2] = the isolated 16.5-d candidate without
    TESS coverage, not deposited at the user's choice). Pre-registration protocol v1.2 (five objects) published as a new Zenodo version.
    TRICERATOPS (scripts/triceratops_qlp.py, 2.5-px aperture, QLP DET_FLUX fold, no contrast curve): TIC 183374279 FPP 0.031, NFPP 0.000
    ("likely planet" by the Giacalone+2021 categories, not validated). TIC 61310956 ephemeris with the SPOC 2-min S22/S45 transit times:
    P = 16.537975 +- 0.000111 d, T0 = BTJD 3262.56581 +- 10.3 min (6 sector times, chi2/dof 8.8/4) - ground-based predictions sigma ~20-25
    min in 2027 (QLP-only was ~45 min). Full prior-detection sweep for both running (results/prior_search_round2/).
    TRICERATOPS TIC 61310956 (sectors 72, 45, 22; S46 has no TESScut product): FPP 0.020, NFPP 0.000 - the lowest FPP of any object in the
    project, just above the 0.015 validation threshold and without a contrast curve; "likely planet" category.

50. **Round-2 freezes (user: "do everyone", 2026-10-19 12:45-12:52 UTC).** v2 predictions frozen locally for all 19 round-2 on-target objects
    that are not rejected on density or odd/even: 183374279 (11:44), 258006047 (11:44), 61310956 (12:45, --ground, 2-min times included),
    333735955, 203381983, 366047768, 3367979, 383617106 (12:46-12:47), 70441745, 467959906, 249813122, 376225363, 50514263, 245503256,
    36694943, 332709057, 65575657, 371421714, 91617711 (12:51). prereg_v2.py extended: --ground mode; 1-2 sector times -> period held at the
    BLS value with sigma_P = (T14/4)/baseline cycles; future sectors without published dates -> every transit listed as "undated". Seven
    objects rejected by light-curve vetting (261562226, 135425484, 92134828: rho 10-30x; 185296189, 428079143, 164661702, 124609967:
    odd/even) were NOT frozen. known_nearby: 26/26 clean. Full prior-detection sweep of all 26 running (results/prior_search_round2/).
    Public deposit of the set awaits the user's confirmation of the tiered list (candidate / credited rediscovery / marginal / weak).

51. **Round-2 referee review (results/referee_round2/REFEREE_REPORT.md, 2026-10-19 ~13:30 UTC): both objects "revise, keep as candidate".**
    Findings accepted: (a) 61310956 "independent SPOC 2-min detection, 11 sigma" was wrong - the 2-min data do not detect the period blind
    (SDE 2.9 at P); the depth at the QLP ephemeris is 1068 +- 240 ppm empirical (4.5 sigma); the v2 ephemeris double-counted S22 and S45 (QLP
    + SPOC rows) -> prereg_v2.py now keeps one time per sector (SPOC replaces QLP) and takes --version; v3 frozen for 61310956 with ground-based
    outcome rules (+-3 sigma_min, no 30-min cap, reference depth/T14 stated). (b) 61310956 was NOT "never public": its period and depth sat in
    tables/allsky_testable_soon.csv at v1.3-v1.5 (2026-10-18 23:24 to 10-19 12:16 UTC); public text must say so. (c) 183374279: quote the depth
    range 1.0-1.4 ppt and radius 2.3-2.9 Re (TIC v8.2 R 0.708), blind holdout "4 of 4 testable years" (2018 untestable), pixel offsets with
    calibrated errors (0.16-0.22 px), third S106 transit is half covered (orbit 224 ends 09:10 UTC) -> addendum appended to its
    PREREGISTRATION_v2.md (hashed CSV untouched), "data not public" verified for QLP only. (d) TRICERATOPS wording: give the 0.015 threshold,
    drop "likely planet". Public README (v1.6) carries the old 183374279 wording -> corrected in v1.7. DOSSIERS.md and the outcome table updated.
    v3 frozen 2026-10-19 14:09:02 UTC (SHA 76e89296): 4 sector times (SPOC S22/S45, QLP S46/S72), P 16.537966 +- 0.000150 d, chi2/dof 7.2/2, sigma 27.7 min at epoch 147 (reproduces the referee's refit). prereg_v2.py now reads cached SPOC files before querying MAST.

52. **v1.7 deposited (user: "all tiers", 2026-10-19 ~15:10 UTC).** GitHub release v1.7 (b944812): TIC 61310956 dossier and v3 predictions,
    corrected TIC 183374279 text, 18 round-2 frozen objects in four labelled tiers, referee_round2/, prior_search_round2/ (sweep agent hit
    a usage limit at 14:54; GitHub counts filled by the lead from the logs, completion note in LIMITATIONS_round2.md). Protocol v1.3 on
    Zenodo 10.5281/zenodo.23477866. TIC 120517801 stays withheld.

53. 2026-10-19 ~19:30 UTC — Round-3 external review (Codex) of the TIC 89247735 manuscript: major revision. Two factual errors confirmed:
    (a) QLP S104 timestamps are early by 8.02 min (the MAST S99–S104 barycentric issue; our earlier "≤1 min" check was wrong), and
    (b) the contact columns in *_utcfix.csv were not light-time corrected. Fixes: v4 ephemeris (P 18.323176 ± 0.000040 d, frozen
    19:19:21 UTC, SHA 4f6aba63…); *_utcfix2.csv; shape refit plus LD/baseline sensitivity runs; manuscript rewritten (centroid significance,
    neighbour-EB exclusion and Gaia mass limit withdrawn). v1 stays the test of record (v4 is +4.4 to +5.6 min, about 1.3σ). Nothing published;
    the utcfix2 files and the v4 freeze still need to go to the public repository on the user's go. Response: results/referee_89247735/RESPONSE_round3_external.md.
54. 2026-10-19 ~20:00 UTC — QLP clock check of all frozen ephemerides using QLP S99+ (scripts/qlp_clock_check.py; results/qlp_clock_check/).
    S105 is ALSO affected (QLP times lack the barycentric correction; not in MAST's S99–104 notice). Corrected predictions shift by
    −0.04 to +3.9 min (≤1.1σ); no outcome rule changes; dated addendum only. RULE: clock-check any S99+ QLP test data (including S106)
    against TESScut before running prereg_test.py.
55. 2026-10-19 — v1.8 published (user: "1 go"). Corrections only: GitHub c4e5594, release v1.8, Zenodo 10.5281/zenodo.23482865. The revised
    TIC 89247735 manuscript is held for a fresh review round.
56. 2026-10-19 ~20:30 UTC — Round-4 external review (Codex): major revision, all repairable. Confirmed: TESScut TIMECORR is an
    FFI-reference correction, not target-specific, so v1.8's +8.02 min was mis-derived. New method qlp_clock_v2.py (JPL Horizons TESS
    vectors): S104 correction +7.533 min; v5 ephemeris P 18.323174 ± 0.000040 d (frozen 19:57:20 UTC, SHA 216e7a4c…); revised addendum b for
    all 8 objects (shifts ≤1.2σ). Manuscript fixes applied (neighbour depth 28–31 %, flag counts, SIMBAD, etc.). Pending: v1.9 public
    correction (user approval) and a format decision (RNAAS vs AJ).
57. 2026-10-19 — Round-5 external review: minor revision; v1.9 held for 4 release-summary errors (≤1.2σ excluded 89247735; S102 grouping
    and cause; overstated round-4 response; no manifest). All fixed; qlp_clock_v2.py hardened (spacecraft-time LTT, unique controls,
    S74–79 excluded, cadence check; corrections change <0.01 s). v1.9 published on the user's prior go, conditional on this review.
    v1.9 published: GitHub d995a1f, Zenodo 10.5281/zenodo.23483639.
58. 2026-10-19 — RNAAS note drafted (paper/rnaas/note.tex, aastex701, ~1,340 words, 131-word abstract, Figure 1). Not submitted; the user submits via aas.msubmit.net after review.
59. 2026-10-19 — RNAAS note revised per external review (paper/rnaas/REVIEW_note_external.md): all 17 findings applied; new 2x2+fold figure (paper/rnaas/make_fig_rnaas.py); refs: Zarco v1.1 title/DOI, MAST notice, Horizons, Lightkurve, Kovacs, Boyle; doubled-comma fix (misc howpublished->publisher in rnaas/refs.bib). Not submitted.
60. 2026-10-19 — RNAAS note re-check (Codex): submit after minor fixes; applied (TARS -> ApJS 284, 75; caption; 200-s exposure in drawn curves; stray brace; corporate-author citation spacing; NASA SMD credit). Ready for the user to submit.
61. 2026-10-19 — Internal final review of RNAAS note: submit after minor polish, no must-fix. Applied: TARS initials (now 'Boyle et al. 2026a,b'), qlphlsp per DataCite (Huang, C. X.; official title; STScI/MAST), k and BTJD defined, 'The Astropy Collaboration', legend 'joint-fit shape'. Draft header left (AAS builds its own). Ready to submit.
62. 2026-10-19 ~18:10 EDT — RNAAS note on TIC 89247735 SUBMITTED by the user via aas.msubmit.net (manuscript AAS82560 (internal ms_id 159131); corridor: Solar System, Exoplanets, and Astrobiology; files note.tex, refs.bib, fig1_rnaas.pdf, author PDF). Awaiting editor decision (RNAAS typically publishes within ~72 h).
63. 2026-10-19 — Round 3 (user: "go with 1"): previously unvetted testable-soon signals. From allsky_testable_soon.csv (1,737 at SDE>=9) minus
    the 197 class-A vetted in rounds 1-2: clean, no known source, odd/even and secondary <3 sigma, >=1 predicted transit in the next sector
    -> 190 (results/allsky_round3.csv; excluded from class A for P<3 d [119], not seen every year [~137], depth >5 ppt [9]).
    Next sectors: S106 60, S107 17, S108 25, S109 22, S110 22, S111 44. URGENT: S106 predictions must be frozen before QLP S106 release
    (late Oct). Pixel test first (pixel_runner2.sh, two queues, launched ~22:20 UTC). Several stars at P = 18.42 d -> likely systematic.
64. 2026-10-20 ~00:45 UTC — Round 3 results. 190 -> pixel ON_TARGET 84 (TIC 4206066 = Rabtsevich's 11.13-d signal, excluded/credited) -> vet.py 83
    -> triage (scripts/triage_round3.py) 7 PASS / 8 WEAK / 68 FAIL. Prior-report grep: 115692561, 19119739 (eumemic), 333661705 (brahle),
    408110117 (Zenodo 23289478), 88407114 (killercatfish/tess-hunt). prereg_v2.py gained --clock (method-2 QLP S99+ corrections applied before
    the fit; CLOCK_NOTE in the frozen text); qlp_clock_v2.py gained a +0.033-min fallback convention when no clean control sector exists.
    15 v2 freezes made locally 2026-10-20 00:33-00:44 UTC (S106: 122522485, 206620592, 253931796, 115692561, 88407114). TRICERATOPS on the 6
    unlisted passes. Outcomes: results/allsky_round3_outcomes.csv. Issue: 253931796 sigma 45 min > the frozen 30-min cap. Nothing published.
65. 2026-10-20 — Found: the per-object TESS rule text ('within +-3 sigma (and in any case within +-30 min)', 40 files) contradicts the public protocol and the frozen evaluator (max(3 sigma, 30 min)). Protocol governs; dated clarification results/CLARIFICATION_TIMING_RULE_2026-10-20.md; template fixed. No v3 for 253931796 needed (tolerance 135 min under the protocol).
66. 2026-10-20 — Dated timing-rule addendum appended (not rewritten) to every PREREGISTRATION*.md containing the misstated phrase (40 files). Public copies follow in v2.0.
67. 2026-10-20 ~01:30 UTC — Two external/internal reviews in. (a) S106 test-procedure review (Codex): evaluator NOT READY (mean-offset
    cancellation, no duration check, brightening accepted, coverage-based false EXCLUDED, check order, undefined AMBIGUOUS, flux-column choice,
    no S106 clock gate, 120444365 reference depth/duration not locked). Its claim that prereg_test.py was never public is FALSE (in Zenodo
    protocol records 23462442/23474138/23477866 bundles). Its min(3σ,30) reading conflicts with the protocol's max(); pending timing-rule review.
    (b) Round-3 candidate review: no prior reports for 206620592, 122522485, 283913390, 196514928 (TOI/CTOI/TCE/GitHub/Zenodo); verdicts
    206620592 candidate, 122522485 marginal/candidate, 283913390 weak (5/5 years was a New-Year double count), 196514928 marginal (centroid,
    aperture-depth, RUWE 2.09, G17 star at 2"). Per-sector timing errors 2-10x too small.
    CRITICAL: S106 data were PUBLIC before every S106 freeze: SPOC 2-min S106 files downloaded 2026-10-17 12:45 local for other stars; FFIs on
    TESScut. Freezes of 120444365 (10-18), 183374279 (10-19), round 3 (10-20) all say "data not public at freeze" - false; correct wording is
    "public but not examined by us". Public files affected: README, TIC120444365 v1/v2, TIC183374279 v2, TIC70441745 v2. TIC 88407114 frozen
    fit INCLUDES S106 SPOC data (prereg_v2 fetches all 2-min sectors) -> its S106 test is invalid. No other frozen fit contains S106+ data.
68. 2026-10-20 — Timing-rule review (Codex, results/REVIEW_timing_rule.md): handled with fixes needed. Applied locally: clarification
    rewritten (true chronology: 80387959/120444365 v2 predate the protocol; impact differs whenever sigma != 10 min; scope = 37 v2 TESS files;
    evaluator limitations stated); dated corrections appended to the 3 v1 files (60-min rules) that wrongly received the addendum; generator
    template wording fixed; generator horizon bug fixed (range(1,400) left 162304222, 408110117, 53825235 with no future predictions -> need v3);
    status label no longer claims "data not public"; SPOC 2-min test sectors (unreleased list, future sectors, >=106) are never fitted.
    Draft erratum results/ERRATUM_S106_DATA_AVAILABILITY_2026-10-20.md awaiting review + user go.
69. 2026-10-20 — Erratum/clarification review (Codex, results/REVIEW_erratum_and_clarification.md): both "publish after listed fixes".
    Corrections to earlier entries (not rewriting them): item 66's "40 files" = 37 correctly affected v2 originals + 3 v1 files corrected
    later; item 67's "No other frozen fit contains S106+ data" should read "only TIC 88407114 overlaps its declared test sectors; TIC
    317134140 intentionally uses S107 training data (its tests are S108-S110)". S106 FFIs were public by mid-August 2026 (MAST S106 FFI
    script Last-Modified 2026-08-13; TICA notice 2026-08-14); S107 SPOC/FFI also public before the Oct-20 S107 freezes. Applied: erratum
    rewritten (product-specific availability, all 11 affected records incl. S107, attestation wording, 206620592 cutout disclosure,
    88407114 withdrawal, process-fix status); manifest results/ERRATUM_S106_MANIFEST.csv; dated availability notes on 11 current
    registrations + withdrawal on 88407114 v2; clarification scope/aggregation fixed; prereg_v2.py: pre-read/pre-download holdout guard
    for QLP and SPOC (dry-run verified), endpoint through 2027-12-31, explicit --reason for v>2, honest status label.
70. 2026-10-20 — v1.10 published (user: 'Do 1'): GitHub 87a9c15, release v1.10, Zenodo v1.10 10.5281/zenodo.23487718. Erratum + manifest, clarification, round-3 freezes (15 objects; 162304222 v3), dated notes, reviews. Pending (separate go): new Zenodo versions of the protocol and the two-candidate preprint; evaluator conformance procedure.
71. 2026-10-20 — Conformance evaluator v2 (user: "Go evaluator v2"). scripts/prereg_conformance.py (joint common-offset/duration box fit
    over fully covered events; dips only; per-event depth consistency; red-noise beta; duration via delta-chi2 <= 4; timing gate
    max(3σ,30) plus min() reading; precedence INSUFFICIENT > RECOVERED > INCONSISTENT > EXCLUDED > AMBIGUOUS; clock gate refuses QLP >= 99
    without a record). Design iterated on evidence: per-event-only matching failed real injections (1/3) -> joint fit; gate-confined
    search let a 20-min-late transit pass the 6.3-min gate -> local search + point-estimate timing; partial-overlap false INCONSISTENT ->
    global best. Final: synthetic 15/15; real in-sample transits 3/3 RECOVERED, nulls 0/3, injections 3/3. Calibration (60 nulls + 60
    injections) running. qlp_clock_test_sector.py (CADENCENO anchor). Locked configs configs/conformance/*_S106.json; dated amendments:
    reference values for 120444365 (855 ppm, 2.0 h) and 70441745 (1829 ppm, 1.5 h); 183374279 TESScut fallback withdrawn (test deferred
    if QLP S106 not out by 11-15). Observed: 120444365 in-sample transits +10..+18 min from v2 (sigma 2.1) - min() reading would fail.
72. 2026-10-20 — Calibration 1 (seed 2026; 3 in-sample LCs x 20 null + 20 injection phases): of runs with >=2 eligible events,
    injections RECOVERED 44/49 (90%), nulls RECOVERED 1/49 (2%), nulls INCONSISTENT 6/49 (12%), nulls EXCLUDED 11/49; 22 INSUFFICIENT
    (183374279 S105 has 2-3 transits). False INCONSISTENT came from (a) per-event "displaced" noise peaks at unrelated offsets and (b)
    look-elsewhere in the +-0.3 d joint search (SNR 5.1-5.7). Changed (before any test data): per-event displaced route removed
    (information only); INCONSISTENT requires joint SNR >= 7. Synthetic opposite50 expectation INCONSISTENT -> AMBIGUOUS (declared in
    test file). RECOVERED threshold kept at the protocol's SNR >= 5 (2% false rate disclosed, not tuned). Independent re-check with fresh
    phases (seed 7777) launched. Review prompt: results/PROMPT_conformance_review.txt.
73. 2026-10-20 — Independent re-check (seed 7777): injections RECOVERED 46/51 (90%); nulls RECOVERED 1/51 (2%), INCONSISTENT 0/51, EXCLUDED 9/51; min() reading recovers 31/51 injections. Procedure document completed with hashes and rates; awaiting external review before publication.
74. 2026-10-20 — Internal adversarial review of evaluator v2.0 (workflow, 112 agents; results/REVIEW_conformance_internal_findings.json
    is the complete record: 52 upheld blocker/major findings, none refuted; the synthesis file *_TRUNCATED.md saw only part of its input).
    DECISION: conformance-v2.0 (prereg_conformance.py SHA 0520ea58...) is WITHDRAWN as the declared procedure before publication; it was
    never published. Pure bugs being fixed now (v2.1): clock tool equal-length branch could never pass (TESScut CADENCENO is always 0);
    unequal-length branch measured a globbed file, not --qlp; clock record not validated; --allow-no-clock untraced; CSV path skips
    checks; product (ORIGIN) not enforced; no clock prior for 70441745; validation injected in raw (uncorrected) time.
    Design questions put to the user (not decided): post-gap ramp/edge policy (locked S106 epochs fall in ramp zones; 6/8 calibration
    false nulls edge-adjacent); EXCLUDED definition (displaced real transit can read EXCLUDED); operating-SNR validation (suite ran at
    ~10x real SNR; opposite +-50 min and 0.6x/1.5x durations are RECOVERED in 5-50% of realisations at real noise); out-of-sample,
    per-config calibration; declare 115692561/122522485 low-power in advance; governance statement + protocol erratum (tex:35 gives
    v1 sigma 4.7 min for 120444365; the hashed v2 CSV gives 2.1). CORRECTION to item 71: "120444365 in-sample transits +10..+18 min from
    v2" is estimator scatter (injection rms 8-12 min), not ephemeris error; the registration's S96 O-C is +0.2 +- 1.8 min.
    Holdout check after the review: no S106+ file for any test TIC was created (all agent FITS are S105 in-sample derivatives).
75. 2026-10-20 — Pure-bug fixes applied (conformance-v2.1-dev; not published; v2.0 copies kept in results/qlp_clock_v2/*_v2.0*.py):
    - qlp_clock_test_sector.py v2.1 (SHA 2e6595b0...): integer cadence alignment (TESScut spacecraft-time grid vs QLP CADENCENO; best shift
      must beat all others by >= 2 matched cadences; TIME steps must agree with CADENCENO steps; offset must not jump; >= 80% matched);
      reads only --qlp (no glob); camera/CCD-matched cutout; records config/pred/QLP/TESScut/prior hashes and an offset-state label;
      refuses sectors >= 106 without --declared-test. Reproduces all 21 published clock corrections (S99-S105) to < 1e-8 min;
      misregistered-gap file now correct (v2.0 biased +1.3/+2.6 min); no-gap and one-gap files refused.
    - results/qlp_clock_v2/70441745.json: c0 +0.0328 min from control sectors S96, S68 (run with a <= 98 guard).
    - prereg_conformance.py (SHA 9bffdd2f...): clock record must match TIC, sector, light-curve SHA-256, prediction-CSV SHA-256 and the
      event list, with finite corrections (else CLOCK_UNVERIFIED); --allow-no-clock removed; CSV only for product 'synthetic'; product
      QLP enforced (HLSP file name, ORIGIN MIT/QLP, TIMESYS TDB, BJDREFI 2457000, TICID present); header provenance, script SHA and
      software versions recorded; no-prediction sector -> INVALID_INPUT; sector rule = leading integer; median-baseline error uses
      pi/2; stale comment fixed. test_conformance.py 15/15 still pass (high-SNR suite; design caveat stands);
      new test_conformance_inputs.py 18/18 (in-sample S105 only).
    - validate_conformance_real.py v2.1: production path (FITS copies + clock tool), locked depth/T14/sigma per test, injections at
      tc - corr(tc), time-since-segment-start recorded. CONFORMANCE_PROCEDURE draft marked superseded (not for publication).
    Addendum to 75 (same day): clock record gains a "warning" when the median QLP - spacecraft offset is >= 0.5 cadence and within 10 s
    of a whole number of cadences (label error vs row misregistration indistinguishable; inspect before reporting); evaluator copies it.
    Current SHAs: prereg_conformance.py fb0cba17..., qlp_clock_test_sector.py c016ad7a...; test_conformance_inputs.py 18/18 re-run.
76. 2026-10-20 — User accepted design decisions 1-6 as recommended ("Go"). SECTOR PARTITION, declared before any further run (200-s
    sectors only; 30-min S1-26 and 10-min S27-55 QLP are a different noise regime and are not used for design or calibration):
    - DESIGN (used for the edge rule, the discriminating test and the operating-SNR suite; S96/S105 were already used in v2.0 work):
      183374279 S96 S105 | 120444365 S96 S105 | 70441745 S96 | 206620592 S96 | 122522485 S97 | 253931796 S96 | 115692561 S96.
    - HOLDOUT (calibration only, not looked at for design): 183374279 S69 S103 | 120444365 S69 S103 | 70441745 S68 | 206620592 S68 |
      122522485 S105 | 253931796 S68 | 115692561 S69. 70441745/206620592/253931796/115692561 have no holdout sector >= 99 (calibration
      runs without the clock-tool path there; stated, not simulated). S68 was used only to measure 70441745's clock constant c0.
    EDGE RULE (decision 1), derived on DESIGN sectors (scripts/conformance_edge_profile.py; results/conformance_v21/edge_profile_*):
    evaluator box depth at reference T14 on a 0.02-d grid away from known transits, z = depth/err normalised by each target's robust
    scale beyond 3 d from any edge. Declared criterion: smallest X such that every 0.25-d bin beyond X has pooled fraction |z| > 3
    <= 0.03 (interior level 0.02). Result: AFTER a data resume following a gap > 0.5 d (sector start counts) X = 1.5 d (pooled
    |z|>3 fraction 0.31, 0.25, 0.07, 0.09, 0.09, 0.06 in the 0.25-d bins to 1.5 d; 0.02-0.03 after; worst 183374279 S96/S105: z up to
    +26 in the first 0.1 d, overshoot to -5.6 at 0.3-0.4 d); BEFORE any gap > 0.1 d or the data end X = 0.5 d (0.12, 0.17 in the
    first two bins; 0.02 after; 115692561 S96 worst). After short (< 0.5 d) downlink gaps no excess (0.006, 0.000). Implementation:
    those cadences are removed before detrending; events then fail coverage/baselines by the existing rule, and the +-0.3 d search
    cannot use edge data. QLP S106 is not on MAST (2026-10-20 directory listing ends at s0105); S106 data gaps are therefore
    estimated from catalogs/TESS_orbit_times.csv (SHA 40ed1f99...) plus in-sample QLP gap patterns, never from test-target files.
77. 2026-10-20 — DISCRIMINATING TEST (decision 3), declared before running. Design sectors only (S96; S97 for 122522485; no clock path
    needed, all < 99). Per target, 40 realisations, each at a random phase in [0.2, 0.8] (seed 77 + TIC), back-projected predictions with
    the test's own mean S106 sigma_min, locked depth/T14. Five cases: null (no injection); on-time reference box; opposite offsets
    (+(gate+20) min on even epochs, -(gate+20) min on odd epochs, so every event lies 20 min outside its gate); 0.6 x T14; 1.5 x T14
    (reference depth, on time). Edge rule (item 76) in force.
    ADD-ON (timing split), defined now: when the joint rule gives RECOVERED, split the eligible events by epoch parity; for each half,
    stack (inverse variance) at the joint duration over the same local offset window and take its best offset; the add-on requires both
    halves non-empty and both best offsets |o| <= gate. Otherwise the outcome becomes AMBIGUOUS. Reported as outcome_with_split.
    Claimed behaviour to restore (v2.0 document): opposite offsets and 0.6x/1.5x durations are not RECOVERED; on-time reference
    transits are. Judged per target: false RECOVERED (null, opposite, 0.6x, 1.5x) and on-time RECOVERED rates with Clopper-Pearson 95%.
    Decision rule: if with the add-on every target has opposite-offset RECOVERED <= 10% and on-time RECOVERED loses <= 10 points vs
    without, the add-on is adopted; durations are judged separately (the protocol band 0.7-1.3 cannot be resolved at per-event SNR ~1,
    so their rates are disclosed rather than "restored"). Otherwise a literal per-event evaluator is proposed to the user.
78. 2026-10-20 — Other v2.1 changes made while item 77 ran (none alters an outcome rule beyond items 76-77):
    - per_event_min_reading added (secondary readout honouring the published CLARIFICATION promise of an individual-event min()
      assessment): an eligible event matches if its own best box has SNR >= 3, depth 0.5-1.5x, duration 0.7-1.3x, |offset| <= min gate;
      met if >= 2 match. (Edited while item-77 runs were in progress; it adds an output field only.)
    - test_conformance.py relabelled LOGIC TESTS (about 10x operating SNR; not performance evidence); span widened to BTJD 97-108 so the
      edge rule does not remove the BTJD-100 event (new noise realisation, same seed and expectations).
    - S106 has no 2-min data for any of the seven targets (catalogs/target_lists/all_targets_S106_v1.csv SHA dc8eb3f1...,
      catalogs/tesscurl_sector_106_lc.sh 42daeac2...): QLP is the product under the protocol's own rule; SAP vs DET_FLUX is a departure.
    - Environment lock: results/conformance_v21/requirements_venv_locked.txt (80 packages; numpy 2.5.4, scipy 1.18.1, pandas 2.3.3,
      astropy 8.0.2, wotan 2.0). The published requirements_venv.txt files are empty (to be replaced at the next release).
    - S106 edge forecast (scripts/conformance_s106_forecast.py; results/conformance_v21/s106_forecast.*; no S106 photometry used; 7
      in-sample QLP gap templates mapped onto S106 orbit breaks): eligible events min/median/max and joint SNR (median):
      70441745 1/2/2, 10.7 | 115692561 16/19/23, 2.8 | 120444365 2/2/3, 4.8 | 122522485 6/7/10, 3.5 | 183374279 1/1/2, 4.2 (2 events
      in 2/7 templates) | 206620592 13/16/20, 5.5 | 253931796 0/1/1 (INSUFFICIENT in every template: epoch 173 falls 0.2 d before the
      mid-sector downlink break, inside the 0.5-d pre-gap zone; epoch 172 within 1.66 d of the sector start).
79. 2026-10-20 — DISCRIMINATING TEST RESULT (item 77; 1400 runs, evaluator SHA c6fdfa41... plus a readout-only edit mid-run, harness
    4807c5ec...; results/conformance_v21/discriminating_{raw,runs,summary}.*). RECOVERED, scored runs, CP 95%:
      on-time   70441745 38/40 | 120444365 34/40 | 122522485 28/40 | 183374279 39/40 | 206620592 21/40 | 253931796 40/40 | 115692561 0/40
      opposite  3/40 | 3/40 | 0 | 12/40 | 0 | 0 | 0           null 0/40 everywhere
      0.6xT14   19 | 16 | 10 | 21 | 5 | 1 | 0 (of 40)       1.5xT14  0 | 9 | 14 | 6 | 15 | 1 | 2
    With the timing-split add-on: opposite 0,0,0,1,0,0,0; on-time 38, 28 (-6 runs = -15 points), 28, 37 (-5 pts), 21, 39, 0.
    Literal per-event alternative (>= 2 events each with own best box SNR >= 3, depth/duration in band, within gate): on-time 29, 10,
    0, 26, 0, 40, 0 - power collapses for four tests.
    By the declared rule (on-time loss <= 10 points for every target) the add-on FAILS on 120444365 (-15 points; CIs overlap), so per
    item 77 the literal per-event evaluator is put to the author - with the recommendation to adopt the add-on anyway, because the
    literal alternative is far worse on every target and the add-on removes the opposite-offset failure (30% -> 2% on 183374279).
    Duration: 0.6x/1.5x T14 cannot be separated from the 0.7-1.3x band at these SNRs (up to 52% RECOVERED); disclosed, not claimed.
    EXCLUDED (old rule): displaced real transits read EXCLUDED (70441745 opposite 33/40, 206620592 5/40).
    EXCLUDED v2.1 (decision 2) implemented now: (a) max over |o| <= gate at D = ref of stacked depth + 3 err < 0.3 x ref; (b) per-event
    chi2 p >= 0.01 at the prediction; (c) no VALID fit with SNR >= 5 and depth >= 0.5 x ref anywhere within +-0.3 d. Logic suite 15/15,
    input suite 18/18 after the change. Re-run of null/on-time/opposite under the new rule launched (same seeds, so same placements).
80. 2026-10-20 — Provenance of item 79: the 1400 discriminating runs record evaluator SHA c6fdfa41... (481 runs, as launched) and
    4858c3b6... (919 runs, after the readout-only per_event_min edit); outcome logic identical. EXCLUDED re-run under the v2.1 rule
    (same seeds; results/conformance_v21/discriminating_excluded_rerun*): displaced transits read EXCLUDED 0/280 (was 70441745 33/40,
    206620592 5/40); nulls read EXCLUDED only for 253931796 (39/40) and 183374279 (1/40); 70441745 nulls 30/40 -> 0/40 because condition
    (a) (depth + 3 err below 0.3 x ref everywhere in the +-130-min gate) fails (median ratio 1.39). Kept: excluding a transit whose time
    is uncertain by +-130 min requires excluding it across that window; without (a) alternating displacements read EXCLUDED. Stated in
    advance: EXCLUDED is effectively reachable only for 253931796. Note: pandas reads the case label "null" as NaN; summaries now use
    keep_default_na=False (an interim tally that dropped null rows was not used for any decision).
    EDGE RULE OPTIONS for the author (no S106 data used): A (declared, item 76) pooled noise criterion: 1.5 d after resume, 0.5 d
    before any gap > 0.1 d. B (same 0.03 criterion, counted per target, only positions with |z| > 3 AND |depth| > 0.3 x ref): per target
    (after / before long gap or end / before short gap, d) 183374279 2.25/3.0/2.25, 120444365 1.0/0.5/0, 70441745 2.0/1.0/0.5,
    206620592 1.75/0.75/0.5, 122522485 0/1.75/1.75, 253931796 0/0/0, 115692561 0.5/0.75/1.75 (10-65 positions per 0.25-d bin).
    Forecast eligible events (min/median/max), B vs A: 183374279 0/0/0 vs 1/1/2; 253931796 0/1/2 vs 0/1/1; 120444365 3/3/4 vs 2/2/3;
    others similar. Pooled, criterion B gives the same 1.5/0.5 d as A (and 1.75 d before short gaps). Per-target noise criterion
    (|z| only) was also computed: 253931796 2.5/2.5 d, no help. Recommendation: A (pooled, larger samples); B trades one test for another.
81. 2026-10-20 — Add-on cost pinned (results/conformance_v21/discriminating_{ontime160,randsign,extra_summary}*): on-time RECOVERED,
    160 realisations: 120444365 119/160 (0.74) -> 103/160 (0.64) with the split; 183374279 151/160 (0.94) -> 137/160 (0.86). Cost ~10
    and ~9 points: at the declared 10-point limit (the 40-run figure of -15 was noise). Random-sign displacements (+-(gate+20) min, sign
    random per event; the split by epoch parity defeats only alternating patterns): false RECOVERED 183374279 8/40 -> 5/40, 120444365
    3/40 -> 1/40 (8/40 and 1/40 INCONSISTENT). Disclose: the split check does not catch random-sign displacements reliably.
    STATUS: design paused for two author decisions (add-on vs literal per-event evaluator; edge rule A vs B). Holdout calibration
    (scripts/conformance_calibrate_holdout.py, ready, not run) waits for the final design. Drafts: results/GOVERNANCE_S106_TESTS_DRAFT.md
    (hierarchy, departures, tex:35 erratum sigma 4.7 -> 2.1), results/conformance_v21/requirements_venv_locked.txt. Nothing published.
82. 2026-10-20 — AUTHOR DECISIONS: keep the timing-split check (A) and the pooled edge rule (B, option A of item 80). Implemented as
    conformance-v2.1-rc1 (prereg_conformance.py SHA 590502679b335e8b93f7f30612dda58894112fbbf83f0fb62f8b0acbaf5ac684): the split check is now part of the outcome of record (joint-only outcomes
    kept as readouts); odd/even depth diagnostic added (information only); docstring updated (edge rule, split, EXCLUDED). Logic suite
    15/15, input suite 18/18. Configs regenerated (reference values unchanged; evaluator string v2.1, evaluator_sha256, both frozen-
    evaluator commands locked (SAP_FLUX = same inputs; DET_FLUX = protocol column), edge rule, 183374279 stricter clause recorded);
    v2.0 configs kept in results/conformance_v21/configs_v2.0_backup/. Holdout calibration launched on this SHA (N = 40 per case, cases
    null/ontime/displaced, 9 holdout sector-target pairs). The evaluator is not edited while it runs.
83. 2026-10-20 — Pre-review packaging: GOVERNANCE draft corrected (raw-SAP wording: reference depths are raw SAP, ephemerides also
    use SPOC 2-min; 183374279 values come from the post-freeze addendum; T14 rule: shape fit has no T14 field so BLS 2.0/1.5 h were used,
    shape-implied 2.18/1.97 h; superseded 120444365 v1 S106 file; changes from earlier commitments; TESScut cross-check withdrawn for
    all seven). New results/CONFORMANCE_PROCEDURE_v2.1_DRAFT.md and results/PROMPT_conformance_review_v21.txt (the v2.0 prompt is stale).
    Holdout integrity: 907 S106 files on disk (other stars' SPOC 2-min, withdrawn 88407114, third-party sweep files); none is, or
    mentions, any of the seven test TICs (file names and text grep only; no file opened as photometry).
84. 2026-10-20 — HOLDOUT CALIBRATION done (1080 runs, all on evaluator SHA 59050267..., the SHA in the regenerated configs;
    results/conformance_v21/holdout_calibration_{runs.csv,report.md}; scripts/conformance_calib_report.py). Nulls falsely RECOVERED
    0/352 scored (N_eff 25 in total; 95% upper bound 0.14 per test; family-wise rate not constrained beyond that). On-time RECOVERED:
    70441745 37/40 | 120444365 32/72 (S69 4/36, S103 28/36) | 183374279 45/80 (S69 8/40, S103 37/40) | 206620592 15/40 |
    122522485 0/40 (design S97, a double sector, gave 28/40) | 253931796 38/40 | 115692561 0/40. Displaced -> INCONSISTENT: 31/40,
    12/72, 31/80, 0, 0, 37/40, 0. Nulls -> EXCLUDED: 253931796 37/40, 183374279 7/80, 120444365 1/72, others 0. Holdout power is lower
    and more sector-dependent than design power; the procedure draft and the amendment drafts
    (results/conformance_v21/REGISTRATION_AMENDMENTS_DRAFT.md, not appended) state the holdout figures. Package ready for external review.
85. 2026-10-20 — Provenance and packaging (advisor check before review): evaluator SHA of the item-80/81 runs: EXCLUDED re-run 840
    runs, 160-run on-time and random-sign runs 400 runs, all 17c6ca71... (after the EXCLUDED rule, before the split promotion; their
    "outcome" is joint-only, "outcome_with_split" carries the split). Holdout calibration: 59050267... (= configs). Harnesses now also
    record outcome_joint_only; scripts/conformance_disc_analyse.py added. Procedure draft: edge-rule wording, other uses of holdout
    sectors (clock validation S103/S105 timestamps only; S68 c0), "INSUFFICIENT = no TESS test" for 183374279/253931796 (no sector
    through S134), clock warnings 0/360. Manifest: results/conformance_v21/README.md.
86. 2026-10-20 — EXTERNAL REVIEW of v2.1-rc1 (results/REVIEW_conformance_v21.md; OpenAI Codex; verdict "publish after listed fixes").
    CORRECTIONS TO THIS LOG: (i) item 81's "the 40-run figure of -15 was noise" is withdrawn: the declared item-77 rule (40 runs, <= 10
    points) FAILED for 120444365 (-15); the 160-run sample reuses those 40 phases and is an exploratory refinement, not a pass. The
    author kept the split by overriding the declared rule on its trade-off against the alternatives (item 82). (ii) Item 76's edge rule
    does not meet its own literal criterion in every later bin (1.75-2.0 d after resume 7/229 = 0.031; before gaps > 0.1 d, 0.5-1.25 d
    bins 0.043, 0.035, 0.051): 1.5 d / 0.5 d is an author-selected pooled rule chosen after inspecting the design profiles. (iii) Item
    76's "holdout ... not looked at for design" is too broad: 120444365 S69 had evaluator/timing fits in the v2.0 development (internal
    critic), and the S106 forecast uses QUALITY/timing metadata of S68/S69/S105. (iv) Item 83's integrity statement is narrowed: one
    S106 1x1 TESScut cutout of 206620592 exists in the session scratch (scratchpad/s106/), disclosed earlier in the S106 erratum and
    never opened as data here; filename searches cannot prove non-examination. (v) The item-84 "N_eff 25 / 0.14 per test" bound is
    withdrawn (invalid). Running the reviewer's probe script to check the fix rewrote its result file under /tmp/conformance_v21_review/
    probes704/ (its original output is quoted in the review).
    FIXES (conformance-v2.1-rc2, prereg_conformance.py SHA 000b0dfb16e0cc7080ff5645885babd859806ae0de40645b07a93cfe5c5d3cb7; rc1 kept as results/conformance_v21/prereg_conformance_rc1_59050267.py):
    R3 EXCLUDED requires every eligible event measured at every gate offset; R6 config strict_epochs (183374279: 245, 246) enforced
    deterministically -> INSUFFICIENT, procedure outcome kept as outcome_before_override; R7 release_of_record v01 enforced, a clock-record
    whole-cadence warning now refuses scoring (CLOCK_UNVERIFIED); R13 config/prediction invariants, duplicate times refused, evaluator
    SHA in the config enforced, no usable data after the edge rule -> INSUFFICIENT. Input suite 27/27 (9 new regression cases incl. the
    reviewer's R3 probe), logic suite 15/15. Configs regenerated (reference values unchanged; provenance labels corrected; 183374279
    "post-freeze dated addendum"; amendment T14 label "BLS duration (shape fit has no T14 field)"). Clock tool docstring corrected
    ("one gap is not enough" -> margin-dependent; SHA 0b768374328ba9dc...). R8 calibration harness: no masking for P > 6 d (placements >= 0.3 d + 7.5
    T14 from real transits); P <= 6 d masked +-(T14/2 + 10 min) in clock-corrected time. R2 reports: raw counts, all categories,
    conditional CP only; no effective-N or family-wise bound. Holdout re-calibration launched on rc2 (the holdout sectors are now
    already-seen development evidence; disclosed).
87. 2026-10-20 — rc2 HOLDOUT RE-CALIBRATION (1080 runs, all evaluator 000b0dfb16e0cc70... = configs; results/conformance_v21/holdout_calibration_rc2_
    {runs.csv,report.md}). Nulls falsely RECOVERED 0/346 scored; on-time RECOVERED 70441745 40/40 | 120444365 30/71 (S69 3/35, S103 27/36)
    | 183374279 46/80 (S69 9/40, S103 37/40) | 206620592 11/40 | 122522485 0/35 | 253931796 40/40 | 115692561 0/40; displaced ->
    INCONSISTENT 33/40, 12/71, 26/80, 0, 0, 40/40, 0; nulls EXCLUDED 253931796 39/40, 183374279 6/80, 120444365 1/71; not scored:
    120444365 27 INSUFFICIENT, 122522485 15 INSUFFICIENT (122522485 masks trigger the pre-gap trim; disclosed); clock warnings 0/360.
    Procedure draft rc2 filled in; amendments regenerated (conditional wording, rc2 SHA, enforced strict epochs); manifest refreshed.
    Focused re-check prompt for the external reviewer: results/PROMPT_conformance_recheck_rc2.txt. Nothing published.
88. 2026-10-20 — RE-CHECK of rc2 (results/REVIEW_conformance_v21_rc2.md; verdict "publish after listed fixes"; R1-R5, R7, R8, R11,
    R12 resolved; R6, R9, R10, R13 partial). Fixes as conformance-v2.1-rc3 (SHA 579d50acbcaba7ec67e64ec20868c8322497a30c2f0f7c4b4fd31467f0522bbd; rc2 kept as
    results/conformance_v21/prereg_conformance_rc2_000b0dfb.py): N1 strict-epoch check now catches a single missing cadence (spacing >
    1.5 cadences; window edges > 1.05 cadences; rows with non-finite TIME count as missing); N2 docstring/governance wording (amended
    operational test; Delta-chi2 is a nominal score rule, not a likelihood or 2-sigma interval; the parity split reduces but does not
    eliminate timing failures); N3 rc2 sector rates corrected, per-offset EXCLUDED event counts now emitted, the 1/160 on-time
    INCONSISTENT design result stated; N4 all-flagged product -> INSUFFICIENT like an edge-emptied one (classified before the clock
    gate, documented), TIMEUNIT/TIMEREF/BJDREFF validated, epochs must be finite integers. Input suite 31/31 (4 new), logic 15/15.
    RECOVERED/INCONSISTENT/split/EXCLUDED logic unchanged from rc2. Configs regenerated (evaluator SHA only). Holdout re-run on rc3 so
    every calibration result carries the final SHA.
89. 2026-10-20 — rc3 HOLDOUT CALIBRATION (1080 runs, all on evaluator 579d50ac... = configs; results/conformance_v21/
    holdout_calibration_rc3_{runs.csv,report.md}): outcomes identical to rc2 for all 1080 runs (scoring logic unchanged); 0/346 null
    false RECOVERED; clock warnings 0/360. Procedure draft, amendment drafts (rc3 evaluator and config SHAs) and manifest refreshed.
    Second focused re-check prompt: results/PROMPT_conformance_recheck_rc3.txt. Dossier review prompt (results/referee_89247735/
    PROMPT_dossiers_review.txt) updated with the S106 holdout rule and the 61310956 observability note before sending (original kept as
    *_2026-10-19.txt). Nothing published.
90. 2026-10-20 — External dossier referee (results/referee_round2/REFEREE_REPORT_dossiers_external.md; OpenAI Codex): both
    candidates "revise; retain candidate status" (61310956 with a photometric-systematics caveat). No S106 data used. Key items:
    183374279 - pixel "excludes blends" and "RV constant" overstated, density ratio convention (1.24 with the adopted TIC M/R, not
    1.45), contaminant fraction band/aperture, radius range is illustrative, availability text stale vs the S106 erratum, S106 outlook
    must be conditional, holdouts are retrospective. 61310956 - DOSSIERS.md still shows superseded v2 and the "independent 11 sigma
    SPOC" claim; frozen v3 reference T14 is 2.70 h while prose says 3.3 h (needs a dated clarification BEFORE any ground observation);
    odd/even is baseline-sensitive (global SAP 3.75 sigma, local-linear 1.76 sigma, DET 1.20 sigma); sigma 28-33 min through 2027;
    "likely planet" label must go; S72 raw-aperture figure unexplained; epoch-83 CSV status note. Shared: pixel calibration is not
    source-localisation validation; NFPP = 0 is structural; "empirical sigma" is not Gaussian; Gaia gives no mass limit; VERDICTS
    placeholders. CORRECTION (my error): the 61310956 observing note used the time-scale-only UTC column; the geocentric epoch-151
    mid-time is 2026-12-29 04:21:53 UTC, and "fully observable" overstated nominal-transit access. STATUS corrected.
91. 2026-10-20 — SECOND RE-CHECK of rc3 (results/REVIEW_conformance_v21_rc3.md; "publish after listed fixes; blockers remain").
    CORRECTION: item 88's "input suite 31/31" was a false pass. Every case wrote to one output file and exit codes were ignored, so the
    crashed all-flagged case read the previous case's INSUFFICIENT (reviewer F2). Fixes as conformance-v2.1-rc4 (SHA a864b07ace8d3220a2d94a60513a488c8a5d87b54f41ebf510ff40ef1755311f; rc3 kept as
    results/conformance_v21/prereg_conformance_rc3_579d50ac.py):
    - F1: an all-flagged input no longer crashes (edge rule skipped when no usable cadences remain) and returns INSUFFICIENT.
    - F4: TIMEUNIT d and TIMEREF SOLARSYSTEM are required; a non-numeric BJDREFF returns INVALID_INPUT.
    - F2: test runners hardened (fresh output path per case, exit code required, the result must match the requested light-curve
      and config hashes; a crash fails the case); the logic suite also checks exit codes.
    - Input suite 35/35 (4 new cases), logic 15/15.
    - F3: the governance strict-clause text now matches the code (> 1.5 cadences; edges > 1.05; non-finite TIME rows discarded).
    - F5: the calibration report takes a version label; the rc3 report is relabelled.
    Procedure wording: rc3/rc4 changed the strict override and input handling, not the joint calculations. Configs regenerated
    (evaluator SHA and locked_utc only). Holdout calibration re-run on rc4.
92. 2026-10-20 — Dossier referee corrections applied locally (user: "Yes"); nothing published or committed.
    - results/round2_dossiers/DOSSIERS.md rewritten for both objects; the 2026-10-19 text is kept as DOSSIERS_2026-10-19.md, and the
      frozen excerpts are verbatim, with the 61310956 v2 excerpt marked SUPERSEDED. Corrected: conditional pixel and RV wording,
      density ratio 1.24 with the adopted TIC M/R, band- and aperture-dependent contaminant fractions, an illustrative radius range,
      retrospective holdouts, SPOC as an extraction check, the "likely planet" label withdrawn, NFPP 0 called structural, the
      baseline-sensitive odd/even caveat for 61310956, sigma 28-33 min, the S72 figure caveat, S106 conditional eligibility and the
      erratum link.
    - Dated clarification appended to results/vet_allsky/61310956/PREREGISTRATION_v3.md (CSV bytes unchanged): the frozen 2.70-h
      reference governs (band 1.89-3.51 h); planning uses 3.3 h + +-3 sigma + 1-h baselines (about 8.1-8.2 h); epoch 83 is a training
      event; geocentric times; odd/even reporting.
    - public_release/README.md working copy updated with the same corrections (uncommitted; goes into the next release with the user's
      go; the v1.10 text is kept in the session scratch).
93. 2026-10-20 — rc4 HOLDOUT CALIBRATION (1080 runs, all on evaluator a864b07ace8d3220... = configs; results/conformance_v21/holdout_calibration_
    rc4_{runs.csv,report.md}): outcomes identical to rc3 (and rc2) for all 1080 runs; 0/346 null false RECOVERED; clock warnings 0/360.
    Procedure draft, amendment drafts (rc4 evaluator and config SHAs) and manifest refreshed. Third focused re-check prompt:
    results/PROMPT_conformance_recheck_rc4.txt. Nothing published.
94. 2026-10-20 — THIRD RE-CHECK of rc4 (results/REVIEW_conformance_v21_rc4.md): "Publish as declared procedure; no remaining
    publication blockers found" (F1-F5 resolved; suites reject crashes and stale results; provenance of all 1080 rc4 results checked).
    Editorial items applied: procedure intro cites items 70-93 and the four reviews; governance names the rc4 evaluator SHA. Not acted
    on (cosmetic, per reviewer): NumPy "mean of empty slice" warning on empty inputs. The evaluator bytes are frozen at rc4 (a864b07a...);
    publication dates and dated filenames are filled at release. AWAITING THE AUTHOR'S GO TO PUBLISH; no S106 photometry of any test
    target is examined before that release.
95. 2026-10-20 — Reviewer update to the rc4 report: approval stands; two manifest hashes were stale (procedure and governance, changed
    by the item-94 editorial edits). Manifest regenerated (80 files incl. the rc4 review and prompt) and every entry re-verified.
96. 2026-10-20 — RELEASE v1.11 (user: "go"). Content: conformance_v2.1/ (procedure CONFORMANCE_PROCEDURE_v2.1.md, governance
    GOVERNANCE_S106_TESTS_2026-10-20.md, ERRATUM_PROTOCOL_2026-10-20.md (tex:35 sigma 4.7 -> 2.1), evaluator rc4 a864b07a... + clock tool
    + frozen prereg_test.py 630815cc..., locked configs, all conformance scripts, results/conformance_v21 outputs, the seven clock priors
    as cited, all review reports and prompts incl. the masked internal findings JSON); dated 2026-10-20 amendments appended to the seven
    S106 registrations (the three earlier unpublished 2026-10-20 amendments are published as written; their v2.0 citation is superseded);
    61310956 v3 clarification; README corrections from the dossier referee and a v1.11 note; dossier referee report; environment lock;
    DECISIONS public copy (items 1-96, withheld object masked); MANIFEST_v1.11.md; CITATION 1.11. Zenodo: the repository record
    versions automatically via the GitHub integration; the protocol record gets v1.4 (unchanged v1.3 PDF + erratum + governance +
    procedure) by script. Not in this release (pending a separate go): the dataset_v1 bundle and the two-candidate preprint.
97. 2026-10-20 — v1.11 PUBLISHED. GitHub commit 655c229, tag and release v1.11
    (https://github.com/fergmolina/tess-transit-candidates/releases/tag/v1.11); Zenodo repository version v1.11 10.5281/zenodo.23508798
    (automatic GitHub integration); protocol record v1.4 10.5281/zenodo.23508864 (scripts/zenodo_newversion_staged.py: draft inspected,
    then published; PDF and v1.3 bundle byte-identical to v1.3; added erratum, governance, procedure and conformance_v2.1.zip, built by
    git archive of tag v1.11). Pre-publication checks: withheld TIC absent from the staged tree and the zip; every config, amendment and
    published script carries evaluator SHA a864b07a...; prediction CSVs match their locks; no S106+ file of the seven targets anywhere.
    The old (2026-10-18) Zenodo token was used; the author should revoke it now. Still pending (separate go): dataset_v1 bundle and the
    two-candidate preprint. NEXT: score the seven S106 tests once QLP S106 is released (declared test; needs the author's go).
98. 2026-10-20 — FULL-REPO REVIEW of v1.11 (results/REVIEW_full_repo_v1.11.md; external; verdict "corrections required"). All 56 public
    prediction CSVs keep their first-committed bytes and the manifests verify; the v5 ephemeris reproduces. Findings:
    - MASKING: the withheld object's query coordinates (ra/dec) remain in public prior_search/PRIOR_SEARCH.md:160 and
      prior_search/query_log_all.csv (8 rows), public since v1.4 (2026-10-18) and in every repo release and Zenodo archive since. The
      withheld rows in tables/allsky_testable_soon.csv and allsky_classA_outcomes.csv also carry period, depth and sectors (by the
      earlier design). My v1.11 pre-release scans checked only the TIC number - an inadequate check; corrected practice: scan
      withheld rows for coordinates and other identifiers.
    - CODE: vet.py transit_model infers exposure from folded times (F3); per-event holdout numbers repeat the stacked value (F4);
      legacy UTC producers (F5); freeze outputs can be overwritten (F14); public/local script drift, missing producers, absolute
      paths, incomplete environments (F2, F6-F8); single_injection b docstring (F29).
    - CLAIMS: withdrawn TIC 89247735 mass/localisation claims remain in README/REPORT/dataset (F9); the 4th event does not exclude the
      2P EB (F10); TIC 80387959 FPP/NFPP are ABOVE the validation thresholds (F11); "single star"/RV mass exclusion unsupported (F12);
      "before the test data exist" wording in note/dataset/protocol metadata (F13); superseded S104 clock certification in REPORT
      (F17); "out-of-sample"/"blind" wording (F18); BLS log-grid fraction presented as a chance probability (F19); plus stale
      observing plans, numbers, the novelty scope, document status, the CITATION DOI (it points at v1.1) and links (F20-F25, F28).
    - PRIVACY: Claude session URLs in 25 commit messages and in the Zenodo v1.11 description (F26); a DDT recipient email in the
      public DECISIONS.md (F27).
    Awaiting the author's decisions on masking remediation and session links; a v1.12 corrections release is proposed.
99. 2026-10-20 — Correction e-mailed by the author to the TESS DDT office for the TIC 80387959 proposal (wording reviewed by the
    external agent): FPP/NFPP above the validation thresholds; no single-star or RV mass-exclusion claim; holdouts retrospective; the
    neighbouring EB scenario remains open; the request is unchanged. Starting the v1.12 corrections (forward correction; no history
    rewrite; nothing published before the author sees it).
100. 2026-10-20 — v1.12 CORRECTIONS prepared locally (not published), after the full-repo review (item 98):
    - F1 masking: the withheld object's coordinates, 2MASS/Gaia/UCAC4/APASS/WISE and extra AllWISE/SkyMapper/unWISE/GSC identifiers
      are removed from public prior_search/ (260 object rows: query/URL/hits/note -> [withheld]; 13 other lines scrubbed); a dated
      correction note heads PRIOR_SEARCH.md. The whole tracked tree was rescanned for aliases, decimal and sexagesimal coordinates: no
      alias remains (the remaining short-digit matches are timestamps and unrelated numbers, checked in context). No history rewrite.
    - F27: scripts/make_public_decisions.py writes the public log (withheld number masked; DDT e-mail -> "the TESS DDT office").
    - F23: CITATION DOI -> concept 10.5281/zenodo.23443244.
    - Claims (F9-F13, F15-F22, F24, F25, F28): REPORT gets a dated current-status block plus inline Superseded/Corrected markers;
      README candidate summary, novelty, freeze-timestamp, reproduction limits and observing times corrected; dated clarifications
      appended to TIC80387959/PREREGISTRATION_v2.md (FPP/NFPP above thresholds) and CORRECTION_UTC_2026-10-19.md (legacy raw-BJD
      labels); note_allsky/note.tex corrected (validation, Gaia, retrospective checks, S106 data-availability wording; recompiled);
      paper/README status (AJ draft not submitted; RNAAS submitted); dataset_v1/README notice prepared for a v1.1 dataset version.
    - Code (F3, F4, F5, F14, F18, F29): vet.py per-point exposures from unfolded times (folded-time inference could give 0 s; synthetic
      check: model within 110 ppm of a fine-supersampled reference vs 775 ppm before), per-event holdout depths (1000/3000/6000 ppm
      recovered; previously 3333 each), geocentric UTC via scripts/time_utils.py in vet.py and final_ephemeris_317134140.py, training-shape
      fallback recorded; prereg_v2.py/prereg_candidate.py refuse to overwrite a frozen version and dry runs write to _dryrun/ (not
      executed end to end); single_injection docstring b = 0. None of this changes a frozen file. Affected exploratory outputs:
      report.json "ephemeris" and retrospective holdout numbers; frozen v2 ephemerides use prereg_v2's own per-sector cadence model.
    - F2/F6/F7: public scripts synced to the local versions that ran (10 files + time_utils.py); 4 missing producers published; the
      end-to-end injection scorer was ad hoc and is not recoverable (stated); TRICERATOPS environment pinned.
    - Not changed: absolute paths in code (F8) are disclosed, not refactored. Pending the author's go: session links (F26), Zenodo
      metadata edits (v1.11 description; protocol v1.4 opening text, F13), new Zenodo versions of the dataset and the two-candidate
      preprint, and publishing v1.12.
101. 2026-10-20 — Author decisions: (1) no Claude session URLs in commits, release notes or Zenodo descriptions from now on (keep the
    Co-Authored-By credit; history before v1.12 not rewritten); (2) publish v1.12; (3) edit Zenodo metadata: remove the session link
    from the v1.11 repository description and correct the protocol record's "before the test data exist or are public" wording. New
    Zenodo versions of the dataset and the two-candidate preprint remain pending.
102. 2026-10-20 — v1.12 PUBLISHED: GitHub 73ac202, release v1.12 (no session link in the commit or the notes); Zenodo repository version
    v1.12 10.5281/zenodo.23510604 (automatic). Zenodo metadata edits (scripts/zenodo_edit_description.py; staged, inspected, published):
    the session link was removed from the v1.11 description (23508798); a dated notice on S106 data availability was prepended to the
    protocol record description (23508864; the historical paragraphs are kept). All three checked afterwards: no session links. Old
    token used; the author should revoke it. Pending (separate go): new Zenodo versions of the dataset bundle (README notice prepared)
    and the two-candidate preprint (note_allsky/note.tex corrected and recompiled).
103. 2026-10-20 — Author reports the RNAAS licence form signed and the AI-disclosure request e-mailed to AAS (AAS82560).
104. 2026-10-20 — RE-CHECK of v1.12 (results/REVIEW_full_repo_v1.12_recheck.md: "v1.12 needs further corrections; preprint needs wording
    fixes; dataset must not be published as staged"). Fixes (v1.13, local, not published):
    - N1 (blocker): the staged dataset still redistributed the withheld object's coordinates/aliases. Worse than reported: the
      PUBLISHED dataset v1 zip (10.5281/zenodo.23462438, 2026-10-19) carries its coordinates in 15 external_review_allsky scripts and
      aliases in the Gaia/VizieR outputs and prior-search copies (TIC number itself absent). New dataset_v1.1/ (v1 left intact): prior_search
      replaced by the redacted v1.12 copies; every "[withheld]" entry in 27 external_review_allsky files replaced by a placeholder (one diff
      hunk per file); whole-folder rescan clean.
    - N2: dataset_v1.1 README notice in the reviewer's wording (legacy status, withdrawn claims, TESS or ground tests, target QLP light
      curves, empty environments, 4.54-h T14, CTIO qualification); checksums regenerated (210 files, all verify, manifests excluded).
    - N3: vet.per_point_exposure is now segment-aware (split at gaps > 0.1 d) with a +-5-cadence median, which is robust to missing
      cadences; it is used in fit_shape, mcmc_shape, time_transits and global_ephemeris. Tests: mixed 600/200 s -> 600/200; 200 s with
      every 7th cadence missing -> 200; 1800 then 120 s -> 1800/120; F3 probe still 1800. Old exploratory values are explicitly NOT
      recomputed and are flagged in the README.
    - N5: prereg_v2 refuses before any data access if any output member of the version exists (tested on a throwaway TIC with a JSON-only
      sentinel: refused, sentinel intact, folder removed); prereg_candidate is marked LEGACY and refuses all freezes.
    - N4: five preprint wording fixes (rules/evaluator vs conformance, repository scope, neighbour EB open, speckle wording, DDT
      submitted + corrected); recompiled, 2 pages.
    - N6-N8: README provenance sentence, observing wording, TIC 183 procedure now published, DOI badge/citation = concept DOI, version list;
      REPORT TIC 803 first transit 01:20 UTC; STATUS header and TIC 613 row; RNAAS local source labels v1.9 as the analysis release
      (as-submitted copy kept as paper/rnaas/note_as_submitted_AAS82560.tex; it differs only in the first-line comment).
105. 2026-10-20 — Re-check of the v1.13 staging (results/REVIEW_v1.13_dataset_preprint_recheck.md: fixes needed on all three; N2, N4, N5,
    N7, N8 resolved). Fixed: (1) dataset_v1.1 mast_products.json - six nested product URLs still encoded the withheld TIC as QLP path
    components (filename masked, directories not); the object's whole entry and the six per-sector URL values are now [withheld], and the
    split-path forms were added to the scan patterns (whole public tree, dataset and preprint rescanned clean); checksums regenerated
    (210, all verify). (2) README exposure wording narrowed (spacing-based estimates unreliable for severely thinned or ambiguous
    segments; cadence metadata needed). (3) Preprint: one sentence saying the quoted shape and retrospective-check summaries are historical,
    not recomputed, and not precision constraints; recompiled, 2 pages. (4) README provenance wording ("current local copies"). Manifest refreshed.
106. 2026-10-20 — Final re-check (results/REVIEW_v1.13_final_recheck.md): v1.13 yes, dataset v1.1 yes, preprint yes, no remaining fixes.
    Publishing (author's standing instruction: publish when all three are cleared): GitHub v1.13; Zenodo dataset v1.1 (record 23462438);
    preprint as v1.3 (the latest existing preprint version is v1.2, 23463582; I called it "v1.2" earlier by mistake).
107. 2026-10-20 — PUBLISHED: GitHub v1.13 (1620a8b; Zenodo 10.5281/zenodo.23512921, automatic); dataset v1.1 10.5281/zenodo.23512928
    (zip of dataset_v1.1, 212 members, rescanned clean before upload; md5 665d8021...); preprint v1.3 10.5281/zenodo.23512950 (md5
    4666ac0b...; the version note replaces "all code and data are public"). All via draft -> inspect -> publish; no session links.
    The old Zenodo token was used again; the author should revoke it. Everything from the full-repo review is now published.
108. 2026-10-20 — AUTHOR DECISION ("Go 2", confirmed "go" after the auto-mode classifier paused the first unmasking step): publish the
    previously withheld object TIC 120517801 openly, as a likely blend with the host unresolved and an independent rediscovery (eumemic
    2026-10-09; Rahle 2026-10-18). Pre-registration chain: the v1 (cbb409bb...) and v2 (0e6bd698...) hash prefixes have been public
    in DECISIONS.md since v1.3 (commit 24cd0de, 2026-10-18 23:24:45 UTC); the full freeze times are local attestations; its tests are
    S111-S113 (S111 starts 2026-11-26), not yet observed. Actions (v1.14, local until reviewed):
    - preregistration/TIC120517801/: v1 and v2 files, with UTC-fix derivatives generated now (prereg_utc_fix.py; originals unchanged).
    - Clock priors 120517801.json published; clock addenda rows unmasked.
    - Tables and 2026-10-20 reviews restored from the local originals (mask-only differences).
    - Round-1 prior search restored to its v1.11 content with the TIC named, plus a dated note; round-2 sweep unmasked.
    - external_review_allsky/REVIEW.md restored, including section 4, with historical labels.
    - The public decision log no longer masks the TIC.
    - README/REPORT paragraph to follow. A short reviewer check comes before release.
109. 2026-10-20 — Review of staged v1.14 (results/REVIEW_v1.14_TIC120517801.md: fixes needed; all numerical checks passed - hashes,
    refits, UTC derivatives, clock propagation, restoration fidelity, the 29-file manifest, 56 prior CSVs unchanged). Fixes:
    - CORRECTION to the decision log around item 36 and to the REPORT: "the v1 test would have failed a real signal" is overstated. v2 is
      27.4-30.9 min later than v1 over S111-S113, all inside the written v1 3-sigma windows; the historical 22-45-min range is not that
      comparison. Dated correction appended to REPORT and the v2 registration, and folded into the review erratum.
    - Restored review section 4 erratum: Giacalone "likely planet" needs NFPP < 0.001 (not 0.1), so FPP 0.088 / NFPP 0.062 meets neither
      category; the Gaia RV summary gives no companion exclusion or mass bound.
    - Public qlp_clock_v2/shifts.csv: the object's 24 rows restored (public = local minus those rows before).
    - Provenance paragraph (8-character prefixes in commit 24cd0de and the v1.3 Zenodo zip created 23:24:53 UTC; prefixes do not
      authenticate full bytes; the published dataset v1 had exposed v1 ephemeris values under a masked label; freeze times attested) added
      to the README and both registrations; VERDICTS "never in public copies" annotated.
    - 4.2" = about 0.20 TESS pixel (current prose); "our TESS analyses do not assign the eclipse to either star".
110. 2026-10-20 — Final re-check (results/REVIEW_v1.14_final_recheck.md): ready to publish v1.14, all five findings resolved. Author: "go".
111. 2026-10-20 — v1.14 PUBLISHED: GitHub 87984af, release v1.14 (no session link); Zenodo 10.5281/zenodo.23516414 (automatic). TIC 120517801 is now public (likely blend, host
    unresolved, independent rediscovery; S111-S113 ephemeris test, scoring procedure to be stated before those data are examined).
112. 2026-10-20 — ROUND 4 (user: "go 1"): mine the rest of the completed all-sky QLP run (57,835 stars). Pool definition, fixed before
    any processing: from results/allsky_testable_soon.csv (SDE >= 9), minus everything taken into rounds 1-3; clean, no known source,
    odd/even and secondary < 3 sigma, no period-cluster or shared-time flag, depth <= 5 ppt. Round 3 used the same filters but only next
    sector S106-S111. The "transits in next-sector windows" filter is NOT applied, because orbit windows beyond S111 are approximate.
    - Primary: next sector S112-S120 (results/allsky_round4_primary.csv); freeze before those sectors are observed (S112 starts about
      2026-12-22).
    - Secondary: S121-S134 (allsky_round4_secondary.csv).
    - Ground-only subset deferred unless depth >= 1.5 ppt and SDE >= 12 (allsky_round4_ground.csv).
    Expectation from round 3 (190 -> 84 on target -> 7 pass / 8 weak -> 1 candidate, 3 marginal, 5 credited rediscoveries): about 1-3
    new candidates.
    Order: refreshed prior-report grep FIRST; then pixel tests (runner refuses the seven S106 TICs and any cutout sector >= 106); then
    vet.py with the v1.13 fixes (not comparable to the round 2-3 exploratory values); then triage_round3.py unchanged; then TRICERATOPS
    with the corrected wording; then a prompt freeze with the template checked; then external review before release.
113. 2026-10-20 — Round 4 step 2 (prior-report check, before pixel tests). Corpus refreshed 2026-10-20 (results/prior_search_round4/data/
    20261020/: shallow clones of eumemic/exoplanets, ahrazzle/exoplanets, brahle/exoplanet-candidates, alejandrozarco/tess-candidates-2026,
    killercatfish/tess-hunt, samsonmaximus/tess-three-candidates, paraschopra/tess-planet-candidates; ExoFOP TOI 8,151 / CTOI 5,138 rows),
    plus the round 1-2 corpora. A bare TIC match is meaningless: the corpora hold target lists and our own published tables. So a hit
    counts only with a period (or half/twice) quoted to >= 3 decimals within 0.1 % and 200 characters of the TIC; our own Zenodo
    records (all 29 ids under the ORCID) and neighbour lists are excluded. Result: 29 of 303 have external period-matched mentions
    (eumemic/ahrazzle 10, brahle 4, others), tagged as likely rediscoveries but kept; results/allsky_round4_prior.csv.
    Step 3 launched: pixel tests on the 182 primary signals (two queues; results/allsky_round4_pixel_q{1,2}.csv). ffi_pixel_test.py now
    refuses the seven S106 test TICs and any sector >= 106 (tested on both cases).
114. 2026-10-21 — Round 4 pixel tests (pixel_collect.py, same thresholds as rounds 2-3: ON <= 0.5 px in all sectors, OFF >= 0.9 px):
    182 -> ON_TARGET 27, OFF_TARGET 85, AMBIGUOUS 52, no 200-s sector 11, no data 7 (results/allsky_round4_pixel.csv). Shared-period
    pairs among the on-target list (likely one source in neighbouring stars): 121201412/121201410 (1.13430 d), 276903941/331634064
    (12.857 d). Step 4: vet.py (v1.13 fixes) on the 27, three in parallel.
115. 2026-10-21 — Round 4 step 4-5. vet.py (v1.13) finished on all 27 on-target signals (logs/round4_vet.log, 01:06 UTC). Triage with
    scripts/triage_round4.py = triage_round3.py with round-4 file paths only (diff checked; thresholds unchanged):
    PASS 2, WEAK 2, FAIL 23 (results/allsky_round4_triage.csv). Survivors: 343298093 (P 0.766 d, SNR 9.1, PASS, no prior report),
    188664994 (P 3.782 d, SNR 13.1, PASS), 195343302 (P 1.185 d, SNR 7.6, WEAK, density ratio 0.37), 151767028 (P 2.210 d, SNR 8.1,
    WEAK; period-matched in eumemic/ahrazzle followup_kmdwarfs.csv -> likely rediscovery). Both shared-period pairs FAIL (121201412/410,
    276903941/331634064). The "catalog" prior tag on 188664994 is a false match: the 3.7824 value lies in the neighbouring row of
    Nigraha period_info-sec23.csv (TIC 207439389); Nigraha's own BLS periods for 188664994 are 4.25/10.0/11.9/12.4/13.2 d; prior_grep.py
    gives 0 hits. No ExoFOP TOI/CTOI rows for any survivor. TRICERATOPS launched on the four (scripts/tri_runner_round4.sh, in-sample
    local sectors only).
116. 2026-10-21 — Round 4 TRICERATOPS (single run each, scripts/triceratops_qlp.py in .venv_tri, last 3 local in-sample QLP sectors,
    no contrast curve; screening only, not validation): 343298093 FPP 0.065 NFPP 0.0010 (S101-103); 188664994 FPP 0.081 NFPP 0.0078
    (S80,81,84); 195343302 FPP 0.156 NFPP 0.111 (S55,56,83); 151767028 FPP 0.113 NFPP 0.043 (S90,99,100). None meets the Giacalone+2021
    validation threshold (FPP < 0.015 and NFPP < 0.001); all are FPP < 0.5. 195343302's NFPP (0.11) means a nearby-star origin is not
    excluded. Awaiting the author's cap on how many go to pre-registration.
117. 2026-10-21 — Author's go: "Do the 3" -> pre-register 343298093, 188664994, 151767028 (cap 3; 195343302 held back, NFPP 0.11).
    Before freezing, three dated script changes (local; to be reviewed before any release):
    (a) BUG FOUND in scripts/prereg_v2.py (present since the item-69 change, published in v1.10-v1.14): the prediction horizon
        `if jd >= 2461406.5` stops at 2027-01-01, not 2027-12-31 as its comment and item 69 say. Fixed to JD 2461771.5 (2028-01-01).
        Affected frozen record: 162304222 v3 (frozen 2026-10-20 02:03 UTC) lists S111 and S112 only to 2026-12-31; S112 after that date,
        S113 and S114 have no predictions. Freezes made before item 69 used the older loop (range(1,400), JD 2461900) and are unaffected
        by this bug. Also found: 53825235 never received the v3 that item 68 said was needed (its v2 has no future predictions; S108-S109
        are now past). Both to be reported to the author; no record changed.
    (b) prereg_v2.py outcome template: removed "or a TESScut fixed-aperture extraction" (fallback withdrawn 2026-10-20, conformance v2.1).
    (c) scripts/qlp_clock_v2.py: optional argv[2] = explicit ephemeris JSON (e.g. the prereg_v2 dry run), because since v1.12 dry runs go to
        _dryrun/ and first-time freezes had no ephemeris for the clock step. Only the uncorrected per-sector times are used, as in round 3.
    Orbit table checked: tess.mit.edu TESS_orbit_times.csv regenerated 2026-10-20 is identical to ours (ends S111); S112+ windows are
    "span only, gap unknown".
118. 2026-10-21 01:57 UTC — Round-4 freezes (local, not published): scripts/freeze_round4.sh (prereg_v2.py v2 with the item-117 fixes).
    - 151767028 v2: P 2.210401 +- 0.000012 d, T0 BTJD 4056.10895 +- 6.6 min; S36/S63/S90/S99 (S100 rejected, weak); --clock (S99 -0.00 min);
      tests S112-S114 (38 predictions, sigma <= 9.1 min); ref 540 ppm / 1.00 h; CSV SHA befcc2e8...; credited as independent rediscovery
      (eumemic/ahrazzle followup_kmdwarfs.csv).
    - 343298093 v2: P 0.766143 +- 0.000007 d, T0 BTJD 4164.67665 +- 2.6 min; 7 QLP sector times; --clock (S100-S103: 0.93/3.14/1.82/3.67
      min); tests S113-S114 (74 predictions, sigma <= 5.3 min); ref 302 ppm / 1.10 h; CSV SHA 4f14d1fe...
    - 188664994 v2: P 3.781806 +- 0.000021 d, T0 BTJD 3597.39365 +- 8.2 min; 17 sector times (S26 excluded: corrupted QLP and SPOC light
      curves, numbers in the frozen text); chi2/dof 201/15, inflation x3.66 (timing scatter flagged in the text); tests S117-S119 (21
      predictions, sigma <= 15.4 min); S122-S132 not listed (no published dates; TESS_sector_dates_future.csv ends at S121) -> a later
      version once dates exist; ref 412 ppm / 1.80 h; CSV SHA 0d450700...
    Each text carries a scoring statement: conformance v2.1 rc4 (SHA a864b07a...) general rules, per-object config locked before the
    sector is examined, QLP SAP_FLUX v01, clock gate, sectors scored separately in order, first released sector = test of record,
    no TESScut; calibration only exists for the S106 objects. Clock records results/qlp_clock_v2/{151767028,343298093}.json were made
    from the dry-run ephemerides (item 117c). Next: external review before any release (v1.15); publish only on the author's go.
119. 2026-10-21 — Follow-up to 117a: item 68's third object, 408110117, is NOT truncated: its v2 CSV lists all 10 S108 transits
    (2026-09-09 to 2026-10-03; S108 runs 2026-09-07 to 10-04), labelled "retrodiction: before freeze, untested" because S108 was observed
    before the 2026-10-20 freeze. So of item 68's three objects: 408110117 covered; 162304222 v3 truncated by the horizon bug (S112
    partial, S113-S114 missing); 53825235 has no future predictions and no v3. public_release/ working tree checked clean (git status
    empty): no published file was changed by items 115-118.
120. 2026-10-21 — Independent review of round 4 (results/REVIEW_round4_freezes.md): "include after listed fixes". Findings F1-F9 checked by us:
    F1 confirmed (343298093 is in eumemic vetted_signals.csv.gz, P 0.7661376546 d, flagged "inconsistent transit SNRs", and in
    all_signals.csv.gz; not in their candidate lists; our search never decompressed .gz tables). F3 confirmed (115692561 v2 S106 list
    ends at epoch 3417; 3418-3419 are in S106 and S107 is absent; old 399-epoch cap; 3367979 v2 ground list also truncated). Corrects
    items 115, 118 ("no prior report" for 343298093) and 117a/119 (the horizon audit was incomplete; item 117a's "unaffected" was true
    only of the newer end-date bug).
    Author's decisions (2026-10-21): (1) 115692561 S106 is scored on the frozen list as published, omission disclosed, no supplement;
    (2) primary-sector rule adopted (S112 / S113 / S117 are the tests of record and stay so whatever their result; later sectors are
    separate tests); (3) new versions for 162304222, 53825235, 3367979; (4) 343298093 kept among the three as an independent rediscovery.
121. 2026-10-21 — Fixes applied (local; nothing published):
    - scripts/prior_match.py: row/field-aware matcher (CSV, CSV.gz, tables in .zip; TIC and named period field in the same record;
      P, P/2, 2P within 0.1 %; own records and neighbour/cone files excluded; provenance per record). Run on all 67 registered and
      round-4 objects over results/prior_search*/ -> results/prior_match_20261021.csv (+ _text.csv). Separately, candidate folder
      names TIC<id>_P<period> (eumemic/ahrazzle) were matched: hits only for objects already credited as rediscoveries (317134140,
      120444365, 120517801, 115692561, 19119739, 3367979, 65575657, 366047768, 383617106, 333735955); none for 183374279, 61310956,
      89247735, 80387959.
    - results/qlp_clock_v2/188664994.json: c0 prior from control sectors S84/S81 (+0.032 min).
    - scripts/make_conformance_configs_round4.py -> 8 locked configs configs/conformance/{151767028_S112-S114, 343298093_S113-S114,
      188664994_S117-S119}.json (primary flag, primary rule, clock prior hash, evaluator SHA a864b07a..., future-data status). The seven
      S106 configs are untouched. scripts/test_round4_configs.py: 56/56 refusal/config checks pass using in-sample files only
      (logs/test_round4_configs_20261021.log).
    - Dated amendments appended to the three round-4 registrations (343298093 priority correction and NFPP 0.00097; 151767028 RAVEN
      nsfp09 credit; 188664994 timing-uncertainty caveat, reference-depth provenance 412 vs 420 +- 43 ppm without S26, 239-614 ppm range,
      S117-S119 coverage; all three: primary-sector rule, config hashes, TESScut TIME/TIMECORR clock exception, generic paragraph secondary).
    - New versions (scripts/freeze_horizon_fix.sh; ephemerides reproduced exactly by dry runs, overlapping rows identical):
      162304222 v4 (CSV b4a26083...), 53825235 v3 (1408a7cd...; S108 and early S109 labelled retrodictions), 3367979 v3 (0e8f5ea1...).
      The template wrongly wrote "First freeze for this object" / "v4 supersedes v2": dated corrections appended; template fixed.
    - results/ERRATUM_PREDICTION_HORIZON_2026-10-21.md (two bugs, five records, handling as decided). STATUS corrected (v1.14 current
      release; local vs public freezes; 343298093 and 151767028 credits).
122. 2026-10-21 — Row-aware matcher results (results/prior_match_20261021.csv; 9,246 TIC records, 7,025 period matches across mirrored
    corpora) and a primary-source check of RAVEN (Lafarga et al. 2026, MNRAS, arXiv 2603.22597; Zenodo 19661443 downloaded 2026-10-21 to
    results/prior_search_round4/data/20261021_raven/). Earlier machine detections missed by our searches:
    - TIC 80387959 (published as "no human-reported candidate"; preprint v1.3 says "no catalogued periodic signal"): RAVEN first-stage
      nsfp09 candidate at P = 4.19222 d (prob_NSFP 0.98) plus a P/3 alias; NOT in RAVEN's vetted/validated tables. The preprint sentence is
      false and needs a new version; README/REPORT need qualification.
    - TIC 249813122 (README: prior "none"): RAVEN nsfp09 P = 4.17453 d. TIC 333661705 (brahle credit): also RAVEN. 151767028: also RAVEN.
    - Round-3 table "none found": 122522485, 159033763, 162304222 appear in eumemic all_signals.csv.gz (public raw BLS output) at our
      period; 196514928 and 283913390 appear in eumemic's false_alarm_classifier_table as label "real", class "offset".
    - No earlier detection for 183374279, 61310956, 89247735, 188664994, 195343302 and 14 others (bounded search).
    Draft: results/ERRATUM_PRIOR_DETECTIONS_2026-10-21_DRAFT.md. Awaiting the author before any public correction.
123. 2026-10-21 — Re-check (results/REVIEW_round4_recheck.md): "No" until R1-R5. Fixes (local; nothing published):
    - R1: item 121 and the erratum wrongly said 3367979 v3's 399 shared rows were identical: v3 omitted --ground, so its sector labels
      changed and its text kept TESS clauses. Corrected; dated superseded notice appended to v3. 3367979 v4 frozen 2026-10-21 03:40:48
      UTC with --ground --ground-mmag 0.6 (CSV b6c94c8e...; same ephemeris; all 399 shared rows identical in every field; 0.6 mmag per
      10-min bin = SNR 4 per transit at 788 ppm / 1.30 h). prereg_v2.py gained --ground-mmag (the ground clause was a fixed 1.5 mmag).
    - R2: prior_match.py now recognises pipeline-prefixed period columns (bls_per, juliet_per, tls_period, ...), excludes uncertainty
      columns, records label/cls/prob fields and lists TIC-bearing tables without a period column as UNRESOLVED (*_unresolved.csv).
      Regression tests scripts/test_prior_match.py (primary RAVEN tables, neighbouring-row case, gzip, unresolved): pass
      (logs/test_prior_match_20261021.log). Full re-run -> results/prior_match_20261021b.csv.
    - R3: configs/conformance/ROUND4_LOCK.json (SHA-256 of the 8 configs and their c0 priors; manifest SHA d7a20a59...);
      scripts/validate_round4_inputs.py binds config, prediction CSV, evaluator and c0 prior before data access, the clock record to
      that config and prior, and the evaluator output to that config and light curve. The pinned evaluator and clock tool are unchanged
      (S106 tests keep their published code). scripts/test_round4_configs.py rewritten (fresh directory, required exit status, outputs
      bound to their case; adds tampered prior bytes/path/hash and stale clock/result cases): 144/144 pass
      (logs/test_round4_configs_20261021b.log). Dated note appended to the three round-4 registrations making the validator required.
    - R4: the "first human(-vetted)" wording is withdrawn for 80387959; the reviewer's replacement text is adopted in the prior-detections
      erratum and STATUS; the public-correction table now lists README, REPORT, prior_search/VERDICTS.md, the preprint, both outcome
      tables and a dated correction file for the DDT proposal (sending anything to the DDT office is the author's decision). RAVEN dates
      stated as paper 2026-03-23 / Zenodo displayed 2026-03-25, created 2026-04-20. 151767028: primary RAVEN confirmation appended.
    - R5: prereg_v2.py writes one introduction chosen from the requested version and the records that exist ("vN supersedes vK" with
      K = the latest earlier record; refuses --version > 2 without one).
    Integrity: all 50 frozen prediction CSVs match their JSON and registration hashes; the seven S106 configs equal their v2.1 public copies.
124. 2026-10-21 — Full matcher re-run with the R2 fixes (results/prior_match_20261021b.csv; 9,258 TIC records, 7,029 period matches):
    the same 25 objects match as before, now including the primary RAVEN tables directly (bls_per). No match for 183374279, 61310956,
    89247735, 188664994 or 195343302. 86 TIC-bearing tables without a period column are listed in results/prior_match_20261021b_unresolved.csv;
    for the first-report objects and the round-4 three, the only such hits are Nigraha tic2file-sec*.csv light-curve index tables
    (188664994: S17/S23/S24/S26; 61310956: S22), which are file lists, not reports. The prior-detections erratum is unchanged by the re-run.
125. 2026-10-21 — Second re-check (results/REVIEW_round4_recheck2.md): "No" until the clock-record binding and the correction inventory
    are fixed. Fixes (local; nothing published):
    - validate_round4_inputs.py result stage now requires the evaluator output's clock_record.sha256 to equal the SHA-256 of the clock file
      given, and every hash (config, evaluator, light curve, clock record; clock-stage prior/prediction/light-curve) to be present and a
      well-formed SHA-256 (fail closed). An output without clock provenance is accepted only as a PRE-CLOCK outcome (INVALID_INPUT,
      INSUFFICIENT, CLOCK_UNVERIFIED), never as clock-dependent scoring. test_round4_configs.py: positive fixture now a genuinely bound
      scored output; new refusal cases (other clock file with identical identity fields but other corrections, science outcome without
      clock provenance, missing/malformed hashes, other evaluator/config; clock record without light-curve hash); 200/200 pass
      (logs/test_round4_configs_20261021c.log). Addendum appended to the three round-4 registrations.
    - Prior-detections erratum: points to the corrected matcher run (20261021b); the correction inventory now covers every local copy found
      by a text search: repository README/REPORT/VERDICTS/PRIOR_SEARCH and both outcome tables; the preprint; BOTH dataset versions
      (v1.0 and the published v1.1, which the review did not list: README, REPORT, VERDICTS, PRIOR_SEARCH, documents/note.tex); local
      working copies.
    - 3367979 v4: dated clarification of the precision arithmetic (0.597 mmag; ideal SNR 3.98 at 0.6 mmag, 1.6 at 1.5 mmag).
    - prereg_v2.py: the no-predecessor refusal for --version > 2 now runs before any data access or write (tested on 195343302: refused,
      no file written).
    Hash inventory, defined: 50 v2+ prediction CSVs under results/vet*/ match their final_ephemeris_v*.json hashes (the review's 46 are the
    generator-produced registrations with CSV/JSON/Markdown; its 55 add v1 and other records). Seven S106 configs equal their published
    copies; public_release/ unchanged.
126. 2026-10-21 — Third re-check (results/REVIEW_round4_recheck3.md): "Yes — ready to include in v1.15 within the requested review
    scope". It approves the corrections for release assembly, not an assembled release (which does not yet exist): the dated-notice plan in
    the prior-detections erratum must be carried out, not the old claims re-exported. Operational note from the review, adopted: the
    validator's result stage needs a clock file even for pre-clock outcomes, so an early INSUFFICIENT/INVALID_INPUT without a clock record
    is refused (exit 2); such a refusal and the evaluator's original early outcome are reported as they are, and no clock record is ever
    fabricated to obtain BOUND. Next: assemble v1.15 + preprint v1.4 + dataset v1.2 + DDT correction file, final re-check of the
    assembled release, then the author's go to publish.
127. 2026-10-21 — Author's go: assemble v1.15 + preprint v1.4 + dataset v1.2 + DDT correction (nothing published yet).
    - Dated pointer notes appended to 162304222 v3, 53825235 v2, 115692561 v2 (omission disclosed; S106 test stays the frozen list),
      3367979 v2 (generated without --ground; list truncated).
    - public_release/ (uncommitted): preregistration/TIC151767028, TIC343298093, TIC188664994 (+ qlp_clock_v2 priors), TIC3367979 (v2-v4;
      frozen 2026-10-19 but not published before), 162304222 v4, 53825235 v3, updated notes; preregistration/ERRATUM_PREDICTION_HORIZON_
      2026-10-21.md; prior_search/ERRATUM_PRIOR_DETECTIONS_2026-10-21.md (final); conformance_round4/ (8 configs, lock, validator, config
      maker, tests + log, README); tables/round4/ (pool, pixel, triage, old prior table, matcher runs and targets);
      tables/NOTICE_PRIOR_REPORTS_2026-10-21.md; corrections/DDT_PROPOSAL_80387959_CORRECTION_2026-10-21.md (also ddt_80387959/);
      reviews_round4/ (review, three re-checks, prompts); scripts updated/added; dated correction prepended to prior_search/VERDICTS.md and
      PRIOR_SEARCH.md; README (date line, 80387959 paragraph and prior-report bullet, 249813122 row, 3367979 note, round-3 notes, new
      round-4 and corrections block, Reproduce, Related Zenodo records); REPORT correction 9 and marker; CITATION 1.15; MANIFEST_v1.15.md.
      The empty stray directory "preregistration/TIC122522485 206620592 ..." (untracked, never published) was removed.
      conformance_v2.1/scripts/qlp_clock_v2.py is kept as hashed in that bundle (README says so). Checks: no previously public prediction
      CSV changed; registrations append-only, VERDICTS/PRIOR_SEARCH prepend-only; no session links, secrets or e-mail addresses.
    - Preprint v1.4: note_allsky/note.tex (v1.3 kept as note_v1.3.tex/.pdf) - prior-report paragraph replaced by the reviewed RAVEN
      wording; tectonic, 2 pages; zenodo_upload/preprint_v1.4/ (md5 f8b44ce904036c58c877b08dc0e9378c).
    - Dataset v1.2: dataset_v1.2/ = v1.1 + v1.2 README notice, REPORT notice and markers, dated corrections in VERDICTS/PRIOR_SEARCH,
      preprint v1.4 in documents/, the erratum; checksums regenerated (211 files; only the declared files differ from v1.1);
      zenodo_upload/supporting_data_and_code_v1.2.zip (213 entries, md5 fbf0fe5df994e42062023855068853e1 after the line-number label fix; checksums verify after unzip; scan clean).
    Next: final re-check of the assembled release, then the author's go to publish.
128. 2026-10-21 — Before the final check: (1) tables/round4/README.md marks allsky_round4_prior.csv as superseded (DECISIONS 113 inline
    check; false 188664994 tag, missed 343298093). (2) Scan for this session's scratchpad paths: none in any new v1.15 file; already
    published reviews from v1.10-v1.11 (conformance_v2.1/reviews/, reviews_2026-10-20/) and scripts/download_lcs.sh contain local
    /tmp/claude-501/... paths with a session transcript id (not a session URL); left as published, reported to the author. (3) Publication
    texts drafted for review: zenodo_upload/RELEASE_NOTES_v1.15.md, zenodo_upload/ZENODO_DESCRIPTIONS_2026-10-21.md, and
    zenodo_upload/preprint_v1.4/description_v1.4.html. The preprint's Zenodo description (all versions) repeats "no human-reported
    candidate", so v1.4 REPLACES the description (scripts/zenodo_newversion_staged.py gained "REPLACE:<file>"); earlier versions of the
    preprint (23462434, 23462857, 23463582, 23512950) and dataset (23462438, 23512928) get a dated prepended notice. Erratum line numbers
    labelled as v1.14 line numbers (all three copies); dataset v1.2 checksums and zip rebuilt.
129. 2026-10-21 — Assembled-release review (results/REVIEW_v1.15_assembled.md): "No-go" for three documentation fixes; all numerical
    artifacts, manifest, frozen records, dataset checksums/ZIP and the compiled preprint pass. Fixed: (1) the dataset v1.2 Zenodo note
    now lists every changed file (README, REPORT, both prior-search files, note.tex/pdf, erratum, checksum lists) instead of "all other
    files identical"; (2) the preprint v1.4 replacement description no longer says "blind holdout years" or "all code and data are public"
    in its summary (retrospective leave-one-year-out consistency checks; repository scope and Reproduce limits), with a "Version history"
    label; (3) README round-4 block lists the five truncated records (162304222 v2 and v3). Reviewer's judgment on DECISIONS 128(2): leave
    the already-published scratchpad paths as published. Manifest and public DECISIONS regenerated.
130. 2026-10-21 — PUBLISHED after the assembled-release re-check (results/REVIEW_v1.15_assembled_recheck.md: yes) and the author's go,
    in the reviewed order: (1) preprint v1.4 10.5281/zenodo.23535541 (description replaced by the reviewed text, verified identical in
    the draft; PDF md5 f8b44ce9...) and dataset v1.2 10.5281/zenodo.23535544 (v1.1 description + reviewed note, verified; zip md5
    fbf0fe5d...); (2) GitHub commit 9a17efc, tag and release v1.15 (no session link; release notes + the two new DOIs), archived
    automatically as Zenodo 10.5281/zenodo.23535575; (3) dated correction notice prepended to the descriptions of preprint v1.0-v1.3
    (23462434, 23462857, 23463582, 23512950) and dataset v1.0-v1.1 (23462438, 23512928); each grew by exactly the notice; public API
    check confirms all eight records. A first draft attempt failed with a TLS hostname error before any request was sent (nothing
    created); the retry succeeded. The Zenodo token used is the one from 2026-10-18, so it has not been revoked yet.
131. 2026-10-21 — ROUND 5 declared (author: "do first 1 and then 4"), before any round-5 processing. Pool: the 104 round-4 SECONDARY
    signals (results/allsky_round4_secondary.csv; next TESS sector S121 25, S122 18, S123 19, S124 16, S125 8, S126 2, S127 1, S128 3,
    S132 1, S134 11), selected by the item-112 filters; none is registered, protected or in the round-4 primary pool. Procedure = round 4
    unchanged, with the review lessons applied:
    1. Prior-report check FIRST with scripts/prior_match.py (row-aware, CSV.gz/zip, P/2-P-2P within 0.1 %), on a corpus refreshed
       today (eumemic, ahrazzle, brahle and the other round-4 repositories; ExoFOP TOI/CTOI exports) plus the primary RAVEN tables
       (Zenodo 19661443) and the earlier corpora; plus the TIC<id>_P<period> folder-name check. Matches are credited, not dropped.
    2. Pixel test (ffi_pixel_test.py via pixel_runner2.sh; in-sample sectors only; guard refuses S106+ and the protected TICs);
       classification by pixel_collect.py (ON <= 0.5 px all sectors, OFF >= 0.9 px).
    3. vet.py (v1.13) on ON_TARGET; triage with the round-3 thresholds (a path-only copy, as triage_round4.py); data-quality check of every
       sector used (round-4 lesson: 188664994 S26).
    4. TRICERATOPS (single run, screening only) on survivors; the author sets the cap before freezing.
    5. Freeze with prereg_v2.py (current version), configs + lock + validator as conformance_round4, before each primary sector is
       observed (S121 starts about 2027-08-23; dated windows exist only to S121, so later sectors are listed when dates are published).
    6. External review of the results before any release (prompt prepared at the end).
132. 2026-10-21 — Round 5 started: corpus refreshed (results/prior_search_round5/data/20261021/: 8 GitHub repositories, shallow clones;
    ExoFOP was down for maintenance - its export returned an HTML maintenance page, deleted - so the NASA Exoplanet Archive TOI table
    (8,151 rows) is used, with the 2026-10-20 ExoFOP CTOI snapshot); prior_match.py launched on the 104 (results/prior_match_round5.csv);
    pixel tests launched (two queues, results/allsky_round5_pixel_q{1,2}.csv).
    Round 6 (author's option 4, "fainter M dwarfs, Tmag 11.5-13"): a documentation-only scoping check found that range already covered by
    eumemic/exoplanets (4.04 million FGKM dwarfs, T < 13.5, Sectors 1-104, raw detections public) and RAVEN (2.2 million stars,
    Sectors 1-55, P 0.5-16 d). Draft design results/DESIGN_round6_faint_M_dwarfs_DRAFT.md proposes 13.5 < T <= 16 M dwarfs within 100 pc
    with TESS-SPOC/TGLC light curves; it needs the author's approval and a design review (results/PROMPT_review_round6_design.txt) before
    any download. Round-5 results review prompt prepared: results/PROMPT_review_round5_results.txt (to send when round 5 is complete).
133. 2026-10-21 — Round 5 prior check and pixel tests done. prior_match.py (results/prior_match_round5.csv; 5,168 TIC records, 2,511 period
    matches across mirrored corpora): 10 of the 104 have a period-matched record somewhere (240488148, 240782253, 240910173, 252636793,
    346079633, 372186355, 372343190, 427279177, 446131714, 743411589); each will be classified by source type (candidate list, raw search
    output, classifier table, TCE/vetting table, RAVEN) only for survivors. Pixel tests (pixel_collect.py, unchanged thresholds): 104 ->
    ON_TARGET 21, OFF_TARGET 54, AMBIGUOUS 19, no 200-s sector 8, no data 2 (results/allsky_round5_pixel.csv). No shared-period pair among
    the 21. Eight of the 21 have P 12.4-18.4 d and depths 1.3-2.2 ppt, a pattern typical of orbit-period systematics; triage decides.
    vet.py launched on the 21 (results/allsky_round5_vetlist.csv; logs/round5_vet.log).
134. 2026-10-22 — Round 5 vetting and triage. vet.py on the 21 (logs/round5_vet.log, all exit 0). scripts/triage_round5.py = triage_round3.py
    with round-5 paths only (diff checked): PASS 2, WEAK 1, FAIL 18 (results/allsky_round5_triage.csv; main fail reasons: inverted-null
    margin 12, SNR 10, density 9). Survivors:
    - 240488148: P 1.512529 d, ~440 ppm SAP, SNR 13.3, 1.4 R_E, 3/3 years; next S121. Independent rediscovery: eumemic/ahrazzle tier-B
      candidate (results_public/candidates_allsky.csv, P 1.512519 d; their classifier label "real", class "clean"). S82 somewhat noisier
      (6-h range 1.17 % vs ~0.35 %), not corrupt; kept.
    - 372343190: P 1.202779 d, ~250 ppm, SNR 8.8 (WEAK), density ratio 0.63, 3/4 years; next S122. Only earlier record: Nigraha's raw
      per-sector BLS table (period_info-sec17.csv, P = 0.60108 d = P/2) - a raw machine output, not a candidate report. Sectors uniform.
    - 13450993: P 14.591174 d, ~2.5-2.8 ppt, 4.2 R_E, SNR 9.4; next S124; no earlier record. WEAK EVIDENCE despite PASS: one transit per
      sector (S18, S58, S85, S86); the 2019 event has 4 in-transit points (30-min cadence), 2022 is not detected (SNR 1.1), 2024 carries
      the signal; odd/even depths 892 vs 2851 ppm (passes only through large errors). The period is poorly constrained (aliases possible).
    TRICERATOPS running (scripts/tri_runner_round5.sh).
135. 2026-10-22 — Round 5 TRICERATOPS (single run each, screening only, last 3 local in-sample sectors): 240488148 FPP 0.101 / NFPP 0.037
    (S56, S82, S83); 372343190 FPP 0.678 / NFPP 0.656 (S84-S86; folded depth used 151 ppm); 13450993 FPP 0.611 / NFPP 0.478 (S58, S85, S86;
    folded depth used 105 ppm, far below the 2.5-2.8 ppt event depth - the fold over single-event sectors dilutes it). 372343190 and
    13450993 exceed FPP 0.5 (a nearby or eclipsing-binary origin is more likely than a planet). Only 240488148 remains plausible; it is an
    independent rediscovery. Awaiting the author's cap.
136. 2026-10-22 — CORRECTION to item 134 and freeze PAUSED. The author answered "Freeze" (TIC 240488148). Before running prereg_v2.py,
    the prior-match rows for 240488148 were re-read. Row 1 of results/prior_match_round5.csv (PERIOD_MATCH, rel. diff 7e-6) is
    results/prior_search/data/github_sweep/advaitpaliwal__TIC240488148/data/search/autovet.csv: a repository dedicated to this
    star (in our corpus since the 2026-10-18 sweep), which item 134 and our report to the author left out. Item 134 credited only the
    eumemic/ahrazzle tier-B list.
    The repository (github.com/advaitpaliwal/TIC240488148; read-only GitHub API check 2026-10-22, last commit b919f1b 2026-10-12) is a
    human-vetted candidate report:
    - discovered 2026-10-08, released 2026-10-09 (CITATION.cff v1.0);
    - P 1.5125149 +- 0.0000029 d, T0 BJD_TDB 2460393.34348, 411 ppm, 1.41 h, 1.37 R_E;
    - six TESS-SPOC sectors plus QLP, six-sector difference-image localisation;
    - TRICERATOPS + MOLUSC FPP 0.020-0.024;
    - an RNAAS research note in editorial revision (revision1/response.txt);
    - a public ephemeris through 2027-12-31 at about 4-5 min, so it covers S121;
    - a prepared but not uploaded ExoFOP CTOI row.
    It is not in the 2026-10-20 ExoFOP CTOI/TOI snapshots or the 2026-10-21 NASA TOI table. Our P (1.512518 d) is the same signal.
    The matcher found the record; the source-type classification promised in item 133 was not done row by row. Same class of error as
    the 343298093 and 80387959 misses. The round-5 refresh (8 repositories) did not re-clone this repository; the older copy was still
    scanned. Nothing was frozen, downloaded or published. The question goes back to the author: freeze as a replication test of our
    pipeline's ephemeris, crediting Paliwal as discoverer, or close round 5 with no freeze. Round-5 review prompt updated to state the miss.
137. 2026-10-22 — Round-5 results review (results/REVIEW_round5_results.md): "Include after listed fixes; no freeze or release approval".
    Findings re-checked by us before acting. R5-1 confirmed:
    - moosesteve21/PlanetCandidates/TIC240488148/README.md reports the same star, found 2026-10-12, P 1.5125120 d;
    - it was already in our corpus (prior_search_round2 sweep).
    R5-2 confirmed and wider than reported. scripts/triceratops_qlp.py (public since v1.12) folds every cached QLP file of the TIC, but
    records only the three aperture sectors. Audit: results/triceratops_qlp_sector_audit_20261022.json. It lists the files present at run
    time that passed the 1000-point cut. Photometry != recorded list for 8 of the 15 runs:
    - 151767028 (+S36, S63)
    - 160330868 (+S32)
    - 183374279 (+S2, S29, S69)
    - 188664994 (+12 sectors S20-S73; S26 not among them)
    - 196514928 (+S34)
    - 343298093 (+S13, S39, S66, S93, S100)
    - 372343190 (+S52, S57, S58)
    - 61310956 (photometry S45, S46, S72; S22 aperture only)
    No run used a sector >= 106. Several of these values appear in published records (rounds 3-4, v1.15).
    R5-3, R5-4, R5-9 confirmed from report.json (13450993: global real-top P 16.867 d, not the 14.591 d candidate).
    R5-5 confirmed and wider. Re-classification of rounds 2-5 with scripts/pixel_collect_v2.py (outputs results/*_pixel_v2.csv; v1
    tables unchanged): 40 ON_TARGET objects become AMBIGUOUS_INCOMPLETE (a NaN or failed sector). 321980862 (round 3, 0.5028 px) and
    389029596 (round 5, 0.8970 px) change class through rounding. Four FROZEN objects were ON_TARGET with one non-finite sector: 91617711
    (S71), 253931796 (S68), 160330868 (S98), 188664994 (S80). Their on-target label rests on 1-2 finite sectors. Their frozen predictions
    are unaffected; the published wording needs a qualification.
    Author's decisions (2026-10-22): (1) ROUND 5 CLOSED WITH NO FREEZE. 240488148 is a recovery of a previously reported candidate
    (eumemic/ahrazzle P 1.512519 d; Advait Paliwal P 1.5125149 d, report 2026-10-09; moosesteve21 P 1.5125120 d, found 2026-10-12;
    our refined P 1.5125181513 d). We claim no first discovery or validation. 372343190 and 13450993 stay unregistered (weak / not
    resolved). (2) Go for the fixes (item 138).
    Corrections to item 134/135, adopting the review's wording:
    - periods are the refined 1.512518 d / 1.202785 d (1.512529 was the initial search value);
    - Nigraha's record is a raw per-sector TLS search output, not BLS;
    - 13450993 has sparse usable events and NO retained in-transit S85 points (not "one transit per sector");
    - its triage PASS uses a global null margin from another period (16.867 d), not a candidate-period significance; the candidate is
      deferred as weak, with possible aliases;
    - the 13450993 TRICERATOPS run does not represent the vetted 2.5-2.8 ppt events; the "nearby/binary more likely" inference is
      WITHDRAWN. No replacement FPP is quoted. The 372343190 run used six photometry sectors, not three.
    - ON_TARGET means "passes the finite-offset pixel screen", not neighbour exclusion.
    - Chronology: prior matching and pixel screening ran concurrently (03:14:57 / 03:15:03 UTC). The prior results existed before
      vetting and survivor selection. This differs from item 131's "prior check FIRST". The decision log alone does not authenticate when
      item 131 was written.
138. 2026-10-22 — Fixes (local; nothing published, nothing frozen, no new data downloaded):
    - scripts/triceratops_qlp_v2.py: explicit --sectors / --phot-sectors; holdout guard (sector <= 105 and no registered test target)
      before any file or TESScut access; exact-path FITS with a TICID/SECTOR header check; vet.py edge rule; inputs + SHA-256 + per-sector
      in-transit counts recorded. The v1 script and its outputs are kept unchanged for provenance. Tests: scripts/test_triceratops_qlp_v2.py
      20/20 (logs/test_triceratops_qlp_v2_20261022.log). Not run: the review asks for no replacement FPP values.
    - scripts/pixel_collect_v2.py:
      - full-precision offsets from the per-sector JSON;
      - attempted / finite / non-finite / failed sector counts;
      - an object with a non-finite or failed sector cannot be ON_TARGET.
      Applied to rounds 2-5 (item 137).
    - scripts/prior_match.py recognises "tid" (NASA Exoplanet Archive TOI schema). The regression test gained a NASA-schema fixture; it
      fails on the previous matcher and passes now (logs/test_prior_match_20261022.log). Direct join: no NASA TOI row for any of the 104.
    - Not done: a candidate-period null statistic for 13450993 (optional; candidate deferred instead).
    - Draft correction for the next release: results/CORRECTION_TRICERATOPS_PIXEL_2026-10-22_DRAFT.md.
139. 2026-10-22 — Round-6 design revised after the design review (results/REVIEW_round6_design.md, R6-1 to R6-10; author's go):
    results/DESIGN_round6_v2.md (SHA-256 417afa6c3413e4fd...; v1 draft kept unchanged).
    - The reviewer's replacement title, premise, S0-authorization and holdout texts are adopted verbatim.
    - Both samples (A: 11.5<T<=13.0, B: 13.5<T<=16.0) are carried through S0, with field-validity rules.
    - Six S0 deliverables, with metadata-only guards.
    - Proposed holdout default: S1-S105 for design/search; every sector >= S106 is test for the whole eligible pool, across all products.
    - Later gates written for detrending, search grid, radius-dependent depth scope (0.8-6 R_E; no fixed 50 ppt), calibration
      (n >= 2995, N*q), faint-star pixel vetting, TRICERATOPS and a product-specific freeze/scoring path.
    - Round-5 lessons added (row-by-row prior adjudication).
    Re-check prompt: results/PROMPT_recheck_round6_design.txt. No round-6 query or download yet; S0 starts only after the re-check and
    the author's approval.
140. 2026-10-22 — Round-5 re-check (results/REVIEW_round5_recheck.md): "Sufficient after listed changes". Applied (local only):
    - C2: CORRECTION to item 137. Forty rows change class: 38 ON_TARGET rows become AMBIGUOUS_INCOMPLETE; TIC 321980862 goes from
      ON_TARGET to AMBIGUOUS; TIC 389029596 goes from OFF_TARGET to AMBIGUOUS. Item 137 said "40 ON_TARGET objects".
    - C1/C1b/C4: scripts/triceratops_qlp_v2.py.
      - The docstring no longer claims vet.py event selection; it states the shared gap-edge mask, the separate preparation and the
        status UNVALIDATED.
      - The manifest adds the ephemeris values, the report.json hash, aperture sectors requested/used/failed, and cutout paths, hashes
        and pixels. The cutout SECTOR and target position are checked before use.
      - --out is a created Path directory.
      - Tests: 25/25 (logs/test_triceratops_qlp_v2_20261022b.log); new cases are output join, TICID/SECTOR header refusal on synthetic
        FITS, and no globbing.
    - C3/C5: draft correction reworded. FPP values are the original saved single-run outputs; the old pixel screen used rounded
      offsets. Claimed discovery dates are separated from the verified public dates. A placement list for the dated notes was added.
    Round 5 is closed; the correction goes into the next release (author's go).
141. 2026-10-22 — Round-6 design re-check (results/REVIEW_round6_design_recheck.md): "S0 may start, after the author's approval".
    Author approved S0 ONLY (metadata). Conditions: lock the selection definitions and pass the wrapper's synthetic refusal tests before
    the first query. No photometry retrieval, pilot or search is approved. Reviewer refinements adopted for S0:
    - fail-closed allowlist wrapper with redirect checks;
    - hashed selection specification (numerical absolute-magnitude band, missing-uncertainty and tie policies, alias-resolving
      exclusion);
    - folder-named-after-TIC wording;
    - S106+ held out during S0;
    - scope-table wording.
142. 2026-10-22 15:11 UTC — Round-6 S0 preparation.
    Pre-S0 orientation, before any S0 query: MAST documentation pages (archive.stsci.edu/hlsp/tess-spoc, /hlsp/tglc) and HTTP HEAD
    size checks on manifests. No catalogue, metadata or photometry query.
    Archive limits found:
    - TESS-SPOC bulk target lists and dl-lc.sh scripts exist for S1-S85 only (S86-S105 return 404); later sectors must come from MAST
      CAOM metadata.
    - Example sizes: TESS-SPOC s0050 target list 8.0 MB, dl-lc.sh 47.9 MB; TGLC s0050 target list 99.5 MB, llc.sh 457 MB.
    - TGLC covers S1-S55; its documentation states 1.3-12.7 million light curves per sector.
    Design text v2.1 (results/DESIGN_round6_v2.1.md, SHA-256 101c169a...) adopts the re-check wording.
143. 2026-10-22 15:12 UTC — S0 selection specification LOCKED before any S0 query:
    results/round6_s0/SELECTION_SPEC_v1.0.json (SHA-256 12fb5bf7f9e747c5e5eafc858673f5e74d5c270803ad219323bcd0d18191df26).
    - Distance: Gaia DR3, parallax >= 10 mas and parallax_over_error >= 5, no zero-point or extinction correction.
    - Cuts: Teff <= 3900 K, R <= 0.6 R_sun, TIC lumclass DWARF, empty TIC disposition.
    - Absolute-magnitude band: Pecaut & Mamajek dwarf locus (M_G vs BP-RP), -1.5 / +1.0 mag.
    - Missing-value and missing-uncertainty rules, deterministic TIC-DR3 tie rule.
    - Identity exclusion of the 42 registered/protected TICs by TIC id, DR2 id, DR3 id and 2" position.
    - Holdout masking of report-table outcome columns: rows with sectors >= 106 or dated on/after 2026-07-11.
    - Availability classes and sources.
    Any change requires a dated item before the selection query.
144. 2026-10-22 15:14 UTC — S0 wrapper scripts/s0_net.py (SHA-256 446511d9b8c8172f...) passes its synthetic refusal tests:
    scripts/test_s0_net.py (SHA-256 2f5c251801182586...), 38/38, logs/test_s0_net_20261022.log. No network is used in the tests.
    The wrapper is a fail-closed allowlist:
    - allowed: VizieR/Gaia/NASA TAP, MAST invoke limited to Caom.Filtered and Catalogs TIC services, TESS-SPOC/TGLC target lists S1-S105
      only, the TGLC readme, the Pecaut & Mamajek table, and the ExoFOP TOI/CTOI exports;
    - refused: LC/FFI/TPF/cutout files, DV/TCE/plot endpoints and every byte-download manifest (dl-lc/dl-tp/dl-dv/llc);
    - redirects are re-checked; content type and size are checked; manifest lines naming sector > 105 are dropped;
    - holdout outcome columns are masked by substring match (one fix during testing: a prefix match missed pl_orbper; the safe side is
      over-masking);
    - guarded_open refuses data/ caches, FITS and the catalogs S106 manifests.
    One test-driven code change before the first real request. The first real S0 request follows this entry.
145. 2026-10-22 15:18 UTC — S0 wrapper change, test-driven. MAST serves the target-list CSVs as application/octet-stream,
    which the wrapper refused (fail-closed, logged). Octet-stream is now accepted only for allowlisted .csv/.txt manifests, and only
    after sniffing the first 4 kB: plain text required, no FITS header, no NUL bytes. Four new tests (FITS bytes, binary bytes,
    octet-stream on TAP, plain-text manifest); 42/42 pass (logs/test_s0_net_20261022b.log).
    Additions to the availability inventory (selection unchanged): CAOM also returns QLP, SPOC 2-min/20-s and TGLC (S1-S11) light-curve
    records. They are kept for the product-hierarchy deliverable.
146. 2026-10-22 15:26 UTC — S0 execution change, dated before the selection query (no cut changed).
    - TIC source: the TIC v8.2 copy at MAST (Mast.Catalogs.Filtered.Tic, the TIC's home archive) replaces the VizieR copy IV/39/tic82.
      VizieR timed out even on a 1-degree band (300 s) and on COUNT(*). Same catalogue and the same prefilter (11.5 < Tmag <= 16.0,
      plx >= 7). MAST count: 451,657 rows. It is fetched in declination bands; the column mapping to the spec's field names is
      recorded in the output.
    - Gaia DR3: the single anonymous async job was aborted at the 60-s anonymous execution limit. The same query is run as 200
      source_id slices (HEALPix-level-12 ranges), sync, about 10 s each, and concatenated; slice completeness is checked.
    The registered/protected identities (42 TIC rows; DR3 ids via dr2_neighbourhood) were already fetched from VizieR (identical
    catalogue) and are re-fetched from MAST for consistency.
147. 2026-10-22 15:29 UTC — S0 wrapper fixes, test-driven; 45/45 tests pass (logs/test_s0_net_20261022c.log).
    (1) guarded_open refused the published-table corpus results/prior_search*/data/ because the path contains "/data/". The refusal now
        applies to the top-level data/ photometry caches only. Tests added: corpus readable; top-level data/ non-FITS file refused.
    (2) The 2026-10-20 ExoFOP CTOI snapshot has no sector or date column. Its outcome columns are masked for ALL rows (membership
        only), via mask_holdout(kw_all=True), with a test.
    ExoFOP returned HTTP 503 (maintenance page) again. The fallback is the NASA Exoplanet Archive TOI table (8,151 rows; masked by
    toi_created >= 2026-07-11) plus the CTOI snapshot (5,138 rows, fully masked). Fetched for the prior matrix: VizieR
    J/AJ/165/265/table1 (Ment & Charbonneau 2023 targets) and J/A+A/710/A352 tables a2, a3, a4, c1 (Tschudi 2026). No public parent
    lists were found in VizieR for NEMESIS I/II, Bryant et al. 2023 or GEMS; RAVEN publishes candidate tables only.
148. 2026-10-22 16:26 UTC — S0 selection funnel (spec v1.0, SHA-256 12fb5bf7...). Run 2 is the result of record.
    Implementation fixes made after run 1, both disclosed:
    (a) Locus parser: the Pecaut & Mamajek header line starts with "#SpT"; the parser now reads the main dwarf table (62 rows).
    (b) Order of operations: run 1 resolved TIC-to-DR3 ties BEFORE the spec's empty-disposition exclusion. A DUPLICATE/SPLIT twin
        sharing a DR2 id then knocked out a valid TIC as an "ambiguous tie" (8,562 tie exclusions). The disposition exclusion now runs
        first; no cut changed. Run-1 funnel kept as results/round6_s0/funnel_run1_tieorder_bug.json (A 34,482 / B 86,528).
    Run 2 (results/round6_s0/funnel.json):
    - inputs: Gaia DR3 506,246 sources (parallax >= 10, poe >= 5); TIC prefilter 451,653 rows; 20,186 TIC rows excluded by disposition;
      1,979 genuine ties excluded and listed (two or more valid TICs on one DR3 source); 27 lost to a closer TIC;
    - FINAL: sample A (11.5 < T <= 13.0) 34,547 stars; sample B (13.5 < T <= 16.0) 86,550 stars;
    - registered/protected identity exclusion removed 0 (all 42 lie outside both magnitude ranges or failed earlier cuts).
    Known incompleteness (to report, not fixed under spec v1.0): DR3 100-pc M-band stars with estimated T in range but no prefiltered
    TIC row number about 5,132 (A) and 7,099 (B). In a random 300 checked against the full MAST TIC:
    - about one third have no DR2 parallax in TIC, so the plx >= 7 prefilter dropped them;
    - about two thirds have no TIC row under that DR2 id;
    - 11 have a TIC Tmag just outside the range.
    Any fix (e.g. prefilter "plx >= 7 OR plx missing") is a spec revision needing a dated decision.
149. 2026-10-22 16:37 UTC — S0 holdout safeguard. A TIC-only run of scripts/prior_match.py over the corpus was stopped before
    it wrote anything: that tool stores each matched record's period, and corpus tables could hold signals derived from S106+ data
    for pool stars (the spec masks outcome fields before storage). It was replaced by scripts/s0_corpus_scan.py, which reads ONLY the
    TIC column(s) of each table and stores (tic, file, has_period_column, n_rows), plus folder names TIC<id>. The prior-matrix
    builder likewise reads only TIC columns from the eumemic, RAVEN, Ment, Tschudi and TOI/CTOI tables.
    Availability runs launched: tess-point S1-S134; CAOM light-curve metadata (TESS-SPOC/QLP/SPOC/TGLC) for the 121,097 pool stars;
    TESS-SPOC target lists S1-S85; TGLC target lists S1-S55 (about 5.5 GB of text, streamed and filtered, nothing stored but hits).
150. 2026-10-22 17:11 UTC — Round-6 S0 COMPLETE (metadata only). Report: results/round6_s0/S0_REPORT.md (SHA-256 dab45526ab186428...).
    Samples: A 34,547; B 86,550.
    Availability (CAOM 303/303 chunks; TESS-SPOC target lists S1-S85; TGLC target lists S1-S55; tess-point to S134):
    - B: 62,701 stars with LCs in >= 2 campaigns, 44,918 with TESS-SPOC in >= 2 campaigns, 59,606 with LCs in S56-S105;
    - CAOM lists QLP LCs for 55,295 B stars (T > 13.5).
    Prior matrix: 97.6 % of A is on eumemic's published faint-M searched-star lists (same Teff/R cuts, S1-S104); 0 % of B. RAVEN rule
    G < 14 covers 38 B stars. NEMESIS/Bryant/GEMS overlap is rule-based only (lists not public). TOI/CTOI hosts: A 117/72, B 33/40.
    New exposure finding: 299 pool stars (catalogs/s107_dwarf_targets.csv, our original 2026-10-17 search) have SPOC 2-min files in
    data/lc for S106 (149 stars) and S107 (all 299). They were listed by filename only. They are to be treated as retrospective and
    excluded from any prospective claim.
    Request-log audit: 969 allowed requests (TAP 397, MAST 413, manifests 153, docs/tables 6); 0 allowed requests matching a product
    pattern; refusals are test-suite cases plus the logged real ones (octet-stream; corpus path).
    Proposals for the author (none authorized):
    - drop A as a discovery sample;
    - B toward a bounded P1 pilot, with TESS-SPOC first, QLP as a cross-check and TGLC S1-S55 as an independent extraction;
    - S1-S105 design/search and S106+ test for the whole pool;
    - optional spec v1.1 to recover about 7,100 B stars lost to the TIC parallax prefilter.
    Review prompt: results/PROMPT_review_round6_S0.txt.
151. 2026-10-22 17:14 UTC — S0 report revised (supersedes the hash in item 150). results/round6_s0/S0_REPORT.md is now
    SHA-256 cf4f6720d025f1fa...
    (1) New table, as the re-check required: status of S106+ as of 2026-10-22 (scripts/s0_holdout_status.py,
        results/round6_s0/holdout_status.{csv,json}). Classes: (d) previously examined, (a) observed with a public LC, (b) observed
        with no public LC yet, (c) in progress or future.
        - B: (a) 2,406 stars, (b) 8,345, (c) 44,789, (d) 0.
        - A: (d) 299, (a) 1,232, (b) 3,211, (c) 17,875.
        Special sector 1751 (3I/ATLAS) is treated as a test sector (conservative).
    (2) The 299 previously examined stars are confirmed SEARCHED, not just downloaded: search_pipeline.py loaded every SPOC 2-min
        sector of each S107 target (DECISIONS 3, 5). All 299 are in sample A.
    (3) NASA TOI table re-masked on max(toi_created, rowupdate) >= 2026-07-11: 884 rows masked, 87 before. Membership is unchanged
        (A 117, B 33). The Tschudi and Ment tables got a holdout note in their meta files: both predate S106.
152. 2026-10-22 17:38 UTC — Round-6 S0 review (results/REVIEW_round6_S0.md): "S0 is not complete". Findings S0-1 to S0-10
    were checked by us. S0-1 is confirmed in our files: the combined raw/gaia.csv and raw/tic.csv store Gaia DR2 ids as floats
    (e.g. 1153598151720704.0, scientific notation). The integer cast then shifts ids by up to 256, so the joins, ties and samples of
    run 2 are wrong. The original slice/band files keep exact ids.
    Run 2 is preserved unchanged as results/round6_s0/superseded_run2/ (with SHA256SUMS).
    The repair stays within S0 (metadata only; the author's S0 approval):
    - exact-ID rebuild with a regression test;
    - positive-allowlist holdout masking;
    - TGLC target lists counted as produced LCs and joined by exact Gaia DR3 id;
    - GEMS parent list attempted (Zenodo 15738847);
    - prior-cell wording;
    - wrapper hardening (content type, byte cap, payload logging, test tagging);
    - reproducible prefilter-loss diagnostic;
    - exposure ledger;
    - chronology and decision wording.
    Nothing beyond metadata is authorized; no P1 work until the author says so.
153. 2026-10-22 18:22 UTC — S0 repairs after the review (item 152); all metadata only.
    Access layer (S0-7, S0-2, S0-5): scripts/s0_net.py (SHA-256 95dd57b5d638c897...).
    - Refuses a missing content type. Every non-JSON body must look like text (UTF-8, at least 95 % printable, no FITS/NUL).
    - Streamed bodies have a byte cap.
    - POST payload hash, TAP query text and MAST service/columns/filter names are logged. Synthetic tests are tagged and write to
      logs/round6_s0_requests_tests.log.
    - Holdout masking is a POSITIVE allowlist (explicit keep columns; every other column of a held row is blanked).
    - The GEMS Zenodo record (15738847) is allowed, as record JSON and .csv/.txt only.
    - Tests: 58/58 (logs/test_s0_net_20261022d.log).
    Identifiers (S0-1): scripts/s0_selection.py parses Gaia/TIC ids exactly from text (exact_ids, read_ids). Regression test
    scripts/test_s0_ids.py: 6/6, ids 128/256 apart. Combined raw/gaia.csv and raw/tic.csv were rebuilt from the original slice/band
    files. Registered DR3 aliases were re-fetched, because run 2 had queried rounded DR2 ids. The 2" identity match now propagates
    Gaia positions to epoch 2000.0.
    Snapshots (S0-2): the NASA TOI query now requests tid, toi and dates only; the CTOI snapshot keeps TIC ID and CTOI only. Earlier
    S0 copies, including those in superseded_run2/prior/, were stripped to these columns; their original hashes are in
    results/round6_s0/stripped_files_original_hashes.txt (superseded_run2/SHA256SUMS regenerated). EXPOSURE_LEDGER.md records what was
    stored before.
154. 2026-10-22 18:22 UTC — Round-6 S0 run 3 (result of record; runs 1-2 superseded). Report: results/round6_s0/S0_REPORT.md
    (SHA-256 ed456ce3303b6107...).
    - Funnel (exact ids): A 35,036, B 87,208; 0 ambiguous ties; 30 lost to a closer TIC. This matches the reviewer's independent
      reconstruction.
    - Prefilter diagnostic (seeded, unique sources): of 300 unmatched sources, 272 have no TIC parallax and 28 a TIC Tmag outside the
      range. Run 2's "two thirds have no TIC row" was an artifact of the rounding.
    - Availability: TGLC manifests count as produced LCs, resolved by exact DR3 id (901 rows re-assigned to pool stars). B: 81,618
      stars with any LC, 70,681 with >= 2 campaigns, 45,063 with TESS-SPOC in >= 2 campaigns, 60,046 with LCs in S56-S105.
    - Prior: GEMS parent list 72.5 % of A and 74.8 % of B; eumemic faint-M lists 97.6 % of A, 0 of B. RAVEN partial screen covers
      0 B stars.
    - Exposure: 307 A stars previously searched (S107 for all, S106 for 153); EXPOSURE_LEDGER.md. Corpus read errors: 7, all empty
      files.
    - Test-sector status for B: (a) 2,408, (b) 8,451, (c) 45,107 stars.
    Proposals unchanged in kind: drop A; draft a P1 design for B for review only. Re-check prompt:
    results/PROMPT_recheck_round6_S0.txt.
155. 2026-10-22 18:25 UTC — Run-3 verification and spec-text notes.
    (1) Star-for-star check: the run-3 samples equal the reviewer's independent exact-ID samples ([local temporary path redacted]
        sample_exact_{A,B}.csv): A 35,036 = 35,036, B 87,208 = 87,208, no star in one set and not the other.
    (2) Request-log audit of run 3 (entries after 17:38 UTC): 465 allowed requests (MAST 313, MAST archive manifests 140, Zenodo 9,
        Gaia 1, NASA archive 1, ExoFOP 1); 0 allowed URLs matching a product pattern. Whole log: 1,436 allowed.
    (3) No real manifest or GEMS line was dropped by the sector filter: the 4 REFUSED_LINES entries are synthetic test cases from
        before tagging. GEMS counts are complete.
    (4) Spec-text divergences, recorded here; neither is a cut change.
        - SELECTION_SPEC_v1.0 lists masked_column_patterns; the implementation now uses a stricter positive allowlist.
        - The spec says the 2" identity match is "at epoch 2016.0"; the implementation propagates Gaia positions to 2000.0, the TIC's
          native epoch. This is an equivalent test at a common epoch.
    Report SHA-256 after adding the audit total: da6bafff0492957e... (supersedes the hash in item 154).
156. 2026-10-22 21:05 UTC — S0 re-check (results/REVIEW_round6_S0_recheck.md): "S0 complete after the listed changes"; a P1
    design document may be drafted. Changes applied:
    - RC1: the ExoFOP-success paths (scripts/s0_prior.py exofop_toi_membership / exofop_ctoi_membership) read identifier and date
      columns only. The local CTOI snapshot is read with usecols. Caller-level synthetic tests: scripts/test_s0_prior_exofop.py, 4/4.
    - RC2: GEMS file verified against the deposit: md5 3e9745b7bc79bcabdf98a83554ff79b0, 495,018,405 bytes. It holds 153,606 rows /
      distinct ids, while the source description and paper state 149,316. It is labelled "deposited-table membership; final
      analysed-sample membership not individually verified". Counts unchanged (B 65,268).
    - RC3: s0_prefilter_loss.py saves the minimal TIC responses (prefilter_loss_tic_responses.csv), so the reasons can be recomputed
      (rerun: 272 missing parallax / 28 out of range); the locus end convention is documented. The stale run-2 file
      prefilter_loss_sample_tic.csv was removed from the run-3 directory; an identical copy is in superseded_run2/.
    - RC4: ledger "not displayed" statements relabelled as author declarations.
    - The stream-cap test now omits Content-Length; 58/58 pass.
    - Correction to item 155(4): "equivalent test" overstates it. It is a declared common-epoch (2000.0) implementation, with no
      exclusion in this run.
    S0 COMPLETE. Report SHA-256 44758aab0f394329...
    Author's decisions (2026-10-22):
    (2) Sample A dropped as a discovery sample.
    (3) Draft a P1 pilot DESIGN document for sample B, for review. Nothing executes.
    (5) Spec v1.1 approved: measure what an enlarged parallax prefilter adds. It must be locked before its query.
    (4) Asked for advice. Recommendation recorded: stars previously searched by this project are EXCLUDED from round-6 pools (all 307
        are in A, which is dropped); the filename inventory is rerun for any star added by v1.1.
157. 2026-10-22 21:06 UTC — Selection spec v1.1 LOCKED before its query: results/round6_s0/SELECTION_SPEC_v1.1.json
    (SHA-256 1186dffe0796a050c72abeb2e5a2270943ca4d44b9cc78a550536c4de5c86d07).
    - Sample B only; A dropped.
    - TIC candidates = the v1.0 prefilter UNION TIC rows of any parallax matched by exact DR2 id to unmatched DR3 100-pc sources. A
      query-volume screen of BP-RP >= 1.0 and 12.5 <= G <= 19.5 is applied (95,829 DR2 ids; >= 1 mag of margin beyond the v1.0 B
      sample).
    - Previously examined stars are excluded.
    - All other cuts are unchanged.
    The screen margins were set from the v1.0 sample's G/colour span and a count of query volume, not from any v1.1 result.
158. 2026-10-22 23:04 UTC — Spec v1.1 result (sample B). The lookup (95,829 DR2 ids, 192 chunks, row counts checked; 2 read
    timeouts retried) returned 98,195 extra TIC rows (raw/tic_v11_extra.csv).
    Funnel (results/round6_s0/funnel_v11.json): 105,344 in the magnitude range, then 92,187 final.
    - All 87,208 run-3 B stars are kept; 4,979 are added (T 13.5-16.0, median 14.39; median distance 81 pc).
    - "Lost to a closer TIC" rises to 18,280, as expected: the lookup also returned TIC rows for secondary DR2 neighbours of DR3
      sources that were already matched, and the locked closest-match rule discards them.
    - 0 ties.
    - Previously examined: 0 (filename inventory rerun on the v1.1 pool: exposure_inventory_v11.json).
    - Registered/protected: 0; closest 6.2".
    Availability and prior-matrix rows for the 4,979 added stars are not yet inventoried (metadata). They are to be done before any P1
    draw, under the same S0 tools.
    P1 pilot design drafted (document only): results/DESIGN_round6_P1_pilot_DRAFT.md; review prompt
    results/PROMPT_review_round6_P1_design.txt. Nothing executes.
159. 2026-10-22 23:38 UTC — P1 design review (results/REVIEW_round6_P1_design.md): "ready after listed changes"; P1-1 to P1-8
    blocking/major. Author's go (2026-10-22): (a) the metadata inventory of the spec-v1.1 pool, and (b) a revision of the P1 design to
    v2 for one more review. Pilot execution stays UNAPPROVED.
    Stopping rule recorded (author agreed with the recommendation):
    - if the v2 review still finds blocking issues, round 6 pauses;
    - if an approved P1 fails its pre-declared criteria, round 6 closes with the measured limits.
    The S106 scoring, the DDT reply and ground windows take priority over round 6.
    (a) is run as a FULL inventory of the 92,187-star v1.1 pool into separate *_v11 outputs (S0 tools, selected with S0_POOL=v11), not
    by patching run-3 files.
160. 2026-10-23 00:00 UTC — (a) Metadata inventory of the spec-v1.1 pool (92,187 stars; S0 tools with S0_POOL=v11; outputs
    availability_v11/, prior/*_v11*, holdout_status_v11.*, s0_stats_v11.json, s0_cost_v11.json).
    - Completeness: CAOM 231/231 chunks, 0 failed; all 85 TESS-SPOC and 55 TGLC target-list sectors ok; pointing done.
    - Corpus scan: 10,073 stars hit; 7 read errors, all empty files.
    - Availability: any LC 86,125; >= 2 campaigns 74,605; TESS-SPOC >= 2 campaigns 45,322; S56-S105 63,305.
    - Prior: GEMS deposited table 68,695 (74.5 %, as the reviewer computed independently); eumemic faint lists 0; RAVEN G < 14 screen 0;
      unique known hosts 71 (36 TOI, 41 CTOI, 6 both).
    - Test-sector status, B stars: (a) 2,432, (b) 8,963, (c) 47,810.
    Allocation table (scripts/s0_p1_allocation.py; p1_allocation_v2.{csv,json}; no star drawn): search-eligible 74,336, after
    excluding 71 K, 199 missing e_Rad and 17,581 with < 2 campaigns. 14 cells after 2 recorded merges; D 1,000 / C 3,000; about 733 D
    stars in the targeted 2 R_E stratum (R* <= 0.3).
    (b) P1 design v2: results/DESIGN_round6_P1_pilot_v2.md (SHA-256 36b99b53f64f5f93...), addressing P1-1 to P1-8. v1 is kept unchanged.
    Review prompt: results/PROMPT_review_round6_P1_design_v2.txt. Execution stays UNAPPROVED; the stopping rule of item 159 applies.
161. 2026-10-23 00:42 UTC — ROUND 6 PAUSED under the stopping rule of item 159. The P1 v2 review
    (results/REVIEW_round6_P1_design_v2.md) says "not ready". Two blocking issues:
    - B1: our QLP injection convention is wrong. QLP SAP_FLUX is deblended under the target-origin assumption (Huang et al. 2020,
      Sec. II-III; DRN004: TGLC-based decontamination from S94), so the extra 1/(1 + contratio) factor would bias the product
      comparison. This was our error.
    - B2: the C gate (<= 1 trigger in 3,000) has no consistent estimand, given the weighted stratified sample, the single-product
      trigger with no substitution (only about 1,816 C stars are expected to have two TESS-SPOC campaigns) and correlated sectors.
    Resolved per the reviewer: P1-3, P1-5, P1-7 at design level; allocation feasibility (reproduced exactly).
    Pre-run items noted for any reopening (not blocking on their own): P1 probability labels, the allocation rule and the approval
    order; P2 a total order for (S, M) and the alias/inversion control flow; P3 N2 is a stress test (counterexample probability
    0.0167), and the N1 wording is wrong; P4 the QLP clock policy and TGLC refusal policy; P5 C's machine-only real-orientation
    comparator; P6 the eligibility order and denominators.
    State at pause:
    - S0 complete; spec v1.1 pool B = 92,187 with full metadata inventory; allocation table computed, no draw;
    - no light curve was downloaded for round 6; D/C/K were never drawn.
    Nothing is published. Reopening needs the author's explicit decision and a v3 addressing B1-B2, then review.
    Priorities now: S106 scoring (on the author's go), the DDT reply, ground windows, and the next release with the round-5 corrections.
162. 2026-10-23 01:34 UTC — Author's go (2026-10-23): "go 3 and 1".
    (1) S106 scoring: QLP S106 is NOT yet released. https://archive.stsci.edu/hlsps/qlp/s0106/ returns 404; the QLP HLSP directory
        ends at s0105; MAST CAOM has QLP records only through S104. Nothing was downloaded. A session-only twice-daily check (cron
        94d49683, 7-day expiry) reports the release. Scoring then follows the locked conformance-v2.1 procedure under the author's
        standing go, starting with a run plan logged here before the first S106 file is fetched.
    (2) Release v1.16 ASSEMBLED LOCALLY (scripts/assemble_v1_16.py; nothing committed, pushed or uploaded):
        - round 5: tables/round5/, reviews_round5/, README block;
        - corrections/CORRECTION_TRICERATOPS_PIXEL_2026-10-22.md, with dated append-only notes in 6 registrations (151767028,
          343298093, 188664994, 253931796, 160330868, 91617711), notes beside 3 triceratops.json, README inline markers (FPP 0.031,
          0.020, 0.065-0.11; "All 26"), and REPORT correction 10;
        - scripts: triceratops_qlp_v2 + tests, pixel_collect_v2, prior_match (tid) + test, triage_round5, tri_runner_round5;
        - tables/pixel_v2/; CITATION 1.16; public DECISIONS regenerated; MANIFEST_v1.16.md;
        - release notes zenodo_upload/RELEASE_NOTES_v1.16.md; draft Zenodo notice for the dataset records
          (zenodo_upload/ZENODO_NOTICES_v1.16_DRAFT.md).
        Checks: 70 prediction CSVs byte-identical; registrations and DECISIONS changed by appends only; no e-mail addresses, session
        links or scratch paths in changed files.
        Round 6 is not released (paused). Next: the assembled-release review (results/PROMPT_review_v1.16_assembled.txt), then the
        author's go to publish.
163. 2026-10-23 13:47 UTC — Assembled-release review of v1.16 (results/REVIEW_v1.16_assembled.md): "publish after listed
    fixes". The author's go (2026-10-23) covers A1-A6, with A3 as the informational cross-reference.
    CLARIFICATION to item 162: its statement "no scratch paths in changed files" was wrong. The two copied round-5 reviews contained 9
    local temporary paths each, the public DECISIONS item 155 one, and the release-notes attribution an e-mail address (review A1).
    Fixes:
    - public review copies with paths redacted and labelled;
    - scripts/make_public_decisions.py redacts temporary paths after the already-published prefix (items 1-130 stay byte-identical,
      including the inherited published paths in items 86 and 128, disclosed here);
    - plain-text attribution in the release notes.
    A2: TIC 61310956's fold used S46 INSTEAD OF S22 (S45 and S72 common). Seven runs included additional sectors; the eighth was a
    substitution. Wording corrected in README, its note, the release notes, the dataset notice and the assembly script.
    A5: "70 prediction CSVs" should read "all 68 prediction CSVs unchanged; the two other registration-area CSVs also unchanged".
    A4, A6: the historical pixel counts and the round-6 scope sentence are labelled.
164. 2026-10-23 13:48 UTC — v1.16 fixes A1-A6 applied locally (scripts/fix_v1_16_review.py; assembly templates patched).
    Checks:
    - privacy scan clean, except the round-5 prompts' "do not read ~/.zenodo_token" instruction (a file name, not a credential);
    - registrations and DECISIONS append-only (prefix byte-identical to HEAD);
    - 68 prediction CSVs + 2 other registration-area CSVs unchanged;
    - manifest 40 rows, all hashes correct.
    Re-check prompt: results/PROMPT_recheck_v1.16_assembled.txt. Nothing is published.
165. 2026-10-23 23:26 UTC — v1.16 PUBLISHED. The re-check (results/REVIEW_v1.16_assembled_recheck.md) said "publish as
    assembled". The author's go covers the exact reviewed files, not a rebuild.
    - Before commit: MANIFEST_v1.16.md 57ce05fb..., RELEASE_NOTES_v1.16.md fd8b90ab... and ZENODO_NOTICES_v1.16_DRAFT.md afb9d847... match
      the review hashes; all 40 manifest hashes pass; HEAD was the reviewed base 9a17efc.
    - GitHub: commit cf556794 (41 files, no session link, Co-Authored-By trailer), tag v1.16, release with the reviewed notes.
      Archived automatically as Zenodo 10.5281/zenodo.23606533.
    - Dataset notice (informational cross-reference, reviewed text with the release link filled in) prepended to 23535544, 23512928
      and 23462438. Each deposited ZIP's md5 equals the local copy the reviewer inspected (fbf0fe5d / 665d8021 / 4d3a8086). Each
      description grew by exactly the notice; verified on the public API. No preprint notice.
    Non-blocking notes from the re-check, recorded:
    - N1: the local rebuild scripts (assemble_v1_16.py + fix_v1_16_review.py) are inconsistent with each other. They must not be used
      to rebuild v1.16; the published bytes are the record.
    - N2: item 163's "9 local temporary paths each" counts affected lines. There were 11 and 13 occurrences, as the public-copy labels
      state.
    The Zenodo token of 2026-10-18 was used again and is still not revoked.
166. 2026-10-24 00:17 UTC — Author's go (2026-10-23) to lock scoring configs for the frozen tests in S107-S121. This is
    BEFORE any of these sectors' photometry is examined; the round-4 pattern applies. The author's "yes" adopts, for these 14 objects,
    the primary-sector rule of item 120(2): the first listed sector with a released QLP v01 light curve is the test of record and is
    never replaced; later sectors are separate tests.
    Facts established first (metadata and own files only):
    - Test sectors come from rows of the latest prediction CSV whose status starts with "prediction". Both evaluators score only
      those rows (prereg_conformance.py:212-213, prereg_test.py:23). Retrodiction-only sectors get no config: S108 for 24526743,
      53825235 and 160330868.
    - 26 configs:
      - 24526743 S107;
      - 160330868 S107, S109;
      - 196514928 S109-S112;
      - 53825235 v3 S109-S110;
      - 19119739 S111-S112;
      - 159033763 S111;
      - 283913390 S111;
      - 333661705 S111-S114;
      - 162304222 v4 S111-S114;
      - 258006047 S114; 333735955 S114; 467959906 S114;
      - 203381983 S115;
      - 366047768 S121.
      These match the monitoring agent's table.
    - Product: none of the stars is on the 2-min list of its test sector where a list exists: S107 manifest (local); S109 and S110
      target lists fetched (catalogs/target_lists/all_targets_S109_v1.csv sha 02319a02..., S110 8706361c...). S111+ lists are not yet
      published. QLP SAP_FLUX is therefore locked for all 26. If a star later appears on a 2-min list, QLP stays the product of
      record and SPOC is reported as a secondary readout only.
    - Reference values:
      - 9 registrations carry the frozen reference-values line;
      - 5 round-2 registrations (258006047, 333735955, 467959906, 203381983, 366047768) predate it. For them, the generator rule is
        applied as a dated amendment (S106 precedent, 70441745): report.json sap_depth, and the BLS duration_h because no shape-fit
        T14_h exists.
    - Exposure (filename-only inventory of data/, results/round6_s0/exposure_inventory_tests14.json): local files for these stars
      reach S104 at most; none from S105 or later.
    - Data status: S107 (and S108-S109) are already observed. Public products exist for S107 (FFIs; SPOC 2-min LCs of other stars).
      The authors attest that no target-sector photometry of these stars has been examined. Those tests are held-out checks of
      already-observed data (ERRATUM_S106 class), not prospective predictions. S110+ are future or in progress at the lock.
    - Clock priors: 12 exist. New ones for 203381983 (controls S91, S64; c0 +0.032 min) and 366047768 (S83, S82; +0.033 min),
      made by qlp_clock_v2.py from in-sample controls (56-98, excluding 74-79); neither star has an S99+ sector.
    Next: generator (refuse-on-exists), lock file, a validator taking the lock as an argument, tests on in-sample files only, dated
    scoring amendments in the 14 registrations, then external review.
167. 2026-10-24 00:22 UTC — S107-S121 configs LOCKED (scripts/make_conformance_configs_s107_s121.py; refuse-on-exists).
    - 26 configs in configs/conformance/; lock configs/conformance/LOCK_2026-10-23_S107_S121.json (SHA-256 a8731dfcb4a482f6...).
      ROUND4_LOCK.json and the S106 configs are untouched.
    - Primary sectors (tests of record):
      - 24526743 S107; 160330868 S107; 196514928 S109; 53825235 S109;
      - 19119739, 159033763, 283913390, 333661705, 162304222 S111;
      - 258006047, 333735955, 467959906 S114;
      - 203381983 S115; 366047768 S121.
    - Generator-rule reference values (dated amendment): 258006047 1075 ppm / 2.7 h; 333735955 906 / 1.8; 467959906 289 / 1.65;
      203381983 1616 / 1.35; 366047768 322 / 3.0 (report.json sap_depth; BLS duration_h).
    Tests: scripts/test_locked_configs.py (generalised from test_round4_configs.py, which is unchanged) gives 655/655 on the new lock
    (logs/test_locked_configs_S107_S121_20261023.log) and 200/200 on ROUND4_LOCK.json, identical to its published suite. Only
    in-sample files (<= S105) and synthetic records were used.
    Dated scoring amendments were appended to the 14 registrations (latest version of each). They give the configs and hashes, the
    product, clock gate, primary rule, reference values and data status; S109 is worded as "being observed".
    Sync: v1.16 had appended its notes directly to the public copies. The local copies of 151767028, 343298093, 188664994, 253931796
    and 91617711 were updated to the public bytes, and 160330868 was rebuilt as public + amendment. All local registrations now
    extend their public copies.
    Next: external review of the lock (results/PROMPT_review_S107_S121_configs.txt); publication in the next release on the author's go.
168. 2026-10-24 01:09 UTC — Configs review (results/REVIEW_S107_S121_configs.md): "lock sound after the listed changes".
    v1.17 publication is held until the corrections are re-checked (author). Fixes:
    - S1 (CLARIFICATION to item 166): the explicit primary sector named in each locked config is the test of record, irrespective of
      release order or whether a QLP v01 product is eventually available. If it is unavailable, that status is recorded and no later
      sector is promoted. The phrase "first listed sector with a released QLP v01 light curve" in item 166 does not authorize
      replacement. The 14 primary flags are unchanged.
    - Precision on item 166's data status: S107 was already observed; S109 was still being observed at the lock (2026-10-24 00:18 UTC;
      partly public via TESScut through S109 orbit 1a); S110 had not started. The registrations already said so. The lock's UTC time is
      2026-10-24 00:18:34; "2026-10-23" in the amendment titles is the author's local date.
    - S2: advance statement appended to TIC 160330868 v2 (the reviewer's text). S107 primary is expected INSUFFICIENT (both events in the
      edge trims); S109 has a single prediction-status event. No change of primary, no pooling, no promotion of the retrodiction.
    - S3: scripts/s0_exposure_inventory.py also recognizes data/lk_cache/clockcheck/<TIC>/. Inventory: 122 paths (34 previously
      unrecognized clock cutouts), still nothing after S104. The v1 snapshot is kept (*_snapshot_v1.*). It is described as recognized
      filename evidence, not proof of non-examination; the authors' attestation stands.
    - S4: provenance caveats for the public bundle: TIC 162304222's prior is the +0.033-min fallback (no clean control); TIC
      366047768's S83 control samples include outliers (+0.148, -0.111, -0.355 min) beside a clean group. The locked median (+0.03265
      min) is kept.
    - S5: scripts/test_locked_configs.py now uses an artificial byte fixture instead of a real QLP file. 655/655 (new lock,
      logs/test_locked_configs_S107_S121_20261023b.log) and 200/200 (round-4 lock). This does not cover valid FITS, timing alignment or
      scoring.
169. 2026-10-24 01:10 UTC — v1.17 assembled locally (scripts/assemble_v1_17.py; single pass, final text emitted directly;
    refuses to run twice). Content:
    - conformance_s107_s121/: 26 configs + lock, generator, generalized tests with the artificial fixture, inventory script, test log,
      README with the S1 rule, the 160330868 expectation, reference-value provenance, data status, S4 prior caveats and S5 test limits;
    - the 14 amended registrations;
    - the two new clock priors in preregistration/qlp_clock_v2/; the other 12 are already published byte-identical to the lock;
    - reviews_s107_s121/ (review copy with path-only redactions; prompt);
    - README block; CITATION 1.17; DECISIONS regenerated; MANIFEST_v1.17.md.
    Not published: a re-check of the corrections comes first (author: hold v1.17 until checked).
170. 2026-10-24 03:56 UTC — v1.17 PUBLISHED after the re-check (results/REVIEW_S107_S121_v1.17_recheck.md: "publish as
    assembled") and the author's go for the reviewed files.
    - Before commit: anchors matched (MANIFEST_v1.17.md 299b4f93..., lock a8731dfc..., RELEASE_NOTES_v1.17.md 302bd623...); 53 manifest
      hashes passed; base cf556794.
    - Published: commit 50377874 (no session link; Co-Authored-By trailer); tag and GitHub release v1.17; Zenodo 10.5281/zenodo.23609152.
    The S107-S121 lock now has a public timestamp before any of those sectors' QLP data were released.
    ENVIRONMENT PROBLEM found while fetching the DOI: Homebrew python@3.12 is no longer installed (system python3 is 3.15.0). The
    project venv .venv points to the missing /opt/homebrew/opt/python@3.12 interpreter (pyvenv.cfg records 3.12.9, the version the venv was created with; Homebrew had since upgraded it in place to 3.12.15). .venv_tri (Anaconda) is unaffected. Every project
    script, including the locked S106 scoring, cannot run until Python 3.12 is restored. The reviewer saw the same thing. No project
    file is affected.
171. 2026-10-24 04:16 UTC — Environment restored (author's go while away). Command: HOMEBREW_NO_AUTO_UPDATE=1
    HOMEBREW_NO_INSTALL_CLEANUP=1 brew install python@3.12, so no other formula was upgraded or cleaned. .venv runs again: Python
    3.12.15.
    - Packages: all 79 installed distributions equal results/conformance_v21/requirements_venv_locked.txt (importlib.metadata, as the
      record was made); 0 differences.
    - Interpreter: patch level 3.12.15 against the record's 3.12.9. The record was taken 2026-10-20; Homebrew had upgraded the venv's
      interpreter in place to 3.12.15 before 2026-10-21 (earlier tracebacks show 3.12.15). The rounds-5/6 and lock work ran on
      3.12.15. To be reported with the S106 scoring as a disclosed environment difference.
    - Checks: test_s0_ids 6/6; test_locked_configs on ROUND4_LOCK 200/200.
172. 2026-10-24 14:12 UTC — Author's decisions (2026-10-24), before any of these sectors' data are examined:
    (a) TIC 317134140 (S108-S110). It is on the 2-min target lists of S108, S109 and S110 (catalogs/target_lists/all_targets_S10{8,9}
        and S110 _v1.csv). Its 2026-10-17 registration defines its own test: per-sector stacked depth at the predicted phase about
        185 +- 40 ppm; blind BLS of each sector ranks 0.5719 d near the top. It will be scored by a DEDICATED SPOC scorer that implements
        exactly that frozen test on SPOC 2-min PDCSAP_FLUX. Every operational choice ("near the top" = top 3, as in the blind tests of
        item 12; window; detrending; error model) is fixed in a locked config before any S108 data, then reviewed and published.
    (b) TIC 80387959 and 120517801 (S111-S114). Their registrations allow "QLP or SPOC". Product of record by AVAILABILITY, fixed now:
        if a SPOC 2-min light curve exists for the sector at scoring time, it is the product of record, scored with a reviewed SPOC
        procedure published before those data; otherwise QLP SAP_FLUX with the locked conformance v2.1 evaluator. The other product is
        always reported as a secondary readout. This differs from the QLP-always rule of the 14 objects locked in v1.17; each rule is
        declared before its data.
    Gap found 2026-10-24: these three objects had no locked scoring configs (my omission when choosing the 14).
173. 2026-10-24 14:15 UTC — TIC 317134140 dedicated scorer v1.0 draft (scripts/prereg_spoc_317134140.py, SHA-256 584f9bf6d87d549f...).
    Design-sector mechanics check on its four TRAINING sectors (the signal is assumed present there; not independent;
    results/conformance_317134140/insample_S*.json). Recorded BEFORE any change to the scorer:
      S6:   clause A A_CONSISTENT, 127 +- 56 ppm, 31 eligible | B_NOT_TOP3 (0.9196, 5.1278, 3.3766) -> PARTIAL
      S87:  A_INCONCLUSIVE, 139 +- 83 ppm, 32 eligible       | B_NOT_TOP3 (0.9114, 1.7238, 0.5327) -> INCONCLUSIVE
      S98:  A_CONSISTENT, 208 +- 32 ppm, 53 eligible         | B_TOP3 (0.5717, 1.1428, 6.3992)    -> PASS
      S107: A_CONSISTENT, 201 +- 56 ppm, 32 eligible         | B_NOT_TOP3 (1.4295, 0.8499, 7.1322) -> PARTIAL
    The per-sector blind-rank clause (original search_pipeline per-sector BLS, top 3 distinct peaks) has low power at about 185 ppm.
    The search method will NOT be swapped. Peaks at 6.3992 d (S98) and 7.1322 d (S107) suggest the TOI-2514.01 mask (+-1.5 x 4.047 h / 2)
    leaks; widening it is a correctness fix to the registration's required mask. Any change is to be shown on these four sectors
    before/after.
174. 2026-10-24 14:15 UTC — TIC 317134140 scorer v1.1 (SHA-256 4c53a94be32f978a...): TOI-2514.01 mask widened from 1.5x to 2.5x of its half-duration;
    cadences removed are recorded. Four training sectors before (v1.0) -> after (v1.1):
      S6   PARTIAL -> PARTIAL       (127 +- 56 -> 118 +- 55 ppm; top 3 unchanged 0.9196, 5.1278, 3.3766)
      S87  INCONCLUSIVE -> INCONCLUSIVE (139 +- 83 -> 140 +- 86; 0.9114, 1.7238, 0.5327 -> 0.9114, 1.7238, 1.6652)
      S98  PASS -> PASS             (208 +- 32 -> 212 +- 34; 0.5717, 1.1428, 6.3992 -> 0.5717, 1.1434, 6.3992)
      S107 PARTIAL -> PARTIAL       (201 +- 56 -> 188 +- 56; 1.4295, 0.8499, 7.1322 -> 0.8583, 7.1322, 10.4333)
    The 6.3992-d and 7.1322-d peaks survive the wider mask, so they are not mask leakage (my hypothesis in item 173 is not supported).
    No outcome changed. The 2.5x mask is kept as declared. The search method and the clause definitions are unchanged.
    Pre-declared secondary readout (never the outcome): pooled S108-S110 depth = inverse-variance weighted mean of the per-sector
    clause-A depths, with its 95 % interval compared with [145, 225] ppm.
175. 2026-10-24 14:26 UTC — GAP3 locks (DECISIONS 172), before any test-sector data of these three stars. Not yet reviewed or published.
    (1) TIC 317134140: scorer v1.1 final (SHA-256 4a188827ce05ae13...; the only change since item 174 is that the
        light-curve hash is recorded first, so early refusals stay bindable; the four training outputs are re-run and identical).
        Eligibility check (advisor fix 2): ineligible training events are mostly ones with no in-transit data (gaps, edge trim, TOI
        mask: S6 5, S87 9, S98 33, S107 9). Only 2/1/7/4 per sector fail partial coverage or the out-of-transit count. The rule is kept.
        Configs 317134140_spoc_S108/S109/S110.json; each sector is scored separately, with no primary and no pooling. The pooled depth
        is a secondary readout only. Dated advance expectation and scoring amendment appended to results/vet/317134140/PREREGISTRATION.md.
    (2) TIC 80387959 (S111-S114) and 120517801 (S111-S113): two configs per sector, QLP (v2.1 rc4 + clock gate) and SPOC
        (scripts/prereg_conformance_spoc.py = conformance-v2.1-spoc1, SHA-256 c7e1b4cd43bac063...). It is v2.1 rc4 with only
        a SPOC product branch: file name, ORIGIN NASA/Ames, PDCSAP_FLUX, no QLP clock gate. The diff against v2.1 is in
        results/conformance_317134140/prereg_conformance_v2.1_to_spoc1.diff. The product of record is chosen by availability
        (item 172). S111 is the primary for both. Reference values use the generator rule (726 ppm / 2.2 h; 830 ppm / 2.2 h). Dated
        amendments are appended to both PREREGISTRATION_v2.md files.
    (3) Locks: configs/conformance/LOCK_2026-10-24_GAP3_QLP.json (1df553d7482cfece...; 7 configs; validate_round4_inputs.py)
        and LOCK_2026-10-24_GAP3_SPOC.json (ff565e9c08d7f126...; 10 configs; new
        scripts/validate_nonclock_inputs.py 20f73edbb43ae85f...). Generator: scripts/make_conformance_configs_gap3.py.
    (4) Tests: test_locked_configs.py on the QLP lock 182/182 (logs/test_locked_configs_GAP3_QLP_20261024.log); new
        scripts/test_spoc_configs.py 176/176 on artificial SPOC-format fixtures (logs/test_spoc_configs_GAP3_20261024.log). On the
        fixtures, 317134140's injected 185 ppm gives A_CONSISTENT in all three sectors and no signal gives FAIL.
        The first SPOC run had 7 failures. The test wrongly expected the v2.1-derived evaluator to refuse an existing output path;
        published v2.1 does not and relies on the result-stage binding. The check was restricted to the scorer.
    Next: external review, then the author's go, then v1.18 before SPOC S108 data appear.
176. 2026-10-24 14:38 UTC — TIC 317134140 scorer v1.2 (SHA-256 2e011c13aaa3ef69...) and the GAP3 locks regenerated. Not yet reviewed or published.
    (1) The S98 6.399-d peak. The TOI-2514.01 dip sits at its ephemeris phase within +-2 h in S6, S98 and S107 (detrended, unmasked
        profile), so the ephemeris and mask cover the TOI. The 6.3992-d BLS event (5 events, 2 h, 535 ppm) lies 58.8 h from the TOI
        phase: it is not the TOI and not mask leakage. It is unexplained, in-sample only, and no claim is made. It is noted in the
        advance expectation as an example of an unrelated peak that can occupy a clause-B slot.
    (2) Fidelity fix. The registration's own preparation (public scripts/blind_seasons_317134140.py:12, final_ephemeris_317134140.py:20)
        removes TOI-2514.01 cadences BEFORE detrending: trim_edges(t) & ~wotan.transit_mask(duration = 1.5 x 4.047 h), i.e. +-3.03 h.
        v1.0/v1.1 detrended first. v1.2 mirrors the original order and width exactly; the candidate is not masked, so the search stays
        blind. The 2.5x widening of item 174 is dropped: its motivation was disproven and it was not in the original.
        Training sectors, v1.0 -> v1.1 -> v1.2:
          S6 PARTIAL (127+-56 -> 118+-55 -> 127+-57), S87 INCONCLUSIVE (139+-83 -> 140+-86 -> 139+-81),
          S98 PASS (208+-32 -> 212+-34 -> 210+-32), S107 PARTIAL (201+-56 -> 188+-56 -> 199+-56). No outcome changed in any version.
          v1.2 top 3: S6 0.9196/5.1278/3.3766; S87 0.9114/1.7238/0.9347; S98 0.5717/1.1434/6.3992; S107 1.4295/0.8499/0.9891.
    (3) Bias check on artificial fixtures (2000 ppm white noise, 185 ppm injected, 8 seeds per sector): mean recovered depth
        190/188/182 ppm (S108/S109/S110), within 0.3 standard errors of 185. The quoted random-phase sigma (62-65 ppm) is slightly
        above the seed scatter (47-61 ppm). There is no bias. The single S108 fixture at 344 ppm (+2.5 sigma) is noise.
    (4) Availability rule tightened (advisor), now in every 80387959/120517801 config. The designation is made once per sector, at
        the first scoring attempt, from a saved MAST product-list query (timestamp + SHA-256) made before any light curve is opened.
        SPOC means a 2-min '*-s_lc.fits' (not TESS-SPOC FFI, not 20-s fast-lc). A later delivery of the other product is secondary only.
        My addition, to be confirmed by the author: if the star is on the sector's 2-min target list, no scoring attempt is made
        before the SPOC delivery or 120 days after the sector ends, whichever comes first. 317134140: no SPOC 2-min delivery within
        120 days -> the sector is recorded as UNAVAILABLE, with no substitute product.
    (5) The v1.1 configs and locks (never published) were moved to configs/conformance/superseded_gap3_v1.1_2026-10-24/ and their test
        logs to logs/superseded/. New locks: LOCK_2026-10-24_GAP3_QLP.json 2d2763d07f15342d...,
        LOCK_2026-10-24_GAP3_SPOC.json eb555d349c156b72....
        Tests: 182/182 (logs/test_locked_configs_GAP3_QLP_20261024b.log) and 176/176 (logs/test_spoc_configs_GAP3_20261024b.log).
        Today's unpublished amendment drafts were removed (the remaining text is byte-identical to the public copies) and re-appended
        with the v1.2 hashes.
177. 2026-10-24 14:44 UTC — Provenance before review (advisor). The 317134140 scorer now records version "1.2" and software versions (python,
    numpy, scipy, astropy, wotan via package metadata) in every output, like the v2.1 evaluator. The docstring and configs now state
    that every predicted row is a candidate event, the in_science_orbit column is not used, and eligibility is decided only by data
    coverage. No logic change: the four training outputs are identical. Scorer SHA-256 acfd7d34bb284485...
    Regenerated (unpublished v1.2a configs/locks archived in configs/conformance/superseded_gap3_v1.2a_2026-10-24/): LOCK_GAP3_QLP
    4578b11c4d046495..., LOCK_GAP3_SPOC d800792e49e9a301.... Tests 182/182 and 176/176
    (logs/*GAP3*20261024c.log). The amendments are written by scripts/amend_gap3_registrations.py, which resets each file to its
    public copy (refusing on any difference) and re-appends; it must not be run once these paragraphs are published.
    v1.18 assembly note: the superseded_gap3_* directories are not live configs. Bundle them only under a "superseded" label, or
    exclude them and cite DECISIONS 176(5)/177.
178. 2026-10-24 21:42 UTC — External review results/REVIEW_GAP3_configs.md: "locks sound after the listed changes; not ready to publish", with
    G1-G5 open after a re-check. Author's decisions (question tool, 2026-10-24):
    (a) G3, the product of record for 80387959 / 120517801: TARGET LIST AT SECTOR END. On each sector's end date, the sector's
        published 2-min target lists, including DDT lists, are saved with hashes. If the TIC is listed, SPOC is the product of record;
        otherwise QLP. If SPOC was designated but no SPOC 2-min light curve is delivered within 120 days of sector end, QLP becomes the
        product of record, decided on that date without opening any light curve. If no product exists within 365 days, the sector is
        UNAVAILABLE. This replaces the availability-at-first-attempt wording of items 172 and 176(4); the 120-day wait clause of
        176(4) is superseded.
    (b) Release split: v1.18 = the corrected TIC 317134140 package only, after a re-check and the author's go. The S111 material
        follows as v1.19.
179. 2026-10-24 21:50 UTC — Review G1-G5 addressed for TIC 317134140 (v1.18 package); the S111 material waits for v1.19 (item 178(b)).
    Scorer v1.3 (SHA-256 cd21f1fc10ff4315...). The clauses, thresholds, mask and search are UNCHANGED; the four training outcomes and
    depths are identical to v1.2 (results/conformance_317134140/insample_v1.3_S*.json, at the locked SHA).
    G1 (input validation): full time-header checks (TIMESYS TDB, TIMEREF SOLARSYSTEM, TIMEUNIT d, BJDREFI 2457000, BJDREFF absent or
        0); TICID/SECTOR parse errors, missing columns and unreadable files -> INVALID_INPUT; non-increasing or duplicate times ->
        INVALID_INPUT; usable = QUALITY 0, finite, error > 0. INSUFFICIENT when fewer than 10 cadences remain at any preprocessing step,
        when there are fewer than 10 eligible events or fewer than 100 usable random shifts, or when sigma is not finite and > 0. BLS
        is not run on INSUFFICIENT. The output now also records helper hashes and the top-3 epochs.
    G2 (release of record): new scripts/spoc_selection.py (c6685372fd8095ba...).
        - 'select' is metadata-only. It saves a MAST product list, its hash and the UTC time; the status is SELECTED only with exactly
          one SPOC 2-min s_lc.fits, otherwise AMBIGUOUS or NONE.
        - 'acquire' downloads exactly the selected dataURI and records its hash.
        - validate_nonclock_inputs.py (1933d8385acc8628...) gains a 'selection' stage. The 'result' stage
          requires both records: a MAST-query selection made after the lock; an acquisition of exactly that record and that file,
          made later; and the output from that file.
        - Live check on the in-sample S107 product: one candidate, and the download is byte-identical to the training file
          (results/conformance_317134140/selection_demo_S107/).
        - Limitation, declared: MAST lists only the current version, so a reprocessing that replaced the first delivery before our
          first check is undetectable. DATA_REL and the pipeline field are disclosed.
    G3: decided by the author (item 178(a)); it applies to the S111 material (v1.19).
    G4: the ordered outcome mapping is now written identically in the scorer, configs and registration. A complete truth-table test
        covers A_LOW+B_TOP3 -> FAIL and A_HIGH+B_TOP3 -> PARTIAL.
    G5: the scorer is now described as a dated operationalization of the qualitative frozen test, with its post-freeze numbers
        listed. Clause A is described as compatibility plus positive-depth evidence; 1.96 is nominal, with no established coverage.
        The registration text states that PARTIAL/INCONCLUSIVE are not confirmations and that FAIL is adverse evidence, not proof of
        absence. The preprocessing differences from prep() are listed: no candidate mask, PDCSAP errors, MAD over all retained points.
    CORRECTIONS (append-only):
        - Item 176(3) said "There is no bias". Read instead: "No bias was detected in this small idealized white-noise fixture check;
          it does not establish unbiased real-data depths or calibrated false-FAIL/PASS rates." Script and seed-level outputs are now
          scripts/fixture_bias_check_317134140.py and results/conformance_317134140/fixture_bias_check_v1.3.json (same means:
          189.5/187.9/181.8 ppm).
        - Item 177 said "the four training outputs are identical" at the final SHA. They were run at ce29f0fe; only S98 was re-run at
          acfd7d34. The SHA history is indexed in results/conformance_317134140/README.md.
    Lock configs/conformance/LOCK_2026-10-24_317134140.json (5dc86db2830fd672...; generator
    scripts/make_configs_317134140.py; UNAVAILABLE deadlines 2027-02-01 / 02-28 / 03-26). Tests scripts/test_317134140_lock.py:
    151/151 (logs/test_317134140_lock_20261024.log; validator refusal reasons spot-checked).
    Superseded and never published: all GAP3 v1.2a configs and locks, in configs/conformance/superseded_gap3_v1.2b_2026-10-24/.
    make_conformance_configs_gap3.py and amend_gap3_registrations.py are marked superseded and refuse to run. The 80387959 and
    120517801 registrations are reset to their public bytes until v1.19. Registration amendment: scripts/amend_317134140_registration.py.
180. 2026-10-24 21:51 UTC — The reviewed v1.2 scorer bytes were reconstructed for diffing. The copy is
    results/conformance_317134140/superseded_scorers/prereg_spoc_317134140_v1.2.py, and its SHA-256 equals the reviewed acfd7d34....
    Re-check prompt: results/PROMPT_recheck_317134140_v1.3.txt -> results/RECHECK_317134140_v1.3.md.
181. 2026-10-24 22:24 UTC — Re-check results/RECHECK_317134140_v1.3.md: "publish after listed changes" (R1-R4). Fixes:
    R1: scripts/spoc_selection.py (ed019dfe23ec461d...) has a single derive() of candidates/status/selected from the saved MAST rows. SELECTED
        needs exactly one candidate, a 'mast:' dataURI and its observation row; otherwise NONE, AMBIGUOUS or INCOMPLETE. The validator
        (f3bca6924c16216c...) recomputes the response hash from the saved rows and re-derives the summary, refusing any
        difference. The reviewer's cases are now tests: deleted rows with the old or a recomputed hash, two rows under a one-candidate
        summary, a missing dataURI. The saved S107 demo record re-derives identically.
    R2: timestamps are parsed strictly as UTC (malformed -> refused). Each config stores the exact cutoff, sector end + 120 days,
        inclusive: S108 2027-02-01T20:30:00Z, S109 2027-02-28T18:55:00Z, S110 2027-03-26T04:15:00Z, matching the reviewer's table.
        - A SELECTED record made at or before the cutoff permits scoring at any later time.
        - If no SELECTED record exists by the cutoff, the sector is UNAVAILABLE; a later listing is secondary only.
        - The validator refuses a first SELECTED record after the cutoff.
        - Checks are made at least weekly from sector end until SELECTED, plus a final check in the 24 h before the cutoff; all
          records, including NONE, are kept.
        - Tests: exact-cutoff binds, cutoff + 1 microsecond refused, timely selection with acquisition in 2028 binds, malformed
          query and download times refused.
    R3 CORRECTION to item 179 ("the clauses, thresholds, mask and search are UNCHANGED"), read instead: "The depth-compatibility
        boundaries, TOI mask and BLS search are unchanged. v1.3 tightens input/noise eligibility: at least 100 usable random shifts
        instead of 11, positive errors, and a strictly positive finite sigma. These guards did not change the four saved training
        outcomes." The training index (results/conformance_317134140/README.md) says the same.
    R4 CORRECTION to item 179's "sigma not finite and > 0", read: "sigma is nonfinite or <= 0". Fixed in the scorer docstring,
        generator, configs and registration. The release of record is described as "the eligible version listed at the first
        recorded check; an earlier replaced delivery cannot be excluded".
    Scorer docstring-only change: SHA-256 f3f55c0d74733f8a...; the training outputs are re-run at this SHA and identical
        (insample_v1.3b_S*.json).
    The first v1.3 lock and configs (never published) are archived in configs/conformance/superseded_317134140_v1.3a_2026-10-24/. New lock
        LOCK_2026-10-24_317134140.json 6ef9583863141fb5.... Tests: 178/178 (logs/test_317134140_lock_20261024b.log;
        no local paths); refusal reasons spot-checked. Registration amendment regenerated; the public prefix is intact.
182. 2026-10-24 23:41 UTC — Second re-check results/RECHECK2_317134140_v1.3b.md: "publish after listed changes" (two small items). Fixes:
    (1) spoc_selection.derive() (600e9504a811ac14...): a product-observation association needs a VALID obs_id (non-empty string, no
        surrounding whitespace, not None/null/nan/--/n/a) on the product and exactly one observation row with the same valid id;
        otherwise INCOMPLETE. Tests: absent, null, empty, whitespace, padded and 'None' ids on both rows, with the hash and summary
        regenerated -> INCOMPLETE and refused. The saved S107 demo record still re-derives identically.
    (2) Monitoring is now PROSPECTIVE (new config field monitoring_rule, repeated in the registration). It starts at the later of the
        lock's effective time and the sector end. Checks are weekly until the first SELECTED record, plus a final check within 24 h
        before the cutoff; every check is retained; the first eligible selected release is never replaced. It is periodic, not
        continuous monitoring. S108 ended before the obligation: no selection record for it was made before this lock, and the
        schedule is not claimed for that period. UNAVAILABLE means no SELECTED record by the cutoff, not that no archive product
        ever existed.
    (3) The training-index label for fixture_bias_check_v1.3.json now names its actual SHA, cd21f1fc, whose executable logic is
        identical to the current f3f55c0d (passing note).
    Scorer and validator are unchanged. The previous lock is archived in configs/conformance/superseded_317134140_v1.3b_2026-10-24/.
    New lock LOCK_2026-10-24_317134140.json 58df364513d9d2bd.... Tests 196/196
    (logs/test_317134140_lock_20261024c.log). Registration amendment regenerated; the public prefix is intact; the S111 registrations
    are still at their public bytes.
183. 2026-10-24 23:54 UTC — Third check results/RECHECK3_317134140.md: "publish as v1.18" (317134140 package only). v1.18 ASSEMBLED
    LOCALLY by scripts/assemble_v1_18.py (single pass; refuses to run twice).
    - The reviewed bytes are asserted: lock 58df3645..., scorer f3f55c0d..., validator f3bca692..., selector 600e9504...;
      tsearch.py, search_pipeline.py and blind_seasons_317134140.py are byte-identical to the published copies.
    - Content: scoring_317134140_s108_s110/ (configs + lock, 7 scripts, test log, design-sector outputs with the training index and the
      byte-exact v1.2 scorer, the S107 selection demo, README); the amended 317134140 registration; reviews_317134140/ (review + 3
      re-checks with path-only redactions, 4 prompts); README block; CITATION 1.18; public DECISIONS through item 182; MANIFEST_v1.18.md
      (59 files, all hashes verified).
    - Excluded and checked: S111 material, the SPOC evaluator variant, superseded drafts.
    - The 68 prediction CSVs and both S111 registrations are unchanged. No session link, job path or address appears in any changed
      file.
    - Release notes: zenodo_upload/RELEASE_NOTES_v1.18.md. Nothing is committed, pushed or uploaded; this waits for the author's go
      on the assembled bytes.
184. 2026-10-25 00:04 UTC — v1.18 PUBLISHED with the author's go for the assembled bytes (question tool: "Publish now as assembled").
    - Before commit: anchors matched (MANIFEST_v1.18.md aad32fc7..., RELEASE_NOTES_v1.18.md 300a41f2...); 59 manifest hashes passed;
      base 5037787.
    - Published: commit 1f81a4b2 (Co-Authored-By trailer, no session link); tag and GitHub release v1.18; Zenodo 10.5281/zenodo.23629288
      (GitHub integration, created 2026-10-24T23:57:36Z). The 317134140 S108-S110 lock now has a public timestamp.
    - Monitoring obligation started (monitoring_rule). First S108 metadata-only check at 2026-10-25T00:04:12Z: status NONE (0
      observations, 0 products), retained in results/selection_records/317134140/S108/. Next checks are due at least weekly. S109 checks
      start at its sector end (2026-10-31 18:55 UTC) and S110 checks at 2026-11-26 04:15 UTC. Acquisition and scoring need the author's
      go each time.
185. 2026-10-25 02:20 UTC — Author asked for (1) a real-noise calibration of the locked 317134140 scorer and (2) an interpretation plan
    for the S108-S110 outcomes. The INTERPRETATION RULE is fixed HERE, BEFORE ANY CALIBRATION TRIAL IS RUN (no calibration code
    exists at this time). Nothing in the v1.18 lock changes, whatever the calibration shows; low power is reported as low power.
    (a) Hypotheses. H1: a periodic ~185 ppm, 1.5-h dip at the frozen ephemeris is present in the test sector. H0: no such dip; only
        this star's noise. H1 is satisfied equally by a planet and by a blended eclipsing binary. The plan concerns PERSISTENCE of
        the signal, not its origin, and no outcome yields "validated" or "confirmed planet".
    (b) Calibration that feeds the table, declared before it is run:
        - Data: the training sectors with the real signal divided out using the registration's transit shape.
        - H1 trials inject that shape at random periods P' in [0.53, 0.70] d (excluding |P'/P - 1| < 2 %, the P/2 and 2P aliases
          and the TOI-2514.01 harmonics) and random phases. Depth is defined as clause A measures it: the noiseless model's mean
          in-transit depth over +-0.75 h against the out-of-transit median equals 185 ppm. a/R* is scaled with P' to hold
          T14 = 1.5 h.
        - Scoring uses the locked v1.3 functions with the period constant set to P'.
        - H0 trials are the same cleaned data with no injection, scored at random P' and phases.
        - Trials: N >= 100 H1 trials per sector at 185 ppm (plus 50 each at 130 and 240 ppm, sensitivity only); N >= 2000 H0
          trials per sector.
        - Harness control: P' = P at the frozen phase on unsubtracted data must reproduce insample_v1.3b_S*.json field for field,
          or the calibration is not used.
    (c) Per-sector likelihood ratio for each outcome label L: LR(L) = P(L|H1) / P(L|H0), each estimated as (k + 1/2) / (N + 1).
        The S108-S110 table pools the three single-sector training sectors (S6, S87, S107) at 185 ppm. S98 is two sectors long and is
        reported separately, not used, because S108-S110 are single ~27-d sectors.
    (d) Combination: the product of the per-sector LRs over S108, S109 and S110, treated as independent. INSUFFICIENT, UNAVAILABLE and
        INVALID_INPUT contribute LR 1.
    (e) Verbal conclusion on the combined LR:
        - > 10: strong evidence that the signal persists;
        - 3 to 10: moderate evidence that it persists;
        - 1/3 to 3: inconclusive;
        - 1/10 to 1/3: moderate evidence against persistence;
        - < 1/10: strong evidence against persistence.
        Boundaries belong to the less extreme category.
    (f) The per-sector frozen outcomes remain the outcomes of record. The combined LR and its verbal conclusion are the declared
        interpretation. The pooled depth stays a secondary readout and plays no part in it. The trials share one noise realization
        per sector, so binomial uncertainties understate the true uncertainty; this is stated with the table.
    (g) Publication needs the author's go: a small release (calibration, plan and its review), intended before any S108 data.
186. 2026-10-25 02:31 UTC — Calibration run and interpretation plan written (rule DECISIONS 185, logged before any trial).
    - Harness scripts/calibrate_317134140_scorer.py (63738417451a42d2...). It imports the locked v1.3 functions
      (SHA asserted) and sets only the period constant per trial. All four controls (P' = P, frozen phase, unmodified file) reproduce
      insample_v1.3b field for field.
    - Real signal divided out with the registration shape (180.4 ppm by the clause-A measure). Residual at the true ephemeris: S6
      -47 +- 62, S87 -38 +- 86, S98 +31 +- 25, S107 +20 +- 50 ppm.
    - Output results/conformance_317134140/calibration_v1.3.json (d2c5b2ec162d9509...): 400 H1 trials at 185 ppm, 200 each at 130 and
      240 ppm, 8000 H0 trials; log logs/calibrate_317134140_20261025.log; runtime about 9 min.
    - Pooled table (S6 + S87 + S107, 185 ppm):
        H1 (300 trials): PASS 93, PARTIAL 175, INCONCLUSIVE 30, FAIL 2.
        H0 (6000 trials): PASS 0, PARTIAL 107, INCONCLUSIVE 846, FAIL 5047.
        Per-sector LR: PASS 3.73e3 (a bound: zero H0 counts), PARTIAL 32.5, INCONCLUSIVE 0.718, FAIL 0.00987.
        Of the 35 order-free combinations, 21 give strong support, 7 strong evidence against, 5 inconclusive and 2 moderate against.
        S98 (not used): PASS 71 of 100.
    - Depth sensitivity (reported, NOT used; added AFTER the calibration was seen, as disclosure only): at 130 ppm, H1 gives PASS 10,
      PARTIAL 82, INCONCLUSIVE 37, FAIL 21 of 150, so LR(FAIL) = 0.169. Nine of the 35 combinations would change category, all with a
      FAIL or several INCONCLUSIVE. The declared rule is NOT changed. Whether to adopt a depth-robust rule before S108 data is an author
      decision.
    - Table: scripts/interpret_317134140_table.py -> results/conformance_317134140/interpretation_table_v1.3.json / .md
      (db092d38d9955345...).
    - Registration: dated interpretation plan appended by scripts/amend_317134140_plan.py, which requires the v1.18 published bytes as
      its prefix (verified).
    - Not published; it awaits review and the author's go (a small release, intended before any S108 data).
187. 2026-10-25 02:46 UTC — Review results/REVIEW_317134140_calibration_plan.md: "publish after listed changes". The author relayed it
    as "no go as written; the calibration does not justify the combined strong-evidence claims". Accepted in full.
    WITHDRAWN (dated, after seeing the calibration and its review; no test photometry examined): the formal combined interpretation
    of item 185(c)-(e), i.e. the per-sector likelihood ratios, their product and the verbal "strong / moderate evidence" scale, and
    the interpretation-table lookup built on them. Reason (review, major):
    - The H0 design cannot produce PASS. Each sector's noise-only BLS top 3 was fixed, and no allowed trial period could hit it: S6
      peaks 0.9196 / 5.2435 / 6.4131 d and S107 0.8499 / 1.1329 / 7.1361 d lie outside 0.53-0.70 d; S87's 0.5327 d lies in the
      excluded TOI/12 band. So 0 PASS in 6000 is a structural zero, not an estimate, and the pseudocount ratio 3728 is neither
      a bound nor a calibrated likelihood ratio.
    - Combining pooled plug-in rates as known probabilities for independent future sectors is also unsupported.
    The superseded table files (interpretation_table_v1.3.*) are retained as withdrawn history. The unpublished plan paragraph was
    removed from the registration (reset to the v1.18 published bytes); scripts/amend_317134140_plan.py is marked superseded.
    REPLACEMENT (descriptive only): the calibration is released as conditional injection/null DIAGNOSTICS of three selected training
    noise realizations (plus S98, separately). The frozen per-sector outcomes remain the outcomes of record. For each test-sector
    outcome we will report its conditional frequencies in these diagnostics at all three depths (130, 185 and 240 ppm). No
    quantitative combined evidential-strength conclusion is adopted from this calibration. A predictive calibration (variation between
    noise realizations, null BLS peaks able to hit) would need its own design, declared before it is run and before any test
    photometry; none is planned now.
    CORRECTIONS:
    - Duration: a/R* proportional to P' only approximately holds the duration. The injected geometric T14 was 1.554-1.584 h; 1.5 h
      is the scoring window, not the injected T14. Items 185(b) and 186 and the calibration docstring are corrected; the run is not
      relabelled. The script that ran has SHA-256 63738417...; only its docstring changes now.
    - Controls: the eleven listed scientific fields matched insample_v1.3b. This was not a complete equivalence of every output and
      validation path.
    - Chronology: the author logged the rule as fixed at 02:20 UTC (item 185). Local timestamps (calibration script created 02:21:08
      UTC, output 02:30:23 UTC) are consistent with that account; the mutable log cannot itself prove when the item was inserted.
    - Depth sensitivity of the withdrawn table, for completeness: 9 of 35 combinations change category at 130 ppm, 12 at 240 ppm;
      19 of 35 agree at all three depths.
    - INSUFFICIENT counting as LR 1 was a convention, not an established equality (moot after the withdrawal).
188. 2026-10-25 02:48 UTC — Replacement material for item 187, not yet published:
    - scripts/calibration_diagnostics_317134140.py (fb41795ecc55d4ac...) ->
      results/conformance_317134140/calibration_diagnostics_v1.3.json (fb7b9d407263cd40...) / .md: conditional frequencies only.
      The structural zero is checked explicitly: in none of S6, S87, S98, S107 can an allowed noise-only trial period reach a fixed
      BLS peak. The injected T14 is 1.554-1.584 h, matching the reviewer's independent figures.
    - The registration was reset to the v1.18 bytes, then scripts/amend_317134140_diagnostics.py appended the dated DESCRIPTIVE
      calibration note, using the reviewer's suggested central wording. The v1.18 prefix is intact.
    - The training index has a calibration section. Superseded and withdrawn: interpret_317134140_table.py and its outputs;
      amend_317134140_plan.py (refuses to run).
189. 2026-10-25 03:04 UTC — Re-check results/RECHECK_317134140_calibration.md: "publish after listed changes" (presentation only;
    scientific corrections pass; all 240 counts and the structural zero reproduced exactly). Fixes:
    (1) The withdrawn tables are now self-labelled. interpretation_table_v1.3.md has a WITHDRAWN header and title; the .json has
        WITHDRAWN/status/replacement as leading keys. Both name DECISIONS 187, the replacement diagnostics and their original SHA-256
        (md d5ec8f26..., json db092d38...). The historical numbers are kept.
    (2) Calibration-script docstring, documentation-only:
        - chronology: "the author logged the rule as fixed at 02:20 UTC; local timestamps are consistent with that account, but do not
          independently prove insertion time";
        - control: "for the eleven scientific fields listed in the control comparison"; the saved output's 'field for field' control
          string overstates in the same way.
        The non-docstring AST is identical to the as-run source (SHA-256 63738417...). The reviewer's byte-exact reconstruction is
        kept as results/conformance_317134140/calibrate_317134140_scorer_as_run.py.
    (3) Non-blocking note taken: the structural-zero check now uses the exact interval test in the scorer's ratio direction. The
        diagnostics outputs are byte-identical (json fb7b9d40..., md 3d195858...), so the registration note's cited hash stands.
    Current script hashes: calibrate cde10a021d79c56b..., diagnostics b0a884bb4aa7b6f0....
190. 2026-10-25 03:05 UTC — v1.18.1 ASSEMBLED LOCALLY by scripts/assemble_v1_18_1.py.
    - Content: scoring_317134140_s108_s110/calibration/ (raw trials, descriptive diagnostics, the as-run calibration source, the log,
      scripts, README; withdrawn/ holds the self-labelled LR draft and superseded scripts with a notice); the registration with the
      dated calibration note; the calibration review and re-check, path-only redactions; the design-sector index; README block;
      CITATION 1.18.1; public DECISIONS through item 189; MANIFEST_v1.18.1.md (23 files, verified).
    - Asserted: the v1.18 configs and scorer are unchanged.
    - The first attempt stopped on an over-strict path check: DECISIONS.md's published v1.15 prefix carries temporary paths that
      were already disclosed. The partial changes were reverted file by file (the tree was clean at 1f81a4b), the check was limited
      to the text after that prefix, and the assembly was re-run.
    - Release notes: zenodo_upload/RELEASE_NOTES_v1.18.1.md. Nothing is committed, pushed or uploaded; this awaits the author's go.
191. 2026-10-25 03:52 UTC — v1.18.1 PUBLISHED with the author's go for the assembled bytes (question tool).
    - Anchors matched: MANIFEST_v1.18.1.md 9828bc59..., RELEASE_NOTES_v1.18.1.md 1d6b994b...; 23 manifest hashes passed.
    - Published: commit f3233b31 (Co-Authored-By trailer, no session link); tag and GitHub release v1.18.1; Zenodo
      10.5281/zenodo.23632740 (created 2026-10-25T03:51:39Z). The calibration and the withdrawal of the combined-LR draft are now
      public before any S108-S110 data of this star.
192. 2026-10-25 04:21 UTC — v1.19 S111+ package built for TIC 80387959 (S111-S114) and 120517801 (S111-S113). The author's "do it" was read
    as this package, not as a ground-photometry procedure. Not yet reviewed or published.
    - Designation tool scripts/target_list_designation.py (7fc6424788ed5a9f...), metadata only; the author's rule 178(a).
        Snapshot: the official orbit table, every all_targets_S<N>_v<k>.csv (probed to the first 404, since the index is forbidden),
          and the DDT page with every linked CTL, all with saved bytes and hashes.
        Sector end: the latest End of Orbit of sector N, accepted only when the table also lists N+1; otherwise PENDING (the
          current table lists only part of S111).
        Designation: listed in any saved list or CTL -> SPOC, else QLP. A single derive() is re-run by the validator.
        Fetching uses the system curl with TLS verified: the venv's Python OpenSSL plus certifi fails on tess.mit.edu's chain.
        Live demo S108 (results/designation_records/demo_S108/): 317134140 -> SPOC, 24526743 -> QLP; end 2026-10-04T20:30Z; SPOC
          cutoff 2027-02-01T20:30Z, equal to the v1.18 cutoff; re-derives identically.
    - Configs (scripts/make_configs_s111.py): 7 QLP (published v2.1 rc4 evaluator, clock gate) + 7 SPOC (prereg_conformance_spoc.py,
      unchanged at c7e1b4cd...). They carry the designation rule, a prospective monitoring rule and the dilution note (one reference
      depth for both products; never rescaled). Reference values 726 ppm / 2.2 h and 830 ppm / 2.2 h; primary S111.
      Locks: LOCK_2026-10-25_S111_QLP.json 561985662ebf9d68... and LOCK_2026-10-25_S111_SPOC.json 0ec46bcc3f6f2cc1....
    - New validator scripts/validate_s111_inputs.py (ac58df5f44a9a4ba...), stages pre / designation / selection / result:
        it re-derives the designation;
        QLP by fallback needs a re-derived NONE selection record made at or after the SPOC cutoff;
        the SPOC selection must be made by the cutoff.
      validate_nonclock_inputs.py and prereg_conformance_spoc.py are untouched. QLP clock/result stay with validate_round4_inputs.py.
    - Tests: scripts/test_s111_lock.py 280/280 (logs/test_s111_lock_20261025.log, artificial only); test_locked_configs.py 182/182 on
      the QLP lock. Refusal reasons were spot-checked; one case that first passed for the wrong reason (old snapshot refused as
      PENDING) was fixed in the fixture.
    - Amendments appended to both PREREGISTRATION_v2.md files (scripts/amend_s111_registrations.py); published prefixes intact.
    - Observation: the live DDT page (fetched 2026-10-25 ~04:00 UTC) lists DDT 001-099 only; DDT 100-102 reported by the monitoring
      bot are not on it.
193. 2026-10-25 04:39 UTC — Review results/REVIEW_S111_package.md: "publish after listed changes; hold v1.19" (S111-1 to S111-4 blocking:
    failed metadata read as "unlisted"; version and DDT scope; fallback history; designation before acquisition; S111-5 a test defect).
    Author's decisions (question tool, 2026-10-25), refining 178(a) after this review and before any S111 data exist:
    (a) DDT SCOPE: only the sector's published 2-min target lists (all_targets_S<N>_v<k>.csv) decide listing. They already
        concatenate the approved DDT targets. DDT target lists carry no sector and are saved as context only. This is the literal
        reading of 178(a); the broader CTL trigger of item 192 is dropped.
    (b) FALLBACK BASIS: SPOC stays the product of record if any retained check, including one after the cutoff, finds a SPOC 2-min
        light curve whose MAST release date (t_obs_release) is on or before sector end + 120 d. Otherwise QLP. The first selected
        qualifying release is irreversible. This replaces "delivered within 120 days" with the MAST release date, the only
        observable delivery evidence.
    (c) TIMING: the first successful, COMPLETE designation snapshot at or after the published sector end decides; checks are at least
        weekly. Failed, malformed or incomplete fetches are retained as PENDING and retried, never read as "unlisted". The accepted
        snapshot and its sector end are fixed before any flux of either product is acquired; later metadata cannot replace them.
        This clarifies 178(a)'s "on the sector's end date".
    Item 192's package is superseded before publication; it will be rebuilt as v1.19b and re-checked.
194. 2026-10-25 04:43 UTC — Two further author decisions (question tool), before any S111 data and before the rebuild code is written:
    (a) FALLBACK FINALITY: the QLP fallback is CERTIFIED by two complete SPOC checks made at or after the SPOC cutoff, at least 7 days
        apart, both finding no qualifying release (no SPOC 2-min light curve with MAST release date <= end + 120 d). It becomes FINAL
        when QLP flux is acquired under it (ledger order). A qualifying SPOC release found later is recorded and reported as a
        secondary readout only, never a re-designation. Until QLP flux is acquired, a qualifying SPOC release found by any retained
        check makes SPOC the product of record (item 193(b)).
    (b) AMBIGUOUS / INCOMPLETE: if SPOC checks after the cutoff are AMBIGUOUS (two or more eligible files) or INCOMPLETE (no usable
        dataURI, observation row or release date), the product of record is UNRESOLVED. It is reported with no outcome of record,
        and both products are secondary readouts. A later complete check before any acquisition can resolve it, either by a
        qualifying SELECTED or by contributing to the two-check fallback certification.
    Declared conventions for the rebuild:
    - The MAST release date is t_obs_release, read as MJD (MJD 0 = 1858-11-17 00:00 UTC). A missing or non-numeric value never
      qualifies. Whether reprocessing changes t_obs_release is not established.
    - The "final check within 24 h before the cutoff" clause is dropped; under the release-date rule it has no evidential role.
    - No flux of either product is acquired before the route is settled.
    - The same release-date logic applies to the 365-day rule. QLP v01 with release date <= end + 365 d is the product of record
      on the QLP route. A complete QLP check at or after end + 365 d with none, recorded as a disposition entry, makes the sector
      UNAVAILABLE, and that is final.
195. 2026-10-25 04:53 UTC — v1.19b rebuild of the S111+ package after review S111-1 to S111-5, implementing items 193-194. Not yet re-checked
    or published.
    - Designation tool v2 scripts/target_list_designation.py (c66f3a774202e378...):
        required sources are the orbit table and target-list versions v1-v9, ALL probed (bounded and declared);
        any non-200/404 status, curl failure, malformed body, wrong orbit-table header, missing N+1 row, all-404 lists, or a
        snapshot before the end gives PENDING with the reasons, never "unlisted";
        DDT page and lists are context only.
      The reviewed v1 is archived in results/conformance_s111/superseded_v1.19a/. S108 demo re-run with v2
      (results/designation_records/demo_S108_v2/): same designations, end and cutoff; all nine versions probed.
    - New scripts/qlp_selection.py (6c52378495fe8989...): the QLP counterpart of spoc_selection.py (unchanged), release of record
      v01 with MAST t_obs_release. Live in-sample check (80387959 S100) SELECTED.
    - New ledger scripts/s111_ledger.py (089f6c68fc5ad482...): append-only, hash-chained, per TIC/sector, with the entry types
      designation_snapshot, spoc_check, qlp_check, acquisition and disposition. Forbidden entries are refused at append time.
      replay() implements items 193-194:
        the first DESIGNATED snapshot is operative, with frozen cutoffs;
        the release-date rule (MJD) with the first qualifying selection irreversible;
        two clean checks >= 7 d apart certify the fallback, and the QLP record acquisition makes it final;
        AMBIGUOUS / INCOMPLETE after the cutoff -> UNRESOLVED;
        UNAVAILABLE needs a complete QLP check after end + 365 d and is final;
        no acquisition before a settled route.
    - Validator v2 scripts/validate_s111_inputs.py (4b2312590e81647d...), stages pre / route / result, replays the ledger.
      QLP results also need validate_round4_inputs.py, and the output says so.
    - Configs regenerated with the item 193-194 rule text; the 24-hour final-check clause is dropped. The v1.19a configs and locks
      (never published) are archived in configs/conformance/superseded_s111_v1.19a_2026-10-25/.
      New locks: LOCK_2026-10-25_S111_QLP.json e0bd156031edafc3..., LOCK_2026-10-25_S111_SPOC.json 54f6aa2a00d2c893...; both bind the designation,
      both selection tools and the ledger.
    - Tests: scripts/test_s111_lock.py v2, 150/150 (logs/test_s111_lock_20261025b.log). It drives the real snapshot() with a mocked
      fetch and clock, and every negative case asserts its refusal reason (S111-5). test_locked_configs.py on the QLP lock: 182/182.
    - Registrations reset to their published bytes and re-amended (prefixes intact).
196. 2026-10-25 04:57 UTC — Pre-review hardening of v1.19b (advisor), regenerated as the current package:
    (1) Each ledger is now bound to BOTH locks by SHA-256. s111_ledger.py init takes --lock-qlp and --lock-spoc and records both hashes;
        the validator requires this lock's hash. A ledger initialised against an edited lock copy is refused (tested).
    (2) Replay allows at most ONE record acquisition per ledger. Secondary acquisitions are refused while the route is unsettled
        and accepted after it settles. An AMBIGUOUS QLP check after end + 365 d does not allow UNAVAILABLE. All three are tested.
    (3) Generator docstring: "--stage designation" corrected to route/result.
    (4) Disclosure in the QLP release_rule and the amendments: only v01 is a release of record, so a v02-only listing leads to
        UNAVAILABLE (as for the v1.17 locks).
    Hashes: s111_ledger.py c444bca837a6d289..., validate_s111_inputs.py a2e78bded6072e16...; locks QLP 3f2000a626a8245d..., SPOC f3a1bc7bcbae5856....
    The v1.19b configs and locks (never published) are archived in configs/conformance/superseded_s111_v1.19b_2026-10-25/.
    Tests: 162/162 (logs/test_s111_lock_20261025c.log) and 182/182 (logs/test_locked_configs_S111_QLP_20261025c.log). Registrations
    re-amended; prefixes intact. The S108 v2 demo still re-derives.
197. 2026-10-25 13:52 UTC — Re-check results/RECHECK_S111_package.md: "publish after listed changes" (R1-R5). Fixes, regenerated as v1.19d (not published):
    R1: an unresolved SPOC check (AMBIGUOUS, or INCOMPLETE including an unusable release date) at or after the cutoff now makes the
        route UNRESOLVED even after certification, as item 194(b) says. A later qualifying selection or a new two-check certification
        resolves it; only a final fallback is immune. The contrary docstring sentence is removed.
    R2: checks recorded before the operative designation are kept and, once it fixes the cutoffs, evaluated in ledger order under
        the same rules: a prior qualifying SPOC selection keeps SPOC, and a prior qualifying QLP selection blocks UNAVAILABLE and is
        the release of record.
    R3: a secondary acquisition must be of the OTHER product than the route's, and must reference a SELECTED check of that product in
        the same ledger (same dataURI and file name). A same-product "secondary" can no longer avoid finality.
    R4: release dates are usable only if finite and 0 < MJD < 200000; otherwise unusable, without a crash. replay() turns any parsing
        failure into a refusal. append() validates on a temporary copy first, so refused appends leave the ledger bytes unchanged
        (tested byte-exact). An HTTP 200 with an empty body (target list or orbit table) gives PENDING.
    R5: the generator docstring now describes the current rule. The monitoring sentence uses the reviewer's wording ("A later check
        can recognize a timely release if it remains listed ... earlier replaced deliveries cannot be excluded ...").
    QLP receipt: kept as two BOUND outputs plus the identifiable artifacts (config, light curve, evaluator JSON, clock record, ledger
    at its validated tip, lock and code hashes), which the reviewer judged sufficient.
    Hashes: s111_ledger.py ab5373e900ce9d59..., target_list_designation.py f91b9be2174438e2..., validate_s111_inputs.py a2e78bded6072e16...; locks
    QLP 3545a827b3191150..., SPOC 9b0095f6d47263f7....
    The v1.19c configs and locks (never published) are archived in configs/conformance/superseded_s111_v1.19c_2026-10-25/; the previous
    tool versions are in results/conformance_s111/superseded_v1.19a/.
    Tests: 196/196 (logs/test_s111_lock_20261025d.log) and 182/182 (logs/test_locked_configs_S111_QLP_20261025d.log). Registrations
    re-amended; prefixes intact. The S108 v2 demo still re-derives.
198. 2026-10-25 15:15 UTC — Second re-check results/RECHECK2_S111_package.md: R1-R5 fixed; one blocker remained (concurrent appends could commit a
    record validated against an older ledger state). Fix, regenerated as v1.19e (not published):
    - s111_ledger.py append() is now a serialized transaction.
      - Lock: an exclusive per-ledger writer lock (fcntl.flock on DIR/.writer.lock) is held from reading the history through the
        commit; a second writer waits.
      - Staging: the source record is staged ONCE, and the candidate history built from it is fully replayed. A refusal writes
        nothing live.
      - Commit: the validated bytes are placed under a temporary name and renamed, then ledger.jsonl is replaced atomically
        (os.replace). Readers see the old or the new history only. An unreferenced leftover of an interrupted commit is replaced
        under the lock.
      - Test hook: an opt-in hook (S111_LEDGER_PAUSE_AFTER_STAGE), inactive unless set, schedules interleavings for the tests.
    - Tests (scripts/test_s111_lock.py, section T), deterministic:
      - a second writer waits while the first holds the lock;
      - nothing is committed during the pause;
      - the committed bytes are the staged ones even after the source file is altered;
      - a later-dated second writer commits after the first;
      - an earlier-dated second writer is refused cleanly, with nothing written;
      - no partial files remain;
      - an interrupted-commit leftover is replaced.
      Suites: 209/209 (logs/test_s111_lock_20261025e.log) and 182/182 (logs/test_locked_configs_S111_QLP_20261025e.log).
    - CORRECTION to item 197: "refused appends leave the ledger bytes unchanged" held only for sequential writers. It now holds for
      concurrent writers as well, by serialization.
    Hashes: s111_ledger.py 16b987ac0cc8b116...; locks QLP d3f2d0ed93e7db2c..., SPOC a88d676e745d247f....
    The v1.19d configs and locks (never published) are archived in configs/conformance/superseded_s111_v1.19d_2026-10-25/; the v1.19d
    ledger is in results/conformance_s111/superseded_v1.19a/s111_ledger_v1.19d.py. Registrations re-amended; prefixes intact.
199. 2026-10-25 15:26 UTC — Third re-check results/RECHECK3_S111_package.md: "publish as v1.19". The author's go is for the reviewed v1.19e
    package. v1.19 is ASSEMBLED LOCALLY by scripts/assemble_v1_19.py.
    - Asserted: the reviewed lock hashes (QLP d3f2d0ed..., SPOC a88d676e...) and every code hash named in them; the QLP evaluator is
      identical to the published conformance_v2.1 copy.
    - Content (145 files, manifest verified):
      - scoring_s111_80387959_120517801/: 14 configs, 2 locks, the tools and the SPOC variant diff, test logs, the S108 v2 demo,
        README;
      - the two amended registrations;
      - reviews_s111/ (review + 3 re-checks, temporary and reviewer-runtime paths redacted; 4 prompts);
      - README block; CITATION 1.19; public DECISIONS through item 198; MANIFEST_v1.19.md.
    - Excluded: superseded drafts. Release notes: zenodo_upload/RELEASE_NOTES_v1.19.md. Nothing is committed, pushed or uploaded;
      this awaits the author's confirmation of the assembled bytes.
200. 2026-10-25 15:29 UTC — v1.19 PUBLISHED with the author's go for the assembled bytes (question tool).
    - Anchors matched: MANIFEST_v1.19.md 6dd2c523..., RELEASE_NOTES_v1.19.md 586fc84c...; 145 manifest hashes passed.
    - Published: commit 5bc00daa (Co-Authored-By trailer, no session link); tag and GitHub release v1.19; Zenodo 10.5281/zenodo.23644746
      (created 2026-10-25T15:28:21Z). The S111+ locks are public before S111 begins (2026-11-26).
    - Every frozen TESS test now has a published scoring lock.
    - Seven empty ledgers were initialised in results/s111_ledgers/<TIC>_S<N>/, bound to both published locks.
    - Monitoring obligations now in force:
      - designation snapshots at least weekly from each sector's published end, appended to its ledger;
      - then SPOC or QLP checks per the rule;
      - the weekly TIC 317134140 selection checks (v1.18) continue.
201. 2026-10-29 15:39 UTC — Observation, metadata only. The S111 2-min target list all_targets_S111_v1.csv is now published (HTTP 200; header
    "Full target list for orbit 233, sector 111 / Created Wed Oct 28 15:11:07 EDT 2026 / Concatenation of GI astero exo bright DDT
    ppas spm1 GI2 exo2 lists"; 11,775 TICIDs; SHA-256 of the copy read a43c9962...).
    - The monitoring bot reported it on 2026-10-29 12:31 UTC, and I checked it independently.
    - TIC 80387959 IS listed (camera 4, CCD 3, Tmag 10.52). TIC 120517801 and the other six S111 test stars are not.
    - The list does not say which programme (DDT or a GI list) added 80387959.
    This does NOT yet designate anything. Under the v1.19 rule the operative designation is the first complete snapshot at or
    after the S111 end, which needs the orbit table to list S112. If 80387959 is still listed then, SPOC becomes its product of
    record for S111 (with the 120-day release-date fallback), and 120517801 stays QLP.
    Correction to my 2026-10-25 note on the bot's DDT 100-102 reports: there are two pages. tess.mit.edu/public/DDTs/DDT_list.html (with
    CTL files) ends at DDT 099. tess.mit.edu/science/ddt/ lists DDT 100-102. The bot was right about the second page. Neither names Molina
    or 80387959. The v1.19 rule uses only the sector lists, so it is unaffected.
202. 2026-10-29 15:41 UTC — Provenance of the S111 2-min listing of TIC 80387959, metadata only. The star was on NO earlier 2-min target list:
    S10, S36, S37, S63, S90, S100 (its observed sectors) and S108-S110 were all checked. It is in no posted DDT CTL (DDT 001-099).
    S111, the first sector of the author's DDT request (S111-S114; e-mailed 2026-10-18 local, corrected 2026-10-20), is its first
    2-min listing, and the list was created 2026-10-28.
    Very probably the author's DDT, but NOT confirmed: a Year-9 GI programme cannot be excluded.
    Confirmation would come from the DDT office's reply, a DDT row naming the author, or listings on the S112-S114 lists.
    No effect on the S111 rule (sector lists only).
203. 2026-10-29 15:45 UTC — Addendum to item 202 (author's paste of the DDT science page, rows 087 and 097-102). None covers TIC 80387959.
    - DDT 100: TIC 4206066. DDT 102: TIC 458191673.
    - DDT 101: L 198-93 = TIC 264151965 (RA 217.33, Dec -58.77) and TYC 9078-80-1 = TIC 464547401 (RA 285.56, Dec -65.36), resolved
      via the MAST TIC catalogue; 80387959 is at RA 165.31, Dec -48.61.
    - DDT 097-099: specific non-planet targets at 20 s. DDT 087 (HWO, 659 targets): its posted CTL does not contain 80387959.
    The S111 listing therefore remains unattributed. Most likely: the author's DDT, approved but not yet posted (it would get the
    next number). A GI programme cannot be excluded.
204. 2026-11-01 22:35 UTC — Monitoring, metadata only.
    - TIC 317134140 weekly selection checks: S108 (second check) and S109 (first check, window open since 2026-10-31 18:55 UTC) both
      NONE at 2026-11-01T22:32Z (no observations, no products; response SHA 5c44c2c8..., same as the empty 2026-10-25 response).
      Records: results/selection_records/317134140/S108/sel_20261101T223201Z.json and .../S109/sel_20261101T223201Z.json.
    - Official orbit table (checked independently after the bot's 2026-10-31 report): HTTP 200, Last-Modified 2026-11-01 04:08:11 GMT,
      footer "Created 2026-11-01 by roland", SHA-256 2e5d357b.... Sector 111 now has all four segments (orbits 233-234); its latest
      End of Orbit is 2026-12-22 08:30:00 (was 2026-12-15 20:30:00). Highest sector is still 111; no Sector 112 row. Under the
      v1.19 rule the S111 end is not yet published (the table must list S112), so no designation snapshot is due yet.
    - Bot reports of 2026-10-31 and 2026-11-01: QLP s0106-s0110 still 404; S107 SPOC manifest lists neither 24526743 nor 160330868;
      S108-S114 manifests 404; all_targets_S111_v1.csv unchanged (80387959 listed, 120517801 not); DDT_list.html still ends at
      DDT 099; science/ddt still ends at DDT 102; no new TOI/CTOI on the 42 TICs. The science/ddt page has no CTL links.
205. 2026-11-01 22:44 UTC — DDT follow-up e-mailed by the author (reply on the 2026-10-20 correction thread), To: the two contacts named on the mission's DDT page,
    CC: the TESS DDT office. It asks whether the S111 2-min listing of TIC 80387959 comes from the author's DDT request and whether
    S112-S114 are covered. It re-attaches the unchanged 2026-10-18 proposal.pdf and target_list.csv.
    It also delivers the 2026-10-21 correction (ddt_80387959/CORRECTION_2026-10-21.md), which had not been sent before: the same signal
    is in the first-stage RAVEN catalogue (Lafarga et al. 2026), so ours is an independent recovery; there is also an unpromoted
    TESS-SPOC FFI single-sector alert at the same period in S63; the request is unchanged.
    Correction to my 2026-11-01 advice: I first said to attach "corrected" files. No revised files exist; the 2026-10-20 correction was
    the text of an e-mail only.
    No effect on any test (the S111 rule uses only the sector lists). Next: log the reply when it arrives (expected by about 12 Nov);
    one further nudge only if there is nothing by about 16 Nov.
206. 2026-11-08 03:20 UTC — Monitoring, metadata only.
    - TIC 317134140 weekly selection checks: S108 and S109 both NONE at 2026-11-08T03:13-03:14Z (response SHA 5c44c2c8..., the same
      empty response as before). Records: results/selection_records/317134140/S108/ and S109/sel_20261108T031352Z.json.
    - QLP s0106: still 404. SPOC S108 manifest: still 404.
    - Official orbit table: Last-Modified 2026-11-07 05:12:12 GMT, footer "Created 2026-11-07 by roland", SHA-256 abb6108a46ef9386....
      It NOW LISTS SECTOR 112 (orbit 235, first segment 2026-12-22 13:30:00 to 2026-12-28 22:50:00). The latest Sector 111 End of Orbit is
      unchanged at 2026-12-22 08:30:00.
    - Effect under the v1.19 rule: the S111 end is now published (the table lists N+1), as 2026-12-22 08:30 UTC. A designation snapshot
      only counts if it is taken at or after that time ("snapshot time >= sector end"), so the first S111 snapshot for 80387959 and
      120517801 is due from 2026-12-22 08:30 UTC, and weekly after that. Nothing is designated now.
      Derived (inference, to be recomputed from the saved table at snapshot time): spoc_cutoff = end + 120 d = 2027-04-21 08:30 UTC;
      unavailable_cutoff = end + 365 d = 2027-12-22 08:30 UTC.
207. 2026-11-09 13:40 UTC — Monitoring, metadata only (bot report 2026-11-09 13:30 UTC, confirmed independently at 13:34 UTC).
    - Data release notes index https://archive.stsci.edu/tess/tess_drn.html (HTTP 200, "Last Modified: Oct 29, 2026 13:52") now lists
      DRN 144 for Sector 106 (tess_sector_106_drn144_v01.pdf) and DRN 143 for Sector 105. The index page has no "clock" or "timing"
      text. The bot's Nov 2 weekly check missed these rows, so they have probably been listed since about 29 Oct. The PDFs were NOT opened.
    - Meaning: SPOC has finished processing Sector 106. The S106 tests are QLP-scored, and QLP s0106 is still 404. Nothing is available
      to score.
    - Orbit table listing Sector 112: already logged in item 206 (bot report confirms; footer now "Created 2026-11-09 by roland"; S111 end
      unchanged at 2026-12-22 08:30 UTC).
    - All other checks unchanged (QLP s0106-s0121 404; S107 manifest lacks 24526743 and 160330868; S108-S114 manifests 404; S111 v1
      unchanged; DDT pages unchanged; no new TOI/CTOI on the 42 TICs).
    - Open question for the author: whether to read DRN 144's text for S106 timing, clock or anomaly notes before S106 scoring.
      DRN 144 is a sector-wide document, not photometry of any star.
208. 2026-11-10 01:40 UTC — DRN 144 (Sector 106 data release notes) read with the author's go: text only (pdftotext), no figures, no
    photometry. File tess_sector_106_drn144_v01.pdf, 1,680,677 B, Last-Modified 2026-10-28, SHA-256 3fc6c8f0...2889; dated September 03, 2026.
    - Timing: the note has NO clock, time-stamp or barycentric-correction issue for S106.
    - Data loss: the downlink between orbits 223 and 224 was lost (wildfires near the Madrid DSN complex). The recorder filled during orbit
      224a and data collection paused: "SSR Overflow" 2026-07-30 19:21:09 UTC (TJD 4252.30716) until orbit 224b start 2026-08-02 09:51:09
      UTC (TJD 4254.91132). 2.39 d of science data lost; 25.43 d collected. The orbit table does not show this gap (it lists 224a to
      2026-08-02 05:00).
    - Pointing: S106 is the first full sector on attitude control system ACS 5.11. Correlated pointing excursions (below the usual 7
      arcsec limit) leave systematics in SAP light curves, mostly near the end of the first, second and fourth half-orbits. SPOC put
      Manual Exclude (QUALITY bit 8) on 3.39 d: excursions > 3 arcsec, within 30 min of a reaction-wheel-1 frequency crossing, and wheel
      1 above 15 Hz. This is SPOC's flagging; how QLP flags these cadences is unknown until QLP S106 exists.
    - Other: 13,000 2-min targets, 2,121 20-s targets; 640 TCEs on 484 targets (aggregate numbers only).
    Descriptive forecast, NOT a score and not a rule change (results/s106_drn144/s106_gap_check.py and .txt): frozen predicted times
    against the DRN segment times under the locked edge rule (1.5 d after start/resume over a gap > 0.5 d; 0.5 d before a gap or data
    end); barycentric correction ignored; QLP flags unknown. Eligible events, orbit-table segments -> DRN segments:
      183374279 2 -> 2 (strict epochs 245 and 246 both kept); 70441745 2 -> 2; 253931796 2 -> 2; 120444365 4 -> 3 (563 lost);
      122522485 11 -> 9; 206620592 23 -> 20; 115692561 28 -> 24.
    No test becomes INSUFFICIENT from the SSR gap alone. Open risk: 183374279's addendum makes flagged cadences at epoch 245 or 246
    INSUFFICIENT, and epoch 245 (TJD 4238.39) is 1.65 d before the end of the first half-orbit, where the ACS excursions cluster.
    The locked rules, configs and evaluator are unchanged. The scorer uses the QLP file's own gaps and flags, not this forecast.
209. 2026-11-10 02:50 UTC — CORRECTION to item 208's eligibility table, and the proper forecast. The quick check in item 208
    (results/s106_drn144/s106_gap_check.py) counted an event as eligible when its reference duration fitted inside the kept intervals.
    That is NOT the evaluator's rule: the locked evaluator also needs out-of-transit coverage on both sides (in-transit fraction >= 0.9,
    left and right baselines >= 0.5 durations) and the published forecast models QLP's own gap patterns. The quick check is superseded;
    its "before" and "after" counts must not be used. In particular "253931796 2 -> 2" and "183374279 2 -> 2" were too optimistic.
    Proper forecast: scripts/conformance_s106_forecast_drn144.py -> results/s106_drn144/s106_forecast_drn144.{csv,txt}. It uses the same
    seven gap templates as the published conformance-v2.1 forecast, the evaluator's own edge_trim and coverage, and the frozen predicted
    times; case (a) reproduces the published forecast exactly (asserted for all 49 rows), case (b) also removes the DRN 144 SSR window,
    case (c) uses the DRN 144 segment times alone (best case: no other gap). No S106 photometry is read. Eligible events as
    min / median / max over the seven templates, published -> with the SSR gap, then the best case (c):
      253931796: 0/1/1 -> 0/1/1; best case 1. Fewer than 2 eligible events in every case, so INSUFFICIENT is expected (it already was in the
        published forecast: 7 of 7 templates).
      183374279: 1/1/2 -> 1/1/2; best case 2. Unchanged: 5 of 7 templates give fewer than 2 (epoch 246 not eligible), as published.
      70441745: 1/2/2 -> 1/2/2; best case 2. Unchanged: 1 of 7 templates gives fewer than 2.
      120444365: 2/2/3 -> 1/2/2; best case 3. Epoch 563 (TJD 4255.007, inside the 1.5 d after the resume) is lost in every template; 1 of 7
        templates now gives fewer than 2 (none did before).
      122522485: 6/7/10 -> 5/6/8; best case 9.   206620592: 13/16/20 -> 12/13/17; best case 20.   115692561: 16/19/23 -> 15/17/19; best case 24.
    Not modelled: QLP's flagging of the ACS 5.11 pointing excursions and any extra noise from them.
    This is descriptive. The locked rules, configs and evaluator are unchanged, and the outcome of each test is whatever the locked
    evaluator returns on the QLP v01 file.
210. 2026-11-10 02:40 UTC — Two housekeeping notes before the v1.19.1 assembly.
    - Time stamp of item 209: it was written at about 02:25 UTC (the forecast outputs were written at 02:24 UTC), not at 02:50 UTC. My
      error; the text of item 209 is otherwise unchanged.
    - Kept locally, outside the session's temporary directory: the orbit table read for item 206
      (results/orbit_table_snapshots/TESS_orbit_times_lastmod_2026-11-07.csv, SHA-256 abb6108a46ef9386...), the DRN 144 PDF
      (results/s106_drn144/tess_sector_106_drn144_v01.pdf, SHA-256 3fc6c8f0...2889) and its extracted text.
211. 2026-11-10 02:55 UTC — v1.19.1 ASSEMBLED LOCALLY by scripts/assemble_v1_19_1.py (nothing committed, pushed or uploaded). It awaits the
    author's go for these exact bytes. It has NOT been reviewed by the external auditor.
    - Content, 18 files: monitoring/ (the DRN 144 note NOTE_S106_DRN144_2026-11-10.md, the forecast script and its outputs, the
      superseded quick check with a label, the five TIC 317134140 selection records, the orbit table that lists Sector 112); a dated
      addendum to corrections/DDT_PROPOSAL_80387959_CORRECTION_2026-10-21.md; README block; CITATION 1.19.1; public DECISIONS through
      item 210.
    - Asserted by the assembler: public_release clean at 5bc00da before; pinned source hashes; the changed-file set is exactly the
      expected 18 files (so no lock, config, evaluator or registration changed); all prediction CSVs unchanged; the v1.19 public log is
      a byte prefix of the new one; no address, session link, job path or temporary path in any changed file.
    - Public-log masking, new in this release: the names of the two people e-mailed in item 205 are replaced by "the two contacts
      named on the mission's DDT page" (scripts/make_public_decisions.py).
    - Self-check: 18 of 18 manifest hashes match; the note's table matches the forecast CSV row by row.
    - Anchors: MANIFEST_v1.19.1.md be93520d9d74fbf0cb0294165d05466bdb7c2253aa5c87a876cc8804fc4eacf1;
      zenodo_upload/RELEASE_NOTES_v1.19.1.md cd6189ab8bf244f4f13e787c11bac0b93fd8400dd1ae9b4b6c4240c84451702c.
212. 2026-11-10 02:40 UTC — v1.19.1 PUBLISHED with the author's go for the assembled bytes (question tool; the author chose to publish before an
    auditor review).
    - Anchors matched before the commit: MANIFEST_v1.19.1.md be93520d..., RELEASE_NOTES_v1.19.1.md cd6189ab...; 18 of 18 manifest hashes passed.
    - Published: commit a8493bfd (2026-11-10T02:38:49Z; Co-Authored-By trailer, no session link); tag and GitHub release v1.19.1
      (2026-11-10T02:38:53Z); Zenodo 10.5281/zenodo.24096235 (created 2026-11-10T02:38:58Z, version v1.19.1).
    - The Sector 106 note and forecast are public before any QLP Sector 106 light curve exists (QLP s0106 last checked 404 on 2026-11-08;
      not re-checked at publication).
    - CORRECTION of my time stamps, which I estimated instead of reading the clock. True times from file times: item 209 was written at
      about 02:25 UTC (stamped 02:50); item 210 at about 02:28 UTC (stamped 02:40); item 211 at about 02:30 UTC (stamped 02:55). Items 209
      and 210 are in the published log with stamps later than the commit that contains them (02:38:49Z). The commit and Zenodo times
      are the public time stamps of record. The items are not edited; this correction goes into the next public log.
      From now on every log stamp is taken from the system clock (date -u) at the time of writing.
    - Not reviewed by the external auditor. A review prompt can be written if the author wants one.
213. 2026-11-10 03:35 UTC — Post-publication review of v1.19.1 requested by the author. Prompt for the external auditor:
    results/PROMPT_review_v1_19_1.txt (SHA-256 4750af6700ff1184...). Report expected at results/REVIEW_v1_19_1.md.
214. 2026-11-10 04:06 UTC — Post-publication review of v1.19.1 received: results/REVIEW_v1_19_1.md (written 2026-11-10 about 04:01 UTC).
    Verdict: "Needs a corrective release now: a documentation-only v1.19.2." The eligibility forecast was reproduced byte for byte
    and stands; no lock, rule or frozen input is in question. I checked the main findings myself and they are right:
    - F1: the first two S108 selection checks were 7 d 22:27:48 apart, over the locked "at least weekly" interval, and v1.19.1 did not say so.
    - F2: "no test-sector photometry of any frozen star has been downloaded, opened or analysed" was unscoped (the 2026-10-20 erratum
      discloses a downloaded, reportedly unopened S106 cutout of TIC 206620592); "no QLP S106 light curve existed" was stronger
      than the recorded 404 checks; the README block lacked the sentence that the evaluator and QLP file decide.
    - F3: the time-stamp correction of items 209-211 exists only in the local log, and file times support it only approximately.
    - F4: case (a) reproduces counts and epoch lists, but 19 of 49 joint SNR values differ by 0.01 (recomputed from the rounded
      per-event value), so "all rows reproduce" and "joint SNR carried over" were not literally true.
    - F5: the name masking in item 205 was disclosed only in local item 211; item 211's "no temporary path in any changed file"
      ignores the historical prefix (disclosed in item 163).
    - F6: the note omitted DRN context (spurious detections from ACS systematics, two-transit false positives at 8-20 d, FFI flags)
      and the limits of the forecast (ideal cadence, no clock correction, no strict flag veto; case c is not a bound).
    - F7: superseded/README.md says the quick-check files are "hashed in DECISIONS 208"; item 208 gives no such hashes.
    Monitoring done now, metadata only: S108 and S109 selection checks NONE at 2026-11-10T04:04:57Z and 04:04:58Z (response SHA
    5c44c2c8...; records sel_20261110T040456Z.json in each sector directory). Next S108/S109 check due no later than 2026-11-17T04:04:57Z.
    QLP s0106 directory: HTTP 404 at 2026-11-10 04:04:59 GMT (results/qlp_s0106_checks/); the reviewer saw 404 at 03:55:09 GMT.
215. 2026-11-10 04:06 UTC — CORRECTIONS to v1.19.1 after the review (item 214), for publication as v1.19.2. Full text:
    results/corrections/CORRECTION_v1.19.1_2026-11-10.md (C1-C7; quoted wording is the reviewer's). The three that the review asks to be
    in the public log:
    - C1, S108 monitoring:
      The S108 monitoring schedule was not fully met. The checks at 2026-10-25T00:04:12.835692Z and 2026-11-01T22:32:01.307139Z
      were 7 days 22:27:48.471447 apart, exceeding the locked seven-day interval by 22:27:48.471447. Both retained records are
      NONE. This does not establish continuous unavailability or exclude an intervening replaced delivery. The original records,
      selection rule and cutoff remain unchanged. Subsequent checks will be scheduled no more than seven days apart, with the
      locked final check retained.
      Follow-up: checks made 2026-11-10 (item 214). S110 checks start at 2026-11-26 04:15 UTC.
    - C3, time stamps:
      Items 209 and 210 in v1.19.1 carry estimated, erroneous timestamps of 02:50 and 02:40 UTC. Item 210 had already corrected
      item 209 to approximately 02:25. The forecast output mtimes are 02:24:41 UTC and the assembled public log mtime is 02:29:18
      UTC. These support approximate reconstruction, not exact entry-writing times. Local item 211's 02:55 timestamp is also
      erroneous; the manifest was assembled at approximately 02:29:18 UTC. The containing commit is dated 02:38:49 UTC; GitHub
      records release publication at 02:38:53 UTC and Zenodo records creation at 02:38:58.133488 UTC on 2026-11-10. The public
      release anchors establish the existence of the released bytes. Original entries are preserved; no earlier public timestamp
      is claimed.
      Item 212's "true times from file times" is to be read with these limits. Item 212 groups "tag and GitHub release"; the tag was
      created at 02:38:49 UTC and the GitHub release published at 02:38:53 UTC. Item 212's "QLP s0106 last checked 404 on 2026-11-08"
      omits the 2026-11-09 check recorded in item 207.
    - C5, redaction and scan scope:
      In the public copy of item 205, the two private-email recipient names are replaced by "the two contacts named on the
      mission's DDT page." This is a role redaction only; the reported action and date are unchanged. The v1.19 log remains a byte
      prefix. Previously published temporary paths in the historical prefix remain as disclosed in item 163; no new temporary or
      session path was introduced by this release. The forecast retains the existing absolute workspace-path convention.
      Item 211's "no ... temporary path in any changed file" applies to the text after the historical prefix only.
    Also corrected in the file: C2 (scope of the photometry and availability statements; the controlling-rule sentence), C4 (item 209's
    "reproduces the published forecast exactly" holds for counts and epoch lists; 19 joint SNR values differ by 0.01), C6 (added
    DRN context and forecast limits), C7 (quick-check hashes).
    No forecast is regenerated, no lock or rule changes, no monitoring record is backfilled.
216. 2026-11-10 04:07 UTC — v1.19.2, a documentation-only corrective release, prepared for local assembly by scripts/assemble_v1_19_2.py.
    Nothing is published without the author's go for the exact bytes.
    - Corrections to item 214: the two new selection records are named sel_20261110T040457Z.json (not ...456Z). The review file
      was last written at 2026-11-10 04:02:03 UTC (file time). In item 215 the C5 quotation has plain quotation marks where the
      review has typographic ones; the correction file carries the review's exact characters.
    - Planned content, 12 files plus the manifest:
      new: corrections/CORRECTION_v1.19.1_2026-11-10.md (C1-C7); reviews_v1_19_1/ (the review and its prompt);
      the 2026-11-10 selection records for S108 and S109; monitoring/qlp_s0106_checks/ (response headers of the QLP s0106
      directory, HTTP 404 at 2026-11-10 04:04:59 GMT; a status request, no data product);
      changed: README (a v1.19.2 block after the v1.19.1 block), CITATION 1.19.2, the public log through this item, and dated
      correction notes appended to monitoring/README.md, the Sector 106 note and superseded/README.md.
    - Appended, not rewritten: the v1.19.1 text of each of those three files stays byte-identical above its note, and the v1.19.1
      README block stays as published.
    - Review copy: local temporary paths are redacted and counted in its header; nothing else changes. The prompt is copied unchanged.
    - Not changed: any lock, config, evaluator, registration, prediction CSV, forecast script or output, or earlier selection record.
    - The public log now carries items 211-216, with the name-masking disclosure (211, 215) and the time-stamp corrections (212, 215).
    - The manifest and release-note hashes are logged after assembly, in the next item, so they are not in the v1.19.2 public log.
217. 2026-11-10 04:09 UTC — v1.19.2 ASSEMBLED LOCALLY by scripts/assemble_v1_19_2.py (nothing committed, pushed or uploaded). It awaits the
    author's go for these exact bytes.
    - Content: 6 changed files, 6 new files and the manifest, as planned in item 216. public_release was clean at a8493bfd before.
    - Asserted by the assembler: pinned source hashes; all nine quotation blocks of the correction file are verbatim in the review;
      the three annotated files keep their v1.19.1 text as a byte prefix; removing the new README block gives back the v1.19.1
      README; the v1.19.1 public log is a byte prefix and the new one ends at item 216; the changed and new file sets are exactly
      the expected ones and nothing is deleted; all prediction CSVs unchanged; no address, session link, job path, recipient name
      or temporary path in any changed file (for the log: in the text after the v1.15 prefix).
    - Self-check: 12 of 12 manifest hashes match; every tracked change is a pure addition except the CITATION version line.
    - Anchors: MANIFEST_v1.19.2.md 22291c36b2b502c573512e712e774ca35050af69910b7a8dd587e5bf325eef48;
      zenodo_upload/RELEASE_NOTES_v1.19.2.md 6177fbf5b1abe26d06d79a2418166bec61961a6d5ed30f9ed2430371c21bd15f.
    - Not yet re-checked by the external auditor. A focused re-check prompt is ready: results/PROMPT_recheck_v1_19_2.txt
      (SHA-256 cd2ffcc31e63e8c5...); report expected at results/RECHECK_v1_19_2.md.
    - CITATION carries date-released 2026-11-10. If publication moves to another UTC date the release must be rebuilt.
218. 2026-11-10 04:14 UTC — Author's decision (question tool): the external auditor re-checks the assembled v1.19.2 bytes before publication
    (prompt results/PROMPT_recheck_v1_19_2.txt). Nothing is published until its verdict and the author's go.
219. 2026-11-10 04:29 UTC — Auditor's pre-publication re-check of the assembled v1.19.2 received: results/RECHECK_v1_19_2.md (SHA-256
    50f1cd01026ad050..., file time 2026-11-10 04:27:52 UTC). Verdict: "publish these bytes as v1.19.2." No blocking or material
    finding; no edit or rebuild required. It verified both anchors (manifest 22291c36..., release notes 6177fbf5...), 12 of 12
    manifest hashes, the exact changed set, append-only preservation, all quotation blocks verbatim, and F1-F7 resolved.
    - Limits it states: file times show consistency, not proof, of clock-read stamps; the QLP status record holds only the status
      line and server date, not the request; the verdict assumes publication on 2026-11-10 UTC and these exact bytes.
    - Publication awaits the author's go.
220. 2026-11-10 10:21 UTC — v1.19.2 PUBLISHED with the author's go for the re-checked bytes (question tool, after the auditor's verdict of item 219).
    - Verified immediately before the commit: UTC date 2026-11-10; MANIFEST_v1.19.2.md 22291c36... and RELEASE_NOTES_v1.19.2.md
      6177fbf5... match the re-checked anchors; 12 of 12 manifest hashes; the working tree held exactly those 12 files and the
      manifest; local HEAD and origin/main at a8493bfd.
    - Published: commit 17a66414f233f8cc7326197d50db00713e495122 and annotated tag v1.19.2 (both 2026-11-10T10:20:49Z;
      Co-Authored-By trailer, no session link); GitHub release 2026-11-10T10:20:52Z; Zenodo 10.5281/zenodo.24104602 (record
      24104602, created 2026-11-10T10:20:59Z, version v1.19.2; one ZIP, 10,759,732 bytes, md5 33df2c68b72c0d5b2bf9e4ebcf9c8fd7).
      Times are from git, the GitHub API and the Zenodo API.
    - public_release is clean at 17a66414. The public log ends at item 216; items 217-220 go into the next public log.
    - Not checked after publication: the Zenodo ZIP was not downloaded and compared with the tag.
    - Next selection checks for TIC 317134140 (S108, S109): no later than 2026-11-17T04:04:57Z.
221. 2026-11-11 10:57 UTC — Author reports no reply yet to the 2026-11-01 DDT follow-up (item 205) and asks whether to write again. Advice
    given: not yet; keep to item 205 (one short nudge if there is still nothing by about 16 Nov). No test depends on the reply.
    I tried to read the S112/S113 2-min target lists and the mission's DDT page (metadata) at 2026-11-11 10:57 UTC; all three
    requests to tess.mit.edu failed with a TLS certificate error (curl 60, system curl), so nothing was learned. Not bypassed.
222. 2026-11-11 11:00 UTC — Follow-up to item 221. The author reports the tess.mit.edu pages load in a browser, so the certificate error
    was on my side. On retry at 2026-11-11 10:59:52 UTC the system curl verified the certificate and the reads succeeded
    (metadata only):
    - S112 and S113 2-min target lists: HTTP 404 (not posted yet).
    - S111 2-min target list: unchanged (SHA-256 a43c99620d421ec3..., as in item 201); TIC 80387959 still listed (camera 4, CCD 3).
    - DDT page (tess.mit.edu/science/ddt/, copy read SHA-256 7524101b916e30ee...): highest row is still DDT 102; no row names the
      author or TIC 80387959. DDT_list.html still ends at DDT 099.
    - Observed with openssl: the server sends an intermediate certificate ("InCommon RSA Server CA 2") that is not the issuer of
      its own certificate ("InCommon Intermediate CA - DVG2C"). Strict clients fail on this; that fits the known failure of the
      .venv Python on this host. Why the system curl failed three times and then succeeded two minutes later is not established.
    Nothing new on the DDT. The advice of item 221 stands.
223. 2026-11-12 04:54 UTC — Monitoring, metadata only (author asked for news).
    - TIC 317134140 selection checks: S108 NONE at 2026-11-12T04:53:49Z, S109 NONE at 2026-11-12T04:53:50Z (response SHA
      5c44c2c8...; records sel_20261112T045349Z.json). Next due no later than 2026-11-19T04:53:49Z.
    - QLP s0106 and s0107 directories: HTTP 404 at about 2026-11-12 04:53 UTC (status requests; the responses were not saved).
    - S112 and S113 2-min target lists: HTTP 404. DDT page unchanged (copy SHA-256 7524101b916e30ee..., same as item 222): highest
      row DDT 102, nothing naming the author or TIC 80387959.
    - Orbit table: Last-Modified is now 2026-11-11 05:06:17 GMT. Compared with the 2026-11-07 snapshot, only the comment line
      changed ("# Created 2026-11-11"); every data row is identical, so the S111 end stays 2026-12-22 08:30 UTC. Copy saved:
      results/orbit_table_snapshots/TESS_orbit_times_lastmod_2026-11-11.csv (SHA-256 ba7e0e302c066215...).
    - No DDT reply reported by the author since item 221.
224. 2026-11-13 19:55 UTC — TIC 317134140, Sector 108: first SELECTED record (metadata only; no photometry downloaded or opened).
    - Trigger: the author pasted the monitoring report of 2026-11-13 13:33:23 UTC (S108 SPOC light-curve manifest now exists and
      lists 0000000317134140).
    - Selection check at 2026-11-13T19:54:28.012085Z: status SELECTED, exactly one candidate,
      tess2026250081459-s0108-0000000317134140-0310-s_lc.fits (obsID 455173195, pipeline field 0310, prvversion
      spoc-6.1.1-20261030, size 2,001,600 bytes, t_obs_release 61355.0). Response SHA-256 5cc8e765853ea7af...; record
      results/selection_records/317134140/S108/sel_20261113T195427Z.json (file SHA-256 162f4d67a8ba2ebb...).
      This is the release of record under the v1.18 lock. It was made before the S108 cutoff (2027-02-01T20:30Z).
    - Previous S108 record: NONE at 2026-11-12T04:53:49Z, so the product was listed between those two checks. An earlier,
      replaced delivery cannot be excluded (as the lock states).
    - Validation with the published lock (SHA-256 58df364513d9d2bd..., identical to the public copy): stage pre BOUND, stage
      selection BOUND, config 317134140_spoc_S108.json (b4f091bc63a595a2...). Scorer SHA f3f55c0d74733f8a... as locked.
    - Cross-check: the public manifest tesscurl_sector_108_lc.sh (HTTP 200, 10,799 lines) names the same file once.
    - S109: NONE at 2026-11-13T19:54:46Z (response SHA 5c44c2c8...). Next S109 check due no later than 2026-11-20T19:54:46Z.
      S108 monitoring ends with this record.
    - Not done: acquisition and scoring. Both need the author's go (asked now).
225. 2026-11-13 19:58 UTC — TIC 317134140 Sector 108: author's go, and run plan declared BEFORE the file is downloaded.
    - The author answered "Go: acquire and score" (question tool). My first acquire command was then rejected at the permission
      prompt before it ran (nothing was downloaded; results/test_317134140/ does not exist); the author then wrote "keep going
      sorry". The go covers the S108 s_lc.fits only: not the target-pixel file, not S109, no publication.
    - Environment: Python 3.12.15, numpy 2.5.4, scipy 1.18.1, astropy 8.0.2, wotan 2.0, astroquery 0.4.11 (the same versions as
      recorded in the published design-sector outputs).
    - Pre-checks on this machine, before any S108 data: scripts/test_317134140_lock.py 196/196
      (logs/test_317134140_lock_20261113_precheck.log); --insample-check re-runs of training sectors S6, S87, S98, S107 written to
      the scratchpad are identical, field for field, to the published insample_v1.3b_S*.json (PARTIAL, INCONCLUSIVE, PASS, PARTIAL).
      Scorer f3f55c0d..., selection tool 600e9504..., validator f3bca692..., lock 58df3645... as locked.
    - Plan, each step once:
      (1) spoc_selection.py acquire --selection results/selection_records/317134140/S108/sel_20261113T195427Z.json
          --out-dir results/test_317134140/S108/lc --record results/test_317134140/S108/acquisition_S108.json
      (2) python -I scripts/prereg_spoc_317134140.py --config configs/conformance/317134140_spoc_S108.json --lc <that file>
          --out results/test_317134140/S108/result_S108.json   (no --insample-check)
      (3) validate_nonclock_inputs.py --lock configs/conformance/LOCK_2026-10-24_317134140.json --stage result with the config,
          selection, acquisition, light curve and result.
      Full output goes to logs/score_317134140_S108_20261113.log.
    - Failure rule: the FITS is opened by nothing but the scorer until the result is bound. On an exception, INVALID_INPUT or
      REFUSED at any step I stop, keep every file and report to the author; no re-run, edit or workaround.
226. 2026-11-13 19:59 UTC — TIC 317134140 Sector 108 SCORED: outcome PARTIAL (locked scorer v1.3, one run, result bound). Local only; not published.
    - Acquisition 2026-11-13T19:58:47Z: tess2026250081459-s0108-0000000317134140-0310-s_lc.fits, 2,001,600 bytes (as in the
      selection record), SHA-256 cea2619b6228e770064ed39176ad446c02320311dbd3751e15cdc0876b4331a0. Acquisition record
      results/test_317134140/S108/acquisition_S108.json (ff320218910b7e14...). Header: PROCVER spoc-6.1.1-20261030, DATA_REL 146,
      DATE 2026-11-07, camera 3, CCD 4.
    - Scorer run started 19:58:52Z, once, without --insample-check. Result results/test_317134140/S108/result_S108.json
      (SHA-256 bc62b2495c66d18c86ec5078f44abb14d965d9f2ff7dc3c02e2742d46d316b54). validate_nonclock_inputs.py --stage result:
      BOUND (lock 58df364513d9d2bd). Full output: logs/score_317134140_S108_20261113.log.
    - Clause A: A_CONSISTENT. Depth 206.3 ppm, random-phase sigma 55.0 ppm (depth/sigma 3.75; nominal 1.96-sigma interval
      98.6 to 314.1 ppm, overlapping the frozen band 145-225 ppm). 28 of 48 predicted events eligible; 200 shifts.
      11,862 cadences after preprocessing; 363 removed by the TOI-2514.01 mask.
    - Clause B: B_NOT_TOP3. Top 3 blind BLS peaks: 1.14675 d (SDE 7.07), 8.02217 d (SDE 6.25), 0.93024 d (SDE 5.70). None is
      within 0.1 % of 0.5718634 d. alias_hits is empty: the first peak is 0.26 % from 2P (1.1437268 d), outside the locked
      0.1 % tolerance, and aliases would not count in any case.
    - Outcome by the ordered rule: PARTIAL (exactly one of A_CONSISTENT / B_TOP3). Per the lock: only PASS meets both frozen
      clauses; PARTIAL is not a confirmation. It matches the advance expectation ("mostly PARTIAL expected under a real signal"),
      which is a conditional extrapolation, not a calibrated probability. The 1.96-sigma interval has no established coverage.
    - Data statement, scoped: for S108 of TIC 317134140, only the selected s_lc.fits was downloaded, and it was opened only by
      the locked scorer and the validator. No target-pixel file. No S109 or S110 data of this star were downloaded or opened.
      (The 2026-10-20 erratum on the unopened 206620592 S106 cutout is unaffected.)
    - The result files and the light curve are set read-only. Nothing else has been run on the S108 file.
    - Next: S109 selection check due no later than 2026-11-20T19:54:46Z; S110 checks from 2026-11-26 04:15 UTC. Publication of
      the S108 result (with items 217-226) needs assembly, auditor check and the author's go.
227. 2026-11-13 20:06 UTC — Author said "go" to assembling a release with the S108 result. Plan for v1.20 (LOCAL assembly; publication needs an
    auditor check of the exact bytes and the author's go):
    - New: scoring_317134140_s108_s110/results/S108/ (RESULT_S108.md, result_S108.json, acquisition_S108.json, the scoring log and
      the pre-download test log); selection records of 2026-11-12 and 2026-11-13 for S108 and S109; the orbit-table copy of
      2026-11-11 (comment line changed only; item 223).
    - Dated notes appended (published text unchanged above each): the registration of TIC 317134140 (local and public copies),
      scoring_317134140_s108_s110/README.md, monitoring/README.md. README block, CITATION 1.20, public log through this item.
    - RESULT_S108.md reports the outcome with the calibration's conditional PARTIAL frequencies at 130/185/240 ppm and noise
      only, as the registration's 2026-10-25 note requires, with no likelihood ratio.
    - Unchanged: every lock, config, scorer, validator and prediction CSV. The S108 FITS is not copied (public at MAST; hash given).
    - Not included: the 2026-11-12 QLP status requests (responses not saved; item 223).
    - Correction to item 226: "matches the advance expectation" is better said as "agrees with it and does not test it".
228. 2026-11-13 20:07 UTC — v1.20 ASSEMBLED locally (scripts/assemble_v1_20.py, one pass; public_release HEAD still 17a66414, nothing committed).
    6 files changed, 10 new, plus MANIFEST_v1.20.md (SHA-256 6dccf567dd2e5a790935d84de41c0469a70084f7b634aa26883967fb24a00a78);
    release notes zenodo_upload/RELEASE_NOTES_v1.20.md (2ef8377f23d74c330c35e100d602a8534df33a93491a3aa5d5255b97f78e5795).
    The assembler checked the note's numbers against the bound result, re-bound the public copies with the public lock and
    validator (BOUND), and checked the calibration cells against the published diagnostics. The public log ends at item 227.
    CITATION date-released is 2026-11-13; if publication falls on a later UTC date that line is wrong and needs a rebuild.
    Auditor prompt: results/PROMPT_review_v1_20.txt. The auditor is asked NOT to re-run the scorer on the S108 file, so that
    "one scoring run" and "opened only by the scorer and the validator" stay true at publication. Waiting for the report.
229. 2026-11-13 21:16 UTC — Auditor's pre-publication review of v1.20 received (results/REVIEW_v1_20.md, SHA-256 327c39fdf4cd0a00...).
    Verdict "fix first". It confirms: PARTIAL is correct under the locked rules (re-derived from the saved result, not from flux);
    stages pre, selection and result BOUND on its own validator runs; every number in the release text; all manifest hashes and
    the append-only checks. It did not rerun the scorer or open the photometry. Four wording corrections (F1-F4) and one log
    qualification are required. The first assembly (item 228) is discarded unpublished and v1.20 is rebuilt.
    Dated clarifications of earlier items (the items stay as written):
    - Item 224, "so the product was listed between those two checks": the retained query results changed from NONE to SELECTED
      between those checks; they do not establish the first public availability time. (The selected observation's t_obs_release
      61355.0, read as MJD, is 2026-11-11 00:00 UTC, yet the 2026-11-12 query returned NONE. Neither that field nor the header
      DATE 2026-11-07 establishes when the file first became retrievable.)
    - Items 225 and 226 (run plan before the download; one acquisition, one scoring run; "opened only by the locked scorer and
      the validator"): this is the author-side account. The retained records are consistent with it; they do not independently
      timestamp the insertion of the plan in this log or exclude unrecorded activity. "Opened by nothing else" was too broad:
      the assembler and the reviewer also hashed the file (byte-integrity checks). Apart from byte-integrity checks and
      validation, no additional photometric analysis is reported.
    - Items 226 and 227 ("matches" / "agrees with it and does not test it"): the PARTIAL outcome is consistent with the
      qualitative advance expectation; one outcome does not establish its frequency, calibrate its predictive accuracy, or
      demonstrate a real signal.
    - F1 also: the README's earlier sentence that Sectors 108-110 "decide the case" is qualified in the new block (the lock allows
      PARTIAL, INCONCLUSIVE, INSUFFICIENT and UNAVAILABLE and has no combined decision rule). The abbreviated calibration
      frequencies get the reviewer's sentence that they are not a Sector 108 false-alarm probability or calibrated odds.
    - F3: the reproduction instructions were wrong. Editing embedded paths changes the hashes and the binding refuses. Replaced
      by the reviewer's text.
    - F4: the release names this review and states its limit (no independent rerun of the photometry analysis).
    - The reviewer recommends a later, declared computational reproduction by an independent reviewer. Not decided; the
      author's call. Nothing of the kind has been run.
230. 2026-11-13 21:17 UTC — v1.20 REBUILT locally with F1-F4 (scripts/assemble_v1_20.py, second build; HEAD still 17a66414, nothing committed).
    6 files changed, 12 new, plus MANIFEST_v1.20.md (SHA-256 34336b1ece3c8c3de341d7f0fd52c5c80027d9f0175e8a8664e3cf7ac6d7f026);
    release notes 25e00d0a23b944051fcdd99071b5463d30b292e221f1b8ca20cc39592b5a50d2. New against the first assembly: the reviewer's
    sentences (checked verbatim against the review by the assembler) in RESULT_S108.md, the README block, the scoring README
    note, the registration note and the release notes; reviews_v1_20/ with the review (2 temporary paths redacted) and prompt;
    public log through item 229. The first run of the rebuilt assembler stopped at one of my own assertions before writing
    anything (the check of the F4 sentence did not allow for the link that follows it); assertion corrected, tree was clean.
    Re-check prompt: results/PROMPT_recheck_v1_20.txt. CITATION date-released is still 2026-11-13.
231. 2026-11-13 21:49 UTC — v1.20 PUBLISHED (first test result: TIC 317134140 Sector 108, PARTIAL).
    - Re-check results/RECHECK_v1_20.md (SHA-256 1c587bfb46edfa2d...): "publish these bytes as v1.20", F1-F4 resolved, 18/18
      manifest hashes, verdict conditional on publication on 2026-11-13 UTC. Limits: no assembler, scorer or FITS access in the
      re-check; author attestations not independently proven.
    - Author's go by question tool ("Publish now"). Before the commit: UTC date 2026-11-13, manifest 34336b1e... and release
      notes 25e00d0a... equal to the reviewed hashes, 18/18 manifest entries re-hashed, origin/main at 17a66414.
    - Commit 896692ee58df80ff05bd552e155db379c0a8e04a (2026-11-13T21:49:10Z), tag v1.20, GitHub release published
      2026-11-13T21:49:16Z. Zenodo archived it automatically: DOI 10.5281/zenodo.24208367 (record 24208367, created
      2026-11-13T21:49:21Z; ZIP 10,799,643 bytes, md5 4d3246f47195071b9f4462079cd4e4bb). The Zenodo ZIP was not compared with the tag.
    - Not in v1.20 (next public log / release): items 230-231 and the re-check report with its prompt.
    - Open: S109 selection check due no later than 2026-11-20T19:54:46Z; S110 checks from 2026-11-26 04:15 UTC; the reviewer's
      recommended later computational reproduction is undecided (author's call).
232. 2026-11-13 21:53 UTC — Exploratory, post-outcome look at Sector 108 of TIC 317134140 DECLARED before any analysis.
    - The author asked what can be done with what we have; I proposed (1) why 20 events were ineligible, (2) the 1.1467-d peak,
      (3) an on-target check with the S108 target-pixel file. The author answered "go" and then "3 too" (explicit go for the
      target-pixel download, S108 only).
    - Plan file results/exploratory_317134140_S108/PLAN.md, SHA-256 07c490b3e9a69399eea0e3846da4bd318588775dc356940ee4cd03029cbf6b2e, written before
      the light curve is opened again and before the target-pixel file is downloaded. It fixes the quantities, the frozen
      ephemeris (no refit), a reproduction gate, and the sensitivity of the odd/even and centroid checks.
    - The S108 outcome of record (PARTIAL) cannot change. No lock, config, scorer or prediction file changes. S109 and S110 stay
      unexamined. This is not the independent reproduction the reviewer recommended.
    - v1.20's "no additional photometric analysis is reported" was true at publication (2026-11-13T21:49Z) and is superseded
      from this item on.
233. 2026-11-13 21:56 UTC — Exploratory, post-outcome look at S108 of TIC 317134140 DONE (plan of item 232; local only, not reviewed).
    Report results/exploratory_317134140_S108/REPORT.md; hashes in SHA256.txt there. Script scripts/exploratory_317134140_S108.py
    (run started 2026-11-13 21:55 UTC, one run) plus a quality-flag addendum script.
    - Gate: the locked functions reproduce the result of record exactly (11,862 cadences, 28/48, 206.336 +- 54.987 ppm, same
      three BLS peaks). Same author and machine: not an independent reproduction.
    - Item 1: 19,702 rows; 1,227 without time, 5,132 without corrected flux (QUALITY 4096: 3,507; 128: 648; 32768: 537; 0: 421),
      1,118 edge-trimmed, 363 TOI mask; 60 % kept, with gaps of 1.9 d and 3.6 d. Of the 20 ineligible events 12 are dominated by
      missing corrected flux, 3 by missing time stamps, 3 by edge trim, 2 by the TOI mask (30 would be eligible without it).
    - Item 2: nearest grid point to P has SDE 4.68 (22nd of 5,541 grid points; best within 0.5 %: 5.24, 9th). At 2P: SDE 2.0.
      The 1.1467-d peak's 21 transit times lie next to frozen ODD-epoch times, offset -0.21 h to +1.24 h across the sector.
      Odd 250 +- 65 ppm, even 167 +- 63 ppm, difference 0.9 sigma: no parity difference detected.
    - Item 3: S108 target-pixel file downloaded once (SHA-256 fd96a0c06789a693..., 48,268,800 bytes). Centroid shift 0.098 mpx,
      1.5 sigma. Flux-loss centroid 0.56 px from the target (errors 0.15/0.17 px), within the on-target calibration range; not
      evidence of an off-target source and not proof of on-target, as declared in advance.
    - Deviations are listed in the report. Flag meanings were not looked up. The outcome of record is unchanged.
    - Data statement, scoped: for S108 of this star the s_lc.fits and now the s_tp.fits have been downloaded and analysed. No S109
      or S110 data of this star have been downloaded or opened.
234. 2026-11-14 00:24 UTC — Exploratory S108 report sent for external review; no release assembled.
    - After my summary of item 233 the author answered "Go". I had offered two courses (addendum in the next release after an
      auditor check, or keep it local until Sector 109 is scored) and recommended the second. I read "Go" as: start the auditor
      check, which both courses need. Whether and when to publish stays the author's decision.
    - Self-check before the prompt: PLAN.md 07c490b3... as in item 232; the seven SHA256.txt entries match; scorer f3f55c0d...,
      lock 58df3645..., S108 config b4f091bc..., result bc62b249..., acquisition ff320218... and the light curve cea2619b...
      unchanged; public_release clean at 896692ee; no Sector 109 or 110 file of this star exists in the workspace.
    - Prompt results/PROMPT_review_exploratory_S108.txt (SHA-256 28aef33eb2a05fe4306e90448182753250a2a1fcc43f55bf30702d16b8eadd05). The reviewer may hash the two
      S108 FITS files but not open them or run the scripts: this is not the independent computational reproduction, which stays
      undecided. The prompt asks how the three v1.20 statements now out of date (20 events unexamined; no fold or centroid
      test; target-pixel file not downloaded) should be handled by dated appended notes.
    - Correction to my chat summary (not to the report): I said 15 of the 20 lost events "fall in those two holes". The report
      lists four runs without corrected flux, two of them outside the kept range; the tally is 12 no corrected flux, 3 no time
      stamp, 3 edge trim, 2 TOI mask.
    - No assembler for the next release is written until the review is back (the date is now 2026-11-14 UTC).
235. 2026-11-14 01:56 UTC — Review of the exploratory S108 report received ("fix first", F1-F10); corrections note written; item 233 corrected.
    - Review results/REVIEW_exploratory_S108.md (SHA-256 cdd0d385e8fad66f67ff4b115466d0328ec77f1e42c3a0bfbf59150619f452ba). It read sources,
      saved outputs and figures and hashed the two FITS files; it ran no script and is not an independent computational
      reproduction. It finds the gate, hashes, locks and the PARTIAL result of record unchanged, and says the addendum may be
      published after the corrections and need not wait for Sector 109.
    - Corrections note results/exploratory_317134140_S108/CORRECTIONS_AND_COMPLETION_2026-11-14.md (SHA-256
      9ef32a244346a1fa54ba11f32fd0bff2443e9ee1a33f28e9ca632861280ac12a), written from the saved JSONs only; no photometry opened, no script run.
      REPORT.md is unchanged (1e28db50...). I confirmed the reviewer's numbers against report.json and quality_addendum.json.
    - Dated corrections to item 233 (the item itself stands as written):
      - "the 20 ineligible events are data gaps" overstated it. They fail the locked eligibility rules through both data
        availability and the fixed processing: dominant removal stage nonfinite corrected flux or uncertainty 12, no
        finite-time rows 3, edge trim 3, TOI mask 2. 17 have no kept cadence within +-0.75 h, 15 none within +-3 h.
      - "At 2P: SDE 2.0" is the grid point nearest 2P (1.143457 d, 0.024 % below 2P).
      - "no parity difference detected" and "0.9 sigma": the 90 ppm is a quadrature approximation that neglects covariance;
        the ratios are nominal. No compelling parity contrast is established.
      - "errors 0.15/0.17 px" are x and y coordinate scatters from 200 independent-pixel Gaussian perturbations, not bootstrap
        or radial errors; "within the on-target calibration range" is withdrawn (the earlier offsets are examples).
      - Departure not listed in the report: edge trimming is applied after the finite/quality selection, not before as in
        scripts/vet.py; equivalence was not established, so S108 position values are not strictly comparable with earlier ones.
      - QUALITY values of the remaining 19 rows listed; flag meanings added from the reviewer's documentation lookup.
      - Not retained by the script: the full periodogram arrays and the per-event counts without the TOI mask.
    - Not done, each would need its own declaration and the author's go: a paired-shift odd/even null, a re-run testing the
      trim order, the independent computational reproduction.
    - Nothing assembled or published. Open decision for the author: publish the addendum now (v1.21, after an auditor re-check
      of the exact bytes) or with the Sector 109 result.
236. 2026-11-14 01:59 UTC — v1.21 PLAN (exploratory S108 addendum), written before the assembly. Local build only; nothing is published without the author's go.
    - After item 235 the author wrote "So? Nothing else?". I read it as a wish to carry on, not as a publication decision. A
      local build is reversible; the publish question will include "hold until Sector 109 (discard the build)".
    - Contents, following the form recommended in results/REVIEW_exploratory_S108.md:
      - scoring_317134140_s108_s110/exploratory/S108/: README, PLAN.md, REPORT.md (original bytes as prefix, SHA-256
        1e28db50..., plus a dated status note), report.json, quality_addendum.json, both figures, run.log, SHA256.txt, the
        corrections and completion note of 2026-11-14, and the two scripts as run. No FITS file.
      - reviews_v1_21/: the review of the exploratory report and its prompt; the v1.20 re-check (one temporary path redacted)
        and its prompt, which v1.20 could not carry.
      - Dated notes appended to RESULT_S108.md (reviewer's paragraph; published v1.20 text stays a byte prefix; local copy
        kept identical) and to the scoring README; a README block; CITATION 1.21 dated 2026-11-14; public log through this
        item; manifest; release notes.
    - Statements of v1.20 that are now dated and get a pointer: "why 20 ... has not been examined", "No figure, fold, centroid
      test or other periodogram ... is reported", "the target-pixel file was not [downloaded]", and "no additional photometric
      analysis is reported" (README block and RESULT). They were true at v1.20 publication.
    - No lock, config, scorer, validator, prediction CSV or result of record changes (asserted by the assembler). scripts/vet.py
      is already public and identical (65a81ff5...).
    - Then: auditor re-check of the exact bytes, including an F1-F10 content check of the corrections note, with a verdict
      conditional on publication on 2026-11-14 UTC.
237. 2026-11-14 02:02 UTC — v1.21 ASSEMBLED locally (scripts/assemble_v1_21.py, SHA-256 939bd0505993cf9ce35d0f6900f8758c2c8787d90ff7f858618a5659618cbae2; HEAD still 896692ee, nothing committed).
    - 5 files changed, 16 new, plus MANIFEST_v1.21.md (SHA-256 fa6c7d6a992b99cab48f7522c054965d06194639f00ec480becf675d4dd7f829); release notes
      c51189e2a496d9dc79beda9384d813b324e5564cf50c837acf5bdd8eb7ff4539. Public log through item 236.
    - The first run of the assembler stopped at one of my own assertions (I expected one temporary path in RECHECK_v1_20.md;
      there are two). It had created only the two new untracked folders; no tracked file and no local file had been changed.
      Removed with git clean, assertion corrected, second run completed. Self-check: appended notes are suffixes of the v1.20
      text, relative links resolve, local and public RESULT_S108.md are identical (bbfc39bb...).
    - Re-check prompt results/PROMPT_recheck_v1_21.txt (SHA-256 ed6b1e636e995afa4ec830b8955c6eb88850ec4f558187af6fe433308c36e32e): content check of the corrections
      note against F1-F10 and the exact bytes; verdict conditional on publication on 2026-11-14 UTC.
    - If the author decides to hold until Sector 109, the build is discarded (git checkout/clean; local RESULT_S108.md restored
      from tag v1.20).
238. 2026-11-14 03:16 UTC — v1.21 PUBLISHED (exploratory addendum, TIC 317134140 Sector 108; PARTIAL unchanged).
    - Re-check results/RECHECK_v1_21.md (SHA-256 c3ccebd9a7189abbc1cc54246e8eaebe502398023ceb20fc940be0c162db795d): "publish these bytes as
      v1.21", F1-F10 resolved by corrections, disclosures and withdrawals (not by new calibration or reproduction), 21/21
      manifest hashes, verdict conditional on publication on 2026-11-14 UTC. Limits: no assembler, script, scorer or FITS access.
    - Before the re-check arrived the author pasted the earlier "fix first" verdict again; no re-check file existed, so nothing
      was done until the report was there.
    - Author's go by question tool ("Publish now"). Before the commit: UTC date 2026-11-14, manifest fa6c7d6a... and release
      notes c51189e2... equal to the reviewed hashes, 21/21 manifest entries re-hashed, origin/main and HEAD at 896692ee.
    - Commit efc6b62818757edd24e13f34fe2a47eea60a18b8 (2026-11-14T03:15:46Z), tag v1.21, GitHub release published
      2026-11-14T03:15:50Z. Zenodo archived it automatically: DOI 10.5281/zenodo.24211761 (record 24211761, created
      2026-11-14T03:15:55Z; ZIP 10,928,845 bytes, md5 4dc1e94ece90f3a992bf5abe840c874a). The Zenodo ZIP was not compared with the tag.
    - Minor imprecisions the re-check lists without requiring a rebuild, recorded here as dated qualifications:
      - item 236 said "one temporary path redacted"; there are two (item 237).
      - the corrections note's "Every number here comes from" the two JSONs is too sweeping: the 4,280 of Sector 98 comes from
        the earlier vetting report, and the bin and perturbation counts are settings in the script.
      - "error <= 0: none" counts removals at that stage of the ordered accounting, not all error values; the cluster rule
        joins rows at most 0.05 d apart.
      - the exploratory README's SDE "4.7 to 5.2" summarizes nearby grid points, not one measurement at fixed P.
    - Not in v1.21 (next public log / release): items 237-238 and the re-check report with its prompt.
    - Open: S109 selection check due no later than 2026-11-20T19:54:46Z; S110 checks from 2026-11-26 04:15 UTC; the independent
      computational reproduction is undecided (author's call).
239. 2026-11-14 15:04 UTC — S109 selection check for TIC 317134140: NONE.
    - Asked for by the author ("run"). Record results/selection_records/317134140/S109/sel_20261114T150448Z.json (SHA-256
      e664775728a30716352053aafe383adcae35db8e6644023272cb890628303d33), query 2026-11-14T15:04:48.752292Z, no observations, no products, status NONE.
      Metadata query only; no photometry downloaded or opened.
    - Interval since the previous S109 check (2026-11-13T19:54:46Z): 19 h 10 min. Next S109 check due no later than
      2026-11-21T15:04:48Z. S110 checks start 2026-11-26 04:15 UTC.
240. 2026-11-14 15:11 UTC — The auditor verified item 239 (message relayed by the author, no report file): the S109 record
    sel_20261114T150448Z.json reports NONE at 15:04:48 UTC with no observations or products, its SHA-256 matches item 239, and
    the next deadline is 2026-11-21T15:04:48Z. The auditor states it accessed no photometry.
241. 2026-11-16 04:08 UTC — DDT REPLY for TIC 80387959, relayed by the author (text pasted; sender, date and DDT number not given).
    - Content: the proposal was reviewed. The target "is to be observed during an additional 3 sectors (112-114) as requested".
      It "had already been planned for inclusion in the Sector 111 targets based on prior analyses". TESS data are not
      proprietary and the author is welcome to analyse any target.
    - Consequences:
      - 2-min cadence is granted for Sectors 112-114. With the existing Sector 111 listing, all four requested sectors are
        covered.
      - This settles the open question of items 202-203: the Sector 111 listing does NOT come from the author's DDT. The
        mission had planned it already, "based on prior analyses" (not specified). My "very probably the author's DDT" of
        item 202 was wrong.
      - The reply names no DDT number and does not mention TIC 120517801, which was not in the request.
    - Not verified independently: the S112-S114 2-min target lists are not posted yet (HTTP 404 at the last checks). Listing
      is confirmed only when those lists appear; under the designation rule the published lists decide, not this message.
    - Unchanged: no Sector 111 or later data of TIC 80387959 or 120517801 are downloaded or opened. The scoring of
      TIC 80387959 for Sectors 111-114 is not locked yet; it should be frozen before any of those data exist at MAST.
    - I contacted nobody. Whether to answer the office is the author's decision.
242. 2026-11-16 04:13 UTC — Rest of the DDT reply (item 241), relayed by the author. It is signed by the mission's Principal Investigator.
    - The office requests that any publication related to these observations acknowledge (1) the TESS mission and its DDT
      program, and (2) the specific use of AI in developing the proposal and in the data analysis, "including the version
      number and AI vendor's name".
    - State of our public wording: releases say "Analysis with Claude (Anthropic) under the author's direction"; no model
      version is given. That does not meet (2) for future publications on the Sector 111-114 data.
    - Model identifiers recorded in the two local session files of this workspace (first entries 2026-10-17 and 2026-10-22):
      claude-opus-5-5, claude-fable-5-1, claude-fable-5-2 (vendor Anthropic). The proposal was written within the first of
      them (claude-opus-5-5 and claude-fable-5-1 recorded there). Not established from these files: which model wrote which
      part; any work done outside this workspace; the version of the external auditor (OpenAI Codex) and of the monitoring bot.
      The author must confirm those.
    - Proposed, not done: an acknowledgement section for the next release and for the future S111-S114 lock and results.
      Nothing published is edited.
243. 2026-11-16 13:37 UTC — Monitoring report of 2026-11-16 (pasted by the author) and my own orbit-table check.
    - Orbit table fetched 2026-11-16 13:37 UTC (HTTP 200, Last-Modified 2026-11-16 05:06:43 GMT), saved as
      results/orbit_table_snapshots/TESS_orbit_times_lastmod_2026-11-16.csv (SHA-256
      b15ae6e0dcbc28722312efdc464f734a7878886e268286cf0a6d5290048500ba). Against the 2026-11-11 copy the data rows differ by exactly one added row:
      112,235,2026-12-29 03:50:00,2027-01-03 23:10:00 (orbit 235, second segment). The comment line now reads
      "# Created 2026-11-16 by roland". Sector 111's last End of Orbit is still 2026-12-22 08:30:00; Sector 112 is the last
      sector listed and only orbit 235 of it is listed, so the Sector 112 end is not published yet (the table must list
      Sector 113). No designation snapshot is due before 2026-12-22 08:30 UTC.
    - Reported by the bot, not re-checked by me: release note DRN 145 for Sector 107 is listed (tess_sector_107_drn145_v01.pdf,
      page Last Modified 2026-11-12 14:39). Not downloaded or read; as with DRN 144 (items 207-208) reading it needs the
      author's go. It is a sector-wide document, not photometry. It bears on TIC 24526743 and 160330868 (S107 tests).
    - Also reported, no change: QLP S106-S121 404; SPOC S107 manifest without 24526743 or 160330868; S108 manifest unchanged;
      S109-S114 manifests 404; S111 2-min list unchanged (80387959 listed); other target lists 404; DDT pages unchanged
      (highest rows 099 and 102, no row naming the author or 80387959, although the office's reply of item 241 grants
      S112-S114); TOI and CTOI unchanged for the watched TICs.
    - The bot's statement that S108 "lists 317134140, light curve not retrieved" refers to the bot; the S108 files of this
      star are held and scored here (items 224-238).
244. 2026-11-16 15:51 UTC — DRN 145 (Sector 107 data release notes) read with the author's go ("Yes"): text only (pdftotext), no figures, no photometry.
    File results/s107_drn145/tess_sector_107_drn145_v01.pdf, 1,848,885 B, Last-Modified 2026-11-11 14:25:21 GMT, SHA-256
    0eb0a443508a67e7f2586f75f3949599762e62eed03c3eb9f42e4bf258180492; dated October 1, 2026; downloaded 2026-11-16 15:51 UTC.
    - Timing: no clock, time-stamp or barycentric-correction issue is mentioned.
    - Data loss: none beyond the routine downlink pauses (0.62 d in total). 28.07 d of science data collected. No recorder
      overflow or safe mode is mentioned (Sector 106 lost 2.39 d).
    - Segments (UTC / TJD): 225a 2026-08-09 14:01:09 (4262.08493) to 08-16 10:53:09 (4268.95437); 225b 08-16 15:55:09
      (4269.16409) to 08-23 18:19:08 (4276.26409); 226a 08-23 23:21:08 (4276.47381) to 08-31 01:03:08 (4283.54464); 226b
      08-31 05:55:08 (4283.74742) to 09-07 06:33:08 (4290.77381).
    - Pointing: second full sector on ACS 5.11. Correlated pointing excursions near the end of each half-orbit. SPOC put
      Manual Exclude (QUALITY bit 8) on 2.03 d: excursions > 3 arcsec and cadences within 30 min of a reaction-wheel-1
      frequency crossing. This is less than in Sector 106 (3.39 d), where wheel speed above 15 Hz was also excluded. It is
      SPOC's flagging; how QLP treats these cadences is unknown until QLP S107 exists.
    - Other: 13,000 2-min and 2,159 20-s targets; 846 TCEs on 623 targets (aggregate numbers only). CBVs: CCD grouping on
      cameras 1-3, per CCD on camera 4. The notes say the flagging approach "may continue to evolve".
    - Bearing: the S107 tests of TIC 24526743 and 160330868 (QLP product; scoring needs the author's go). No forecast of
      eligible events was made from these segment times; none was asked for. The locked rules and configs are unchanged, and
      the scorer uses the QLP file's own gaps and flags.
245. 2026-11-16 15:51 UTC — The author reports that the reply to the DDT office (items 241-242) has been sent. Time of sending, recipients
    and final text not given to me; I sent nothing.
    - My draft, offered earlier in this session: thanks; a commitment to acknowledge the TESS mission and its DDT program and
      to state the AI use with vendor and model versions (Claude Opus 5.5, Claude Fable 5.1, Claude Fable 5.2, Anthropic);
      two questions (the DDT program number to cite; whether Sectors 112-114 are at 2-minute cadence); and a sentence that the
      scoring rules for these sectors will be fixed and published before the data are released. Whether the sent text equals
      the draft is not known to me.
    - If that last sentence was sent, it is a written commitment: the S111-S114 scoring lock of TIC 80387959 must be frozen
      and published before those data exist at MAST (Sector 111 observations start 2026-11-26; SPOC light curve expected
      about mid-January 2027).
    - Awaited: the office's answer (DDT number, cadence).
246. 2026-11-16 18:30 UTC — The author confirms ("yes") that the reply to the DDT office was sent as drafted, including the sentence that the
    scoring rules for Sectors 111-114 will be fixed and published before the data are released. I also take the "yes" as the
    go to start drafting the S111-S114 scoring lock for TIC 80387959 (local draft, for external review; nothing is frozen or
    published without the author's go).
247. 2026-11-16 18:30 UTC — CORRECTION to items 241, 245 and 246: the S111-S114 scoring of TIC 80387959 IS ALREADY LOCKED AND PUBLISHED.
    - I wrote in items 241, 245 and 246 (and told the author, and put into the draft reply) that this scoring "is not locked
      yet" and must still be frozen. That was wrong. It was locked on 2026-10-25 15:14:04 UTC and published in v1.19
      (items 199-200; public_release/scoring_s111_80387959_120517801/; locks LOCK_2026-10-25_S111_QLP.json and
      LOCK_2026-10-25_S111_SPOC.json; Zenodo 10.5281/zenodo.23644746), before any Sector 111 data exist. It also covers
      TIC 120517801 (S111-S113). I found this when I looked for a template before drafting; no draft was started.
    - Cause: I relied on a sentence in the 317134140 scoring README written at v1.18 ("The S111 tests ... are not in this
      release") and on a session summary, and did not check the log or the release tree.
    - The reply sent to the DDT office says the rules "will be fixed and published before the data are released". That
      commitment is already met; the sentence understates what exists and is not false. No correction to the office is needed.
    - What does remain for these sectors: the product of record is decided by the first complete designation snapshot after
      each sector's published end (TIC on the 2-min list means SPOC, otherwise QLP), recorded in the hash-chained ledgers
      results/s111_ledgers/. First S111 snapshot due from 2026-12-22 08:30 UTC. With the DDT grant, SPOC is the expected
      route for S111-S114, to be confirmed by the published lists, not by the office's message.
    - The acknowledgement requested in item 242 concerns publications; it does not touch the lock.
248. 2026-11-16 18:55 UTC — The mission's DDT page now lists the author's programme as DDT 104 (checked at the author's request).
    - tess.mit.edu/science/ddt/ fetched 2026-11-16 18:55:16 UTC (HTTP 200), copy results/ddt_page_snapshots/
      science_ddt_20261116T185516Z.html, 159,985 B, SHA-256 26399c8b25b82e7bf4733c17b6f2a25067a507dc811b2d88617e4ff1eb3a1076.
    - Row: DDT 104 | PI Fernando Molina | "Observation of TIC 80387959, a T=10.5 K dwarf with a 2.4 Re transiting-planet
      candidate" | cadence 2m | 1 target | active: yes.
    - The page now runs to DDT 107 (103 to 107 are new since the bot's check at 13:32 UTC today, when the highest was 102).
    - This answers both questions of the reply sent today (item 245): the programme number is DDT 104 and the cadence is
      2 minutes. The page gives no sectors; the office's message (item 241) says Sectors 112-114.
    - Still to be confirmed by the published lists: the star on the S112-S114 2-min target lists (the designation rule uses
      those lists only).
249. 2026-11-19 15:12 UTC — Bot report of 2026-11-19 (relayed by the author): the public DDT list now carries DDT 104; I checked it.
    - Bot (13:33-13:34 UTC): tess.mit.edu/public/DDTs/DDT_list.html runs to DDT 107 (was 099), footer "Last updated: Thu 19 Nov
      2026 12:02:39 AM EST"; the DDT 104 target list lists TIC 80387959; no other DDT 100-107 list does. All other checks
      unchanged: QLP S106-S110 absent; SPOC S107 manifest without 24526743 and 160330868; S108 manifest still lists 317134140;
      S109-S114 manifests 404; S111 v1 2-min list unchanged (80387959 on it, 120517801 not); no new TOI or CTOI.
    - My own fetch, 2026-11-19 15:11:39 UTC, metadata only, both HTTP 200:
      results/ddt_page_snapshots/public_DDT_list_20261119T151139Z.html, 37,041 B,
      SHA-256 4a4afa15fdb8091396cf184573095668af0fa434e8002fac47a7f0325862637c (same footer; row 104 | Fernando Molina | 2m | 1);
      results/ddt_page_snapshots/public_DDT104_CTL_09.01_20261119T151139Z.csv, 522 B,
      SHA-256 cdc865da49b17a714a5a59972fec2c6194cef051aa25fa1043ce26de4db5c1a1 (header: DDT 104, cadence 2m, 1 target; single
      row TIC 80387959, priority 1.0).
    - Effect on the locked S111+ scoring: none. Under the locked rule the DDT lists carry no sector and never affect the
      designation; the product of record is decided only by the per-sector 2-min lists in the first complete snapshot after
      each sector's published end. The DDT listing makes SPOC the expected route for S112-S114; it is not the record.
    - Two points in the bot's text not taken over: it says the science-page rows were first seen on Nov 17, while my saved copy
      shows DDT 104 on 2026-11-16 18:55 UTC (item 248); and its TOI line is garbled ("TIC 3172021-03-02"), read as
      TOI-2514.01 on TIC 317134140, unchanged.
250. 2026-11-19 15:12 UTC — Selection check, TIC 317134140 Sector 109: NONE.
    - results/selection_records/317134140/S109/sel_20261119T151140Z.json, query 2026-11-19T15:11:40.436476Z, no observations,
      no products, SHA-256 32fb9a73516d1973352716af7137fbcf0b4f481bb44930a23dd9b2f7a57b4b7d. Previous check 2026-11-14T15:04:48Z
      (item 239), 5.0 days earlier. Metadata query only; no photometry accessed.
    - Next S109 check due no later than 2026-11-26T15:11:40Z. Sector 110 checks start 2026-11-26 04:15 UTC.
251. 2026-11-19 15:16 UTC — AI versions for the acknowledgement (item 242): the auditor's answer, relayed by the author.
    - The auditor reports, each line marked "verified" by itself from its session metadata: vendor OpenAI; interface the Codex
      agent in the ChatGPT desktop app, version 26.1103.60933 (build 25894); configured model ID gpt-6-astra at its latest turn;
      earlier entries of the same session also record gpt-6-luna and gpt-6.1-sol; other sessions unknown; reasoning effort
      high (global default xhigh). Local record: results/ai_versions/auditor_reported_2026-11-19.txt. Not checked by me.
    - Still missing: the monitoring bot's answer. Which model wrote which review is not established by this answer.
252. 2026-11-19 15:16 UTC — DECLARATION, before either job is run. The author asked (2026-11-19: "yes both") for (A) a computational
    reproduction of the Sector 108 result of TIC 317134140 and (B) a Sector 107 eligibility forecast from DRN 145.
    (A) Re-execution of the locked computation, by the same operator (me) on the same machine as the run of record. It is NOT
        the independent reproduction recommended in results/REVIEW_v1_20.md section 5; that needs the auditor, and a prompt
        results/PROMPT_reproduction_S108.txt will be written for it. It is a reproducibility check, not a second observational
        test, and cannot replace the outcome of record (PARTIAL, results/test_317134140/S108/result_S108.json,
        SHA-256 bc62b2495c66...).
        - Inputs, unmodified, hashes checked today before this item (all equal to the lock and the result of record): scorer
          f3f55c0d..., config b4f091bc..., lock 58df3645..., prediction CSV 63e98fc8..., validator f3bca692..., the local file
          of record cea2619b... (no new download, no acquire). Environment as recorded: Python 3.12.15, numpy 2.5.4,
          scipy 1.18.1, astropy 8.0.2 (wotan 2.0 to be confirmed by the scorer's own software field).
        - One run: python -I scripts/prereg_spoc_317134140.py --config configs/conformance/317134140_spoc_S108.json
          --lc <file of record> --out results/reproduction_317134140_S108/rerun_result_S108.json. Then the validator, stage
          result, on the new output (it only reads). Nothing under results/test_317134140/S108/ is written.
        - Comparison rule, fixed now: every field of the new JSON equal to result_S108.json, with no exempt field (the result
          has no time or path field); file byte identity is also reported. Any difference, exception, INVALID_INPUT or REFUSED
          is kept and reported as it is, with no second run. The in-sample re-scores and the 196 lock tests are not repeated.
    (B) Descriptive forecast of eligible predicted events in Sector 107 for TIC 24526743 and TIC 160330868 (QLP tests,
        configs <TIC>_S107.json). NO Sector 107 photometry is read; no rule, config or evaluator changes; the scorer will use
        the QLP file's own gaps and flags. QLP s0107 does not exist yet: https://archive.stsci.edu/hlsps/qlp/s0107/ answered
        HEAD 404 at 2026-11-19T15:15:58Z (s0105: 200); no local Sector 107 file of either star exists.
        - New script scripts/conformance_s107_forecast_drn145.py, modelled on the published Sector 106 one (not edited): the
          same seven gap templates (QLP QUALITY==0 gap patterns of S68, S69, S96, S105 of the Sector 106 test targets), the
          evaluator's edge_trim and coverage, the frozen predicted times (status "prediction", sector 107), 200 s cadence.
          Case a: each template mapped onto the Sector 107 orbit-table breaks. Case c: the DRN 145 segment times alone.
          There is no case b (DRN 145 reports no gap inside a segment).
        - Not modelled: the 2.03 d of SPOC Manual Exclude (DRN 145 places them "near the end of each half-orbit" without times;
          QLP's treatment is unknown), barycentric correction, any clock or noise issue. No SNR is given: there is no published
          Sector 107 noise figure and choosing a design sector now would be a new choice. Counts only.
        - The result is compared with the published advance statement (item 166 S2: 160330868 S107 expected INSUFFICIENT);
          agreement or disagreement is reported, nothing is changed.
    Neither job is published now. Both go to the next release as dated notes after the auditor's check and the author's go.
    RESULT_S108.md ("one locked scoring run", "none has been made or decided") keeps its bytes; a dated note will follow.
253. 2026-11-19 15:18 UTC — Results of the two jobs declared in item 252. Nothing published.
    (A) Re-execution of the locked S108 computation (same operator, same machine; NOT the independent reproduction): one run,
        2026-11-19 15:16:36-15:16:38 UTC. Output results/reproduction_317134140_S108/rerun_result_S108.json is BYTE-IDENTICAL
        to the result of record (SHA-256 bc62b2495c66d18c86ec5078f44abb14d965d9f2ff7dc3c02e2742d46d316b54; 22 of 22 fields
        equal; PARTIAL). Validator stage result: BOUND. No exception or refusal. Records: rerun.log (79a76a13...),
        comparison.json (2032984f...), README.md. results/test_317134140/S108/ untouched (file times unchanged). It shows the
        computation is deterministic here; it does not test code, environment or machine independently.
        Prompt for the auditor's independent reproduction: results/PROMPT_reproduction_S108.txt (report expected in
        results/REPRODUCTION_S108_auditor.md). Not sent by me.
    (B) S107 eligibility forecast: scripts/conformance_s107_forecast_drn145.py (b06a31ca...), outputs
        results/s107_drn145/s107_forecast_drn145.csv (05a9895e...) and .txt (02de5812...), note NOTE_S107_FORECAST_2026-11-19.md.
        Orbit-table segments agree with DRN 145 to 0.008 d. Eligible events of 2 predicted:
        - TIC 160330868: 0 with the DRN segments alone and 0 in 7 of 7 templates (epoch 187 is 0.49 d before the end of 225b,
          epoch 188 is 0.07 d before the sector end). Agrees with the published advance statement (expected INSUFFICIENT).
        - TIC 24526743: 2 with the DRN segments alone; templates 1/2/2 (min/median/max); in the three S105 templates epoch 192
          is lost, which would give INSUFFICIENT. Template counts are not probabilities.
        No S107 photometry read; no SNR given; SPOC's 2.03 d Manual Exclude not modelled.
254. 2026-11-19 15:20 UTC — Wording corrections to the write-ups of item 253 (no new run, no output changed).
    - Forecast note: the "2 of 2" of TIC 24526743 is fragile, not the expected case. Epochs 191 and 192 lie 0.85 d and 1.05 d
      after the starts of segments 225b and 226b, inside the 1.5-d trim that applies after a gap longer than 0.5 d; the DRN
      gaps there are 0.21 d and 0.20 d, so about 0.3 d more of unusable QLP data at either break removes that event and gives
      INSUFFICIENT. The unmodelled Manual Exclude time sits near those breaks. No sensitivity case was run.
    - Evaluator check: scripts/prereg_conformance.py has SHA-256 a864b07a..., equal to evaluator_sha256 in both S107 configs;
      the 0.90 / 0.5 / 0.5 thresholds are its own (line 255).
    - Order of item 252 and the run: item 252 is stamped 15:16 UTC and the re-execution started 15:16:36 UTC. That the
      declaration was written first is author-reported; the stamps cannot show it. Both notes now say so.
    - Re-execution README: "deterministic" and "rules out" replaced by "two executions gave identical bytes".
    - Auditor prompt: full validator command added. The prompt permits the auditor a fresh MAST download of the scored S108
      file of TIC 317134140 (same file as the record, to confirm the SHA); sending the prompt is the author's go for that.
255. 2026-11-19 16:04 UTC — The auditor's independent reproduction of S108 (TIC 317134140): PARTIAL reproduced, NOT byte-identical.
    - Report results/REPRODUCTION_S108_auditor.md (SHA-256 2d0d0534e33c0cca5601281924fdd33a9a6267abbd65ed67e2ca35783570f571),
      records results/reproduction_317134140_S108_auditor/. The author sent the prompt (the go for the fresh download).
    - The auditor reports: plan written 15:36:44 UTC; fresh MAST download of the file of record at 15:37:40 UTC, 2,001,600 B,
      SHA-256 equal (cea2619b...); fresh virtual environment with the five recorded versions (not the project .venv), on the
      same computer; one scorer run 15:38:29-15:38:55 UTC, outcome PARTIAL; validator BOUND. Two failed attempts before
      (package install and download, DNS in its sandbox) are kept; no second scorer run.
    - Comparison with the result of record: 20 of 22 top-level fields and 49 of 56 leaves exactly equal. Seven floating-point
      leaves differ (sigma_ppm and the depth_ppm and sde of the three BLS peaks), by 8.6e-13 to 8.8e-12 in their units.
      depth_ppm, all counts, the peak periods, both clauses and the outcome are exactly equal. Output SHA-256 7ad62764...
      The declared exact comparison therefore does not pass; the published precision and the outcome are reproduced. I
      re-derived the comparison from the two JSON files: same seven leaves, largest difference 8.8e-12.
    - Possible leads named by the auditor, not a demonstrated cause: Numba 0.68.1 in its environment against 0.68.0 in the
      project .venv, and a newer astropy-iers-data. The five-version record in the result is not a complete dependency lock.
      Nobody decides which unrounded value is right; nothing is re-run to chase equality.
    - The result of record is unchanged and remains the outcome of record. My re-execution (item 253) stays byte-identical;
      that does not remove the auditor's seven differences.
    - S107 forecast, the auditor's check: the eligibility counts are confirmed (DRN case recomputed with synthetic times;
      template cases rebuilt from the rounded gap summaries only; the script itself was not run). Three wording corrections
      requested and made in the note (new SHA-256 in the note's last section; first version adef4ab4...): "not the expected
      case" replaced by "a fragile conditional scenario, not an established expectation"; timing basis named for the distances
      to segment ends (epoch 188: 0.05987 d before the DRN end, 0.06811 d before the orbit-table end); orbit-table agreement
      quoted as about 0.00824 d.
    - CORRECTION to item 252(B): "there is no published Sector 107 noise figure" is false as written. DRN 145 includes SPOC
      noise/precision figures. They do not establish target-specific QLP SAP noise for these two held-out tests, so this
      forecast reports coverage only and no SNR.
    - Nothing published. For the next release: both reproduction records, the forecast note, and dated pointers for the
      historical "no reproduction made or decided" statements; the short account in the auditor's report is the wording to use.
256. 2026-11-19 16:28 UTC — AI versions (item 242): the monitoring bot's answer, relayed by the author; acknowledgement drafted.
    - The bot reports: it identifies itself as "Grok Bot" and cannot name a model vendor (self-reported); bot name "TESS Release
      Watch" read from its own profile file (verified by it, 16:26 UTC); no app version, model name or ID, effort setting, or
      history of earlier runs available to it. Local record: results/ai_versions/bot_reported_2026-11-19.txt.
    - Claude side, from the two local session records: models claude-opus-5-5, claude-fable-5-1, claude-fable-5-2; Claude Code
      application versions 2.1.299 to 2.1.328.
    - Draft for the author's review: results/DRAFT_ACKNOWLEDGEMENTS_v1.22.md (TESS, DDT 104, the three AI systems with what is
      and is not established). The bot's vendor is left for the author to confirm; I do not assert it. Not published.
257. 2026-11-23 13:42 UTC — Bot report of 2026-11-23 (relayed by the author): one new orbit-table row; checked. S109 selection check: NONE.
    - Bot (13:31-13:32 UTC): new row 112,236,2027-01-04 04:10:00,2027-01-10 18:00:00; Sector 111 end unchanged
      (2026-12-22 08:30:00 UTC); Sector 113+ not listed. All else unchanged: QLP S106-S121 absent; SPOC S107 manifest without
      24526743 and 160330868; S109-S114 manifests 404; S111 v1 2-min list unchanged (80387959 on it, 120517801 not); DDT 104
      still listed; no new TOI or CTOI; no new data release note (latest DRN 145).
    - My fetch of the orbit table, 2026-11-23 13:41:55 UTC, HTTP 200, 16,132 B:
      results/orbit_table_snapshots/TESS_orbit_times_fetched_20261123T134155Z.csv, SHA-256
      8ac731f4f63572c8a75e5c49b69dcaf5e0966e1af1b8bc4c9038b924125e1925. Against the 2026-11-16 copy: exactly one added data
      row, as the bot says; footer "Created 2026-11-23". The Sector 112 end is not final yet (second segment of orbit 236
      not listed). No locked cutoff changes: the S111 end is as before.
    - Selection check, TIC 317134140 Sector 109: NONE. results/selection_records/317134140/S109/sel_20261123T134156Z.json,
      query 2026-11-23T13:41:56.488457Z, SHA-256 2a6c80a857532f403320057c3796181d28a271a64446f3ad476e352e9350be11.
      Previous check 2026-11-19T15:11:40Z (item 250), 3.9 days earlier. Metadata only.
    - Next S109 check due no later than 2026-11-30T13:41:56Z. Sector 110 checks start 2026-11-26 04:15 UTC (sector end).
258. 2026-11-23 13:45 UTC — The author states that the monitoring bot's vendor is "Grok Bot" and that nothing more is known. The draft
    acknowledgement (results/DRAFT_ACKNOWLEDGEMENTS_v1.22.md) now gives that name as stated by the author and by the bot, with
    model and version "not available". No company name is added by me.
259. 2026-11-23 13:46 UTC — At the author's request ("models, vendors and that's it") the draft acknowledgement is shortened to the TESS/DDT 104
    thanks and one table of use, vendor and models (results/DRAFT_ACKNOWLEDGEMENTS_v1.22.md). The longer draft is kept as
    results/DRAFT_ACKNOWLEDGEMENTS_v1.22_long_superseded.md. Not published.
260. 2026-11-23 13:50 UTC — Plan for release v1.22, written before assembly. The author found the short acknowledgement "fine now" (2026-11-23);
    I take that as approval of that text and as the go to assemble LOCALLY. Nothing is committed, pushed or uploaded without the
    author's explicit go after the auditor has checked the exact bytes.
    - Content: (1) ACKNOWLEDGEMENTS.md, the approved text (TESS, DDT 104, AI vendors and models; item 242), with a README
      pointer. (2) scoring_317134140_s108_s110/reproduction/S108/: my same-operator re-execution (byte-identical) and the
      auditor's reproduction on the same host (PARTIAL, validator BOUND, not byte-identical: seven floating-point leaves
      differ by at most 8.8e-12), with the auditor's report and records. The auditor's records are public copies: its
      temporary directory paths are redacted and the downloaded FITS is not included. (3) Dated notes appended to
      RESULT_S108.md, the scoring README, the exploratory README and a README block, for the published statements "one locked
      scoring run", "one acquisition" and "none has been made or decided": three executions of the scorer now exist and the
      file was downloaded a second time. (4) monitoring/: the Sector 107 eligibility forecast (note, the version the auditor
      checked, script, outputs), three Sector 109 selection records (all NONE), two orbit-table copies, the DDT 104 target
      list as served, and a status check of the QLP Sector 107 directory made at assembly (HTTP 404 at 2026-11-23 13:49:40
      GMT, results/qlp_s0107_checks/head_20261123T134940Z.txt). (5) reviews_v1_22/: the v1.21 re-check with its prompt, and
      the reproduction prompt. (6) CITATION 1.22, public log items 237-260, manifest, release notes.
    - Forecast note: its last line wrongly called the version with SHA-256 adef4ab4... "the first version". It is the version
      the auditor checked, after the item-254 edits; it was recovered by inverting the item-255 edits (hash confirmed) and is
      published beside the current note. The draft before item 254 is not kept.
    - Not changed (asserted by the assembler): every lock, config, scorer, validator, prediction CSV and the result of record.
      Published text stays as a byte prefix; notes are appended and dated.
    - The public log will carry items 241-246, which quote the DDT office's reply to the author. The signer is not named.
      The author decides on this before publication.
    - The bytes are dated 2026-11-23: the auditor's check and the publication must both happen on that UTC date, or the
      release is rebuilt.
261. 2026-11-23 13:53 UTC — v1.22 assembled locally (not committed, not pushed, not uploaded).
    - scripts/assemble_v1_22.py (SHA-256 3a66bec0d6ddf0a59fe226a6f85afebfd1905e9506a474228b6c96e8c4c9e447). First run at 13:52 UTC
      stopped on my own pre-check before any write (I expected 25 files in the auditor's folder; there are 23); corrected and
      re-run once, successfully. public_release was clean before both runs.
    - 53 files: 7 changed (CITATION.cff, DECISIONS.md, README.md and four appended READMEs/RESULT) and 46 new. Manifest
      public_release/MANIFEST_v1.22.md, SHA-256 96439826c55acdcb971a7cc0f954f23fa7889f21769238b5bd80e5d7298e2d4d; release
      notes zenodo_upload/RELEASE_NOTES_v1.22.md, efcc113b101803f15e999d97ea87d2e45fc4f09290f0bb9680defec0c088fa3b.
    - Self-check: 53 of 53 manifest hashes match; the local RESULT_S108.md equals the public copy; no prediction CSV, lock,
      config, scorer, validator or result of record changed (asserted); scan for session links, addresses, names, temporary
      and private paths passed; the auditor's temporary path redacted in 8 files (16 occurrences); its own hash list matches
      all its original files.
    - Public log: items 237-260. This item and later ones go to the next release.
    - Next: the auditor's check of these bytes (results/PROMPT_recheck_v1_22.txt, report expected in results/RECHECK_v1_22.md),
      then the author's go. Both must happen on 2026-11-23 UTC or the release is rebuilt.

262. 2026-11-23 15:45 UTC — v1.22 PUBLISHED.
    - Auditor's check of the assembled bytes: results/RECHECK_v1_22.md (SHA-256 2efc6c59dd158af82e2df57f29bbfce3e8071f0dfd61f9a03d7b38c1b392c419),
      verdict "publish these bytes as v1.22", conditional on publication on 2026-11-23 UTC. Two non-blocking wording
      observations, for future text: (1) the exploratory README's appended note says "Nothing in this exploratory folder is
      changed" although the README itself gained that note; meant: the exploratory scientific artifacts are unchanged.
      (2) item 255 says the forecast note's new SHA-256 is in its last section; the last section gives the older checked
      version (adef4ab4...), the current hash is in the v1.22 manifest.
    - Author's go: asked with the question tool after the verdict, naming that items 241-246 quote the DDT office's reply;
      answer "Publish now".
    - Before publishing: UTC date 2026-11-23; manifest 96439826... and release notes efcc113b... unchanged; origin/main at
      efc6b628; QLP s0107 directory still HTTP 404 (Date: Mon, 23 Nov 2026 15:43:46 GMT;
      results/qlp_s0107_checks/head_20261123T154346Z.txt, d59bbeb0194433f03e0a5bab8a8a8b80f2192ab14696b38e5749e7be195b51ee).
    - Departure, stated: the publish command included an inline re-check of all manifest hashes; that check crashed on a
      parsing error of mine (it misread the manifest table) and the shell did not stop, so the commit, tag, push and release
      went ahead without it. Checked immediately afterwards with a corrected parser: 53 of 53 manifest hashes match the
      committed tree, working tree clean. The auditor had verified the same 53 before. No bytes were affected.
    - Published: commit ab7493277b8f261fab9dc68dd4dcc665d68425fb (54 files: 53 + manifest), tag v1.22, GitHub release
      https://github.com/fergmolina/tess-transit-candidates/releases/tag/v1.22, Zenodo 10.5281/zenodo.24471113
      (publication date 2026-11-23, archive md5 a34e28f9ae0e2c1dacd48bf8f7e41301). Commit without session link.
    - Public log now through item 260. The next release starts at item 261 and should carry RECHECK_v1_22.md with its
      prompt.

263. 2026-11-25 16:19 UTC — Observation, metadata only. The S112 2-min target list all_targets_S112_v1.csv is published.
    - The monitoring bot reported it (pasted by the author 2026-11-25: "80387959 ON 2-MIN LIST (all_targets_S112_v1.csv)"),
      and I checked it independently at 2026-11-25T16:19:20Z: HTTP 200; header "Full target list for orbit 235, sector 112 /
      Created Mon Nov 23 23:16:28 EST 2026 / Concatenation of GI astero exo bright DDT ppas spm1 GI2 exo2 lists"; 12,268
      TICIDs; copy results/target_list_observations/all_targets_S112_v1_fetched_20261125T161920Z.csv, SHA-256
      2b1d71c573959891648a5b1b8f6e1e1027c509294a7cdee482ca7f5b8e32f7b1.
    - TIC 80387959 IS listed (camera 3, CCD 4, Tmag 10.52). TIC 120517801 is NOT listed.
    - S112 v2 and the S113 and S114 lists: HTTP 404 at the same time.
    - Effect on the locked S111+ scoring: none yet. As for S111 (item 201), this is an early observation, not the
      designation. Under the v1.19 rule the product of record for S112 is fixed by the first complete snapshot at or after
      the published end of S112, which the orbit table does not give yet (orbit 236 has only its first segment, item 257).
      If 80387959 is still listed then, SPOC is its product of record for S112, and 120517801 stays QLP. The bot's wording
      "affects which product is the record for S111+" is too broad: this list concerns S112 only, and S111 is decided by
      its own snapshot from 2026-12-22 08:30 UTC.
    - No photometry was accessed.

264. 2026-11-30 13:58 UTC — Selection checks for TIC 317134140 (one of them LATE), and the orbit table's S112 end. Metadata only.
    - S109: NONE. results/selection_records/317134140/S109/sel_20261130T135708Z.json (SHA-256
      28f862e66cc05a5b93e252b3935fca250fa9f3f21eeeae85dd0bfeb932afebe6), query 2026-11-30T13:57:08.609754Z.
    - DEPARTURE, stated: the S109 monitoring schedule was not met this time. The checks at 2026-11-23T13:41:56.488457Z and
      2026-11-30T13:57:08.609754Z are 7 days 00:15:12.121297 apart, exceeding the locked weekly interval by 00:15:12.121297.
      Both retained records are NONE. This does not establish continuous unavailability or exclude an intervening replaced
      delivery. The records, selection rule and cutoff are unchanged. No retrospective check is claimed or possible.
      Cause: the checks run only when the author opens a session; the due time (item 257, and the published monitoring
      README) was known, no session was open between 2026-11-25 16:19 UTC and 2026-11-30 13:56 UTC, and on 2026-11-25 I
      noted the due time without making a check. From now on I make the due checks at every session, not only near the
      limit. This is the second late interval of this lock (the first: S108, v1.19.2 correction C1).
    - S110: first check, NONE. results/selection_records/317134140/S110/sel_20261130T135709Z.json (SHA-256
      5a3b64461da4737792629ba800da35538ac4bb95e7236abce3fa097b248dbf07), query 2026-11-30T13:57:10.020612Z, that is
      4 d 09:42:10 after the sector end at which the locked rule starts the weekly checks (2026-11-26 04:15:00 UTC);
      within the first week.
    - Two earlier attempts at 13:56 UTC made no query and wrote no record: one refused by the tool (I passed a directory as
      output), one failed on import (system Python without astroquery). The records above use the project environment,
      astroquery 0.4.11, as before.
    - Next checks due no later than 2026-12-07T13:57:08Z (S109) and 2026-12-07T13:57:10Z (S110).
    - Orbit table (bot report pasted by the author 2026-11-30, checked independently): header "Created 2026-11-30"; against
      the 2026-11-23 copy the only change is one added row, 112,236,2027-01-10 23:00:00,2027-01-17 16:35:00. Copy
      results/orbit_table_snapshots/TESS_orbit_times_fetched_20261130T135731Z.csv, SHA-256
      d25d7a896fc63e7c82e2015ebf166aae72511e629e211ef25bb7029c6980f66d. Published end of S112: 2027-01-17 16:35 UTC. S111
      end unchanged (2026-12-22 08:30 UTC). No S113 row yet. The S112 designation snapshot is therefore due from
      2027-01-17 16:35 UTC, under the tool's completeness conditions; the S111 one from 2026-12-22 08:30 UTC as before.
    - No photometry was accessed.

265. 2026-11-30 14:31 UTC — Selection checks, TIC 317134140, metadata only (made at session start, as decided in item 264). S109: NONE,
    sel_20261130T143132Z.json (f39c2b86d16ef023a06beb6b95c22128553d670f94bf5b6f716ce6169d555c45), query
    2026-11-30T14:31:33.111042Z. S110: NONE, sel_20261130T143137Z.json
    (5485e6607ce36725e8b2dfd0e2aff13427395296cbc6209a5c3517dc5cb2d4f6), query 2026-11-30T14:31:37.303285Z. Next due no
    later than 2026-12-07T14:31:33Z (S109) and 2026-12-07T14:31:37Z (S110).

266. 2026-12-04 21:45 UTC — TIC 317134140 Sector 109: SELECTED. Metadata only; nothing downloaded or opened.
    - The monitoring bot reported a SPOC S109 listing seen 2026-12-04T13:32:04Z (pasted by the author; availability only).
    - My locked selection check, query 2026-12-04T21:44:53.683736Z: status SELECTED, exactly one candidate,
      tess2026277215959-s0109-0000000317134140-0311-s_lc.fits (obsID 455722745, SPOC, prvversion spoc-6.1.1-20261030,
      size 1,955,520 bytes, t_obs_release MJD 61377.0, pipeline field 0311). Record
      results/selection_records/317134140/S109/sel_20261204T214453Z.json, SHA-256
      1904554ecaa7498251131d4f78582a27fd12daa6e442758132a5edde60bbac99. Previous check 2026-11-30T14:31:33.111042Z (NONE),
      4 d 07:13:20 earlier; within the weekly interval. Before the S109 cutoff (2027-02-28T18:55Z). Under the lock this is
      the first eligible selected release and is never replaced by a later one. S109 monitoring ends with this record.
    - The record is by my check, not by the bot's sighting: the bot's time is not part of the selection record.
    - S110: NONE. sel_20261204T214505Z.json (93c6faf14c3147a16195c29351a83a488132499d1c15d0d9b98be5d4fc7f9880), query
      2026-12-04T21:45:05.171928Z. Next S110 check due no later than 2026-12-11T21:45:05Z.
    - Acquisition and scoring of S109 need the author's go; asked now.

267. 2026-12-04 21:48 UTC — TIC 317134140 Sector 109: author's go, and run plan declared BEFORE the file is downloaded.
    - The author answered "Go: download and score" (question tool, after item 266). The go covers the S109 s_lc.fits only:
      not the target-pixel file, not S110, no auditor re-execution yet, no publication.
    - Environment (.venv): Python 3.12.15, numpy 2.5.4, scipy 1.18.1, astropy 8.0.2, astroquery 0.4.11, numba 0.68.0; as
      for S108.
    - Pre-checks on this machine, before any S109 data: validator stage pre BOUND and stage selection BOUND with config
      317134140_spoc_S109.json (15ee54949875d1b6f5b8e9026916921d82d984d59649adc0db4cfe4f44e32ffd, equal to the published
      copy) and lock 58df3645...; scripts/test_317134140_lock.py 196/196 (logs/test_317134140_lock_20261204_precheck.log;
      two earlier invocations of mine stopped on usage errors before testing anything: missing arguments, then a
      non-fresh directory); --insample-check re-runs of S6, S87, S98, S107 in the scratchpad are byte-identical to
      results/conformance_317134140/insample_v1.3b_S*.json (PARTIAL, INCONCLUSIVE, PASS, PARTIAL). Scorer f3f55c0d...,
      selection tool 600e9504..., validator f3bca692... as locked. The public manifest tesscurl_sector_109_lc.sh names
      0000000317134140 once.
    - Plan, each step once:
      (1) spoc_selection.py acquire --selection results/selection_records/317134140/S109/sel_20261204T214453Z.json
          --out-dir results/test_317134140/S109/lc --record results/test_317134140/S109/acquisition_S109.json
      (2) python -I scripts/prereg_spoc_317134140.py --config configs/conformance/317134140_spoc_S109.json --lc <that file>
          --out results/test_317134140/S109/result_S109.json   (no --insample-check)
      (3) validate_nonclock_inputs.py --lock configs/conformance/LOCK_2026-10-24_317134140.json --stage result with the
          config, selection, acquisition, light curve and result.
      Full output goes to logs/score_317134140_S109_20261204.log.
    - Failure rule: the FITS is opened by nothing but the scorer until the result is bound. On an exception, INVALID_INPUT
      or REFUSED at any step I stop, keep every file and report to the author; no re-run, edit or workaround.

268. 2026-12-04 21:48 UTC — TIC 317134140 Sector 109 SCORED: outcome PARTIAL (locked scorer v1.3, one run, result bound). Local only; not published.
    - Acquisition 2026-12-04T21:48:21.108846Z: tess2026277215959-s0109-0000000317134140-0311-s_lc.fits, 1,955,520 bytes (as in
      the selection record), SHA-256 ff23e2451a07453880be2c632a1126d64a8d43bfb832d48bb0ba9557afd98aa1. Acquisition record
      results/test_317134140/S109/acquisition_S109.json (ab408b436d66c256b3c4398e49d423ff536869ffaaaabc99e3db937af8c83e10).
      Header: PROCVER spoc-6.1.1-20261030, DATA_REL 147, DATE 2026-11-19, camera 2, CCD 2.
    - Scorer run started 21:48:21Z, once, without --insample-check. Result results/test_317134140/S109/result_S109.json
      (SHA-256 2f44635d8fa6c51a7e54f88792f6231f08052cbb9112b13dc5888b3738e618f3). validate_nonclock_inputs.py --stage result:
      BOUND (lock 58df364513d9d2bd). Full output: logs/score_317134140_S109_20261204.log
      (4693da8d9ccb7f10e3f421660d9214741d13110d78f24be63b53cd3f42c06520). Each of the three planned steps ran once, rc 0.
    - Clause A: A_CONSISTENT. Depth 207.1 ppm, random-phase sigma 63.8 ppm (depth/sigma 3.24; nominal 1.96-sigma interval
      82.0 to 332.2 ppm, overlapping the frozen band 145-225 ppm). 25 of 47 predicted events eligible; 200 shifts.
      10,964 cadences after preprocessing; 451 removed by the TOI-2514.01 mask.
    - Clause B: B_NOT_TOP3. Top 3 blind BLS peaks: 0.99025 d (SDE 5.79), 0.57536 d (SDE 4.76), 4.28798 d (SDE 4.72). None is
      within 0.1 % of 0.5718634 d. The second peak is 0.61 % from the frozen period, outside the locked tolerance; it does
      not count. alias_hits is empty.
    - Outcome by the ordered rule: PARTIAL (exactly one of A_CONSISTENT / B_TOP3). Per the lock: only PASS meets both frozen
      clauses; PARTIAL is not a confirmation. Same outcome and clause values as S108 (item 226). The depth/sigma ratio and
      the 1.96-sigma interval are nominal: no established coverage, not a significance claim.
    - Data statement, scoped: for S109 of TIC 317134140, only the selected s_lc.fits was downloaded, and it was opened only
      by the locked scorer and the validator. No target-pixel file. No S110 data of this star were downloaded or opened.
      (The 2026-10-20 erratum on the unopened 206620592 S106 cutout is unaffected.)
    - The result files and the light curve are set read-only. Nothing else has been run on the S109 file.
    - Next: S110 selection check due no later than 2026-12-11T21:45:05Z. Publication of the S109 result (with items 261-268,
      including the late S109 check of item 264 and RECHECK_v1_22.md) needs assembly, auditor check and the author's go. An
      auditor re-execution and any exploratory look at S109 are separate decisions of the author.

269. 2026-12-04 21:50 UTC — Auditor re-execution of the S109 scoring: declared. The author asked for the auditor's prompt after item 268,
    which I take as the go for an independent computational reproduction of the Sector 109 result, as for Sector 108
    (item 252). Prompt results/PROMPT_reproduction_S109.txt (SHA-256 263a386d7fe6fbcd3f8a6d535e2487fe3a9d5a6f28333fa159bfdf9c6e8759af); report expected in
    results/REPRODUCTION_S109_auditor.md, records under results/reproduction_317134140_S109_auditor/. It asks for a fresh
    environment and a fresh MAST download if possible, one run to a new output, a field-by-field comparison, and a check of
    items 264-268 against the retained files. It is a reproducibility check, not a second observational test; the outcome
    of record stays the run of 2026-12-04. No same-operator re-execution has been made; the run of record is the only
    execution so far.

270. 2026-12-04 22:28 UTC — Auditor's computational reproduction of the S109 scoring received: results/REPRODUCTION_S109_auditor.md (SHA-256
    86ef06d81afad9f56bfa76554c8521d332b44016524ededa609f231c03948dbd), records under
    results/reproduction_317134140_S109_auditor/. The result of record (2f44635d...) and the light curve (ff23e245...) are
    unchanged (hashes re-checked).
    - The auditor's short account, quoted: "On 2026-12-04, the Codex auditor independently downloaded the same Sector 109
      light curve and verified its original SHA-256. One execution of the unchanged locked scorer in a fresh environment
      matching the recorded software versions, including Numba 0.68.0, returned PARTIAL; the binding validator returned BOUND.
      Exact equality was not achieved: seven floating-point leaves differed by at most 4.54 × 10⁻¹² in their respective units,
      while all counts, peak periods, clauses, the stacked depth and the outcome agreed exactly. The original result remains
      the outcome of record. This is a same-host computational reproduction, not another observational test or an independent
      implementation."
    - The seven leaves are sigma_ppm and the depth_ppm and sde of the three BLS peaks, as for S108. Its output SHA-256 is
      638d326dfed88a8eccc42a9191c89ad544001d06a1a2cb0dfabc46c1e664b18e. This time Numba matched (0.68.0), so the Numba
      version difference named as a possible lead after S108 (item 255) does not explain differences of this kind. The
      cause is not established.
    - CLARIFICATION to item 264, in the auditor's words: "The two unsuccessful preparatory command batches each attempted
      S109 and S110, for four failed selector invocations in total. Two refused existing output directories and two failed
      on the missing astroquery import; none issued a MAST query or wrote a record."
    - QUALIFICATION to items 267-268, accepted: my shell wrapper for the run stopped on non-zero return codes of the
      acquisition and the scorer, but did not test the scorer's output label before validating, and did not stop on a
      failed validator return code. The scorer exits 0 also for INVALID_INPUT and REFUSED, so the wrapper did not fully
      enforce the failure rule stated in item 267. It did not matter in this run (output PARTIAL, validator BOUND, rc 0).
      For S110 the wrapper will stop and keep outputs on those labels and on a failed validator. No locked code changes
      and no re-run of S109.
    - Also noted from the report: the precheck log logs/test_317134140_lock_20261204_precheck.log holds only the
      successful run (my two earlier usage errors overwrote into the same file name and are evidenced only in the session
      record); the order "plan before download" rests on local session time stamps (21:48:04.934 plan command, 21:48:14.885
      run command), not on a public time stamp; t_obs_release 61377.0 is 2026-12-03 and is not proof of first availability.
    - To carry into the public account: the late check (item 264), the failed exact comparison, two complete S109 scorer
      executions and two successful light-curve downloads now exist, PARTIAL is not a confirmation, nominal error figures.
    - S110 selection check at 2026-12-04T22:28:27.017380Z: NONE (sel_20261204T222826Z.json,
      f02b1562e82c6a064cf4c269a5075da066e4a8d5c0ab18e84c7da479bf678027). Next due no later than 2026-12-11T22:28:27Z.

271. 2026-12-04 22:32 UTC — Author said "do it" to my recommendation: assemble v1.23 with the Sector 109 result, and set up a scheduled
    check. Plan for v1.23 (LOCAL assembly; publication needs the auditor's check of the exact bytes and the author's go).
    - Content: (1) scoring_317134140_s108_s110/results/S109/: RESULT_S109.md (new note, written today, SHA-256 in the
      manifest), result_S109.json, acquisition_S109.json, the scoring log and the pre-check log. (2) reproduction/S109/: the
      auditor's report and public copies of its records (temporary paths and the name of the local session file redacted;
      no FITS), with a README. (3) Dated notes appended to the scoring README, the monitoring README and the registration
      of TIC 317134140; a README block; CITATION 1.23. (4) monitoring/: the S109 selection records of 2026-11-30 (two) and
      2026-12-04 (SELECTED), the four S110 records, the orbit table of 2026-11-30, the S112 2-min target list as observed on
      2026-11-25, and QLP directory status checks. (5) reviews_v1_23/: the v1.22 re-check (temporary paths redacted) with
      its prompt, and the S109 reproduction prompt. (6) Public log items 261-271.
    - Stated in the public text: the late weekly check (item 264) with the count clarification of item 270; the wrapper
      qualification (item 270); the failed exact comparison; that two sectors with the same outcome are separate results
      with no combined rule; PARTIAL is not a confirmation; nominal error figures.
    - Not included: any exploratory look at S109 (none has been made; my recommendation is one declared analysis after
      S110). No lock, config, scorer, validator, prediction CSV or earlier result changes.
    - QLP status at assembly: s0106 and s0107 directories, results/qlp_s0106_checks/head_20261204T223202Z.txt and
      results/qlp_s0107_checks/head_20261204T223202Z.txt.
    - The bytes are dated by the UTC day of assembly; if publication slips to another UTC day the release is rebuilt.

272. 2026-12-04 22:39 UTC — v1.23 ASSEMBLED locally (scripts/assemble_v1_23.py, SHA-256 6e8731308af35b81224a2c5c27f9051a39aa6bb232f56c98d3de19b4789b7d75; public_release HEAD still ab749327, nothing committed).
    - Three runs of the assembler, stated: (1) stopped on an assertion of mine before any write (it looked for the word FAIL
      in the pre-check log, where test names contain it); (2) assembled 67 files, which I discarded unpublished after my own
      review, for three points: the cause of the late check was stated as fact in the monitoring README (now author-reported,
      with the missed opportunity of 2026-11-25); the release notes said QLP Sectors 106 and 107 were "not available" (now:
      the directories answered HTTP 404); and RESULT_S109.md names the published design-sector files for the training
      re-runs, which I had compared only with the local copies (now compared and asserted: byte-identical). public_release was
      reset to v1.22 and results/vet/317134140/PREREGISTRATION.md restored from v1.22 before (3), the build that stands.
    - 67 files: 6 changed (CITATION.cff, DECISIONS.md, README.md, monitoring/README.md, the scoring README, the registration
      of TIC 317134140) and 61 new. Manifest public_release/MANIFEST_v1.23.md, SHA-256 1bd810444d7d5b3168b7f13db8694e4be40b2e5c092f9654bac6687ae5219cc4; release notes
      zenodo_upload/RELEASE_NOTES_v1.23.md, a417e9a6c029b4f20880b9bfd6c465750d2dcf83230bdfc66ffdb2c55f6db37f. RESULT_S109.md a7cfd0b5dc2484274b4dfdcd8d8f1516a947230b4315df2939380f24620a6879.
    - Self-check: 67 of 67 manifest hashes match; the public copies of the S109 result bind under the public lock and
      validator (BOUND); no prediction CSV, lock, config, scorer, validator, S108 result or published record changed
      (asserted); scan for session links, addresses, names, temporary and private paths passed before and after writing.
      Redactions in the auditor's records: its temporary path in 18 files (46 occurrences) and the file name of my local
      session record in author_journal_check.json. That file publishes time stamps, line numbers and command excerpts from
      the local session record; read in full, nothing private found; named to the author in the go question.
    - Public log: items 261-271. This item and later ones go to the next release.
    - Next: the auditor's check of these bytes (results/PROMPT_recheck_v1_23.txt, SHA-256 5b9b6a472da51159aaed67233af07e40f678e996dd0b5290c200ca84a94b961a; report expected in
      results/RECHECK_v1_23.md), then the author's go. Both must happen on 2026-12-04 UTC or the release is rebuilt.
    - Scheduled check: not created yet at this time; see the next item.

273. 2026-12-04 22:39 UTC — Scheduled Sector 110 selection check created (the author's "do it", item 271). A recurring job in the current
    working session (id 3547cbfa), every second day of the month at about 10:17 local time; first run reported for Dec 5
    10:47 local. It runs spoc_selection.py select for TIC 317134140 Sector 110 (metadata only), logs the record, and on
    SELECTED, AMBIGUOUS or INCOMPLETE stops and asks the author: no acquisition, no download. Limits, stated: the job lives
    only in this session (it is gone if the session ends), runs only while the session is idle, and expires after 7 days.
    It is a backup, not a replacement for a check at every session; the next check stays due no later than
    2026-12-11T22:28:27Z regardless. A record it writes after the v1.23 assembly is not in v1.23.

274. 2026-12-05 15:47 UTC — Scheduled Sector 110 selection check for TIC 317134140 (job 3547cbfa, item 273), metadata only: status NONE (no candidates). query_utc 2026-12-05T15:47:12.681148Z; record results/selection_records/317134140/S110/sel_20261205T154712Z.json, SHA-256 8e8bddee13baef4de0f13f35c17dd0fa85357e3fa4be8b22bcf62d197b32f245. Interval since the previous check (2026-12-04T22:28:27Z): about 17 h 19 min. Nothing acquired, downloaded or opened.
    - Next Sector 110 check due no later than 2026-12-12T15:47:12Z.
    - v1.23: the assembled bytes are dated 2026-12-04 UTC and were not published on that date (no results/RECHECK_v1_23.md;
      public_release HEAD still ab749327, the assembly uncommitted). By item 272 they must be rebuilt with the new date
      before any auditor check. This record is not in that assembly; a rebuild should include it.

275. 2026-12-07 14:55 UTC — Sector 110 selection check and the orbit table's first Sector 113 row. Metadata only; no photometry accessed.
    - TIC 317134140 Sector 110: status NONE. query_utc 2026-12-07T14:55:08.207319Z; record
      results/selection_records/317134140/S110/sel_20261207T145508Z.json, SHA-256
      110c33e891d75010ab1ada927178b51f92c94aef7ddc13cd62958bd2d229b878. Previous check 2026-12-05T15:47:12Z (item 274).
      Next due no later than 2026-12-14T14:55:08Z.
    - Orbit table (bot report pasted by the author 2026-12-07, "orbit table lists Sector 113"; checked independently): my fetch
      at 2026-12-07 14:55:15 UTC, HTTP 200, 16,324 B, Last-Modified 2026-12-07 05:09:17 GMT, footer "Created 2026-12-07":
      results/orbit_table_snapshots/TESS_orbit_times_fetched_20261207T145515Z.csv, SHA-256
      5d573246801cbac19fe410683d9924c747ccbcb4dc16961ba551ccbcd4910490. Against the 2026-11-30 copy:
      (a) one added row, 113,237,2027-01-17 21:35:00,2027-01-23 21:45:00: the first segment of orbit 237. It gives the start
      of Sector 113, not its end; the S113 designation snapshot has no due time yet.
      (b) four rows that were all labelled 102,215 (2026-03-27 to 2026-05-04) are replaced by six rows: 102/215 (two
      segments, with a new break 2026-04-02 11:25 to 13:00), 102/216 (two segments, new break 2026-04-15 15:05 to 20:05)
      and 103/217 (two segments). Sectors 102-103 are past sectors and are not test sectors of any lock here; I have not
      checked whether any earlier note of this project used the old labels of those rows, and no conclusion is drawn.
    - Ends unchanged: S111 2026-12-22 08:30 UTC, S112 2027-01-17 16:35 UTC.

276. 2026-12-07 14:56 UTC — v1.23 REBUILD PLAN (the author's "continue", 2026-12-07, after my note that the 2026-12-04 assembly is stale). The assembly of item 272 was dated 2026-12-04, was never sent to the auditor (no results/RECHECK_v1_23.md) and was not published; by item 272 it is rebuilt, not reused.
    - Steps: public_release reset to v1.22 (ab749327; uncommitted changes and untracked files of the old assembly removed);
      results/vet/317134140/PREREGISTRATION.md restored from v1.22; the old release notes deleted; scripts/assemble_v1_23.py
      edited and run with the date of the day. The old prompt is kept as
      results/PROMPT_recheck_v1_23_superseded_20261204.txt; a new results/PROMPT_recheck_v1_23.txt is written after the build.
    - Changes against the 2026-12-04 assembly, all additions: the Sector 110 records of 2026-12-05 and 2026-12-07 (items 274,
      275); the orbit table of 2026-12-07 (item 275: first Sector 113 row; Sectors 102-103 rows relabelled); new QLP status
      requests of today, s0106 and s0107 directories, both HTTP 404 (Date: Mon, 07 Dec 2026 14:56:06 GMT;
      results/qlp_s0106_checks/head_20261207T145606Z.txt and results/qlp_s0107_checks/head_20261207T145606Z.txt, both SHA-256
      4937dbb186df651c5e19853eff38bc28fffbde2765995dc77292da374d629f94; status requests only); public log items 261-276
      instead of 261-271; the release notes say that the release was first assembled on 2026-12-04 and rebuilt.
    - Unchanged: RESULT_S109.md (a7cfd0b5...), the result, the auditor's records, every lock, config, scorer, validator and
      prediction file. No exploratory look at Sector 109. No Sector 110 data.
    - Then: self-check, the auditor's check of the exact bytes, the author's go, all on the same UTC day, or rebuild again.

277. 2026-12-07 14:57 UTC — v1.23 REBUILT locally per item 276 (scripts/assemble_v1_23.py, now SHA-256 290147b4cfae9464280343eaed7851e628608c669141fc28641890498b212d19; one run, no stop; public_release HEAD still ab749327, nothing committed).
    - 72 files: 6 changed, 66 new (the 67 of item 272 plus two Sector 110 records, the orbit table of 2026-12-07 and two QLP
      status checks). Manifest public_release/MANIFEST_v1.23.md, SHA-256
      b1e7a83ff45dfe7906335091f5f5ef2f00e5fbd035292146d544d1a8654ba5d3; release notes zenodo_upload/RELEASE_NOTES_v1.23.md,
      9d16c6276827ab9dd2aae0d5f935b42e9335bbd15cbce51343fd51329d02617c. RESULT_S109.md unchanged (a7cfd0b5...).
    - Self-check: 72 of 72 manifest hashes match; manifest set equals git changed + untracked; local and public registration
      of TIC 317134140 equal; the assembler's own assertions (public copies BOUND, no locked file changed, scans, orbit-table
      differences row by row) passed. Public log: items 261-276.
    - Note: item 274 gave the interval between the checks of 2026-12-04 and 2026-12-05 as "about 17 h 19 min"; from the
      records it is 17 h 18 min 45 s, printed in the release as 0 d 17 h 18 min (truncated).
    - Prompt for the auditor: results/PROMPT_recheck_v1_23.txt, SHA-256 dda8cdb810c8802cbb88f6fc30bdcc27ec4abbf6e2811e74e1da1afdfbd71ab8. Report expected in
      results/RECHECK_v1_23.md. The check and the author's go must both happen on 2026-12-07 UTC or the release is rebuilt.

278. 2026-12-07 15:00 UTC — Corrections after my review of the rebuild, before the prompt went to the auditor. The release bytes of item 277 are unchanged.
    - Correction to item 276: "all additions" is inexact. The rebuild also replaced text of the 2026-12-04 assembly: the date
      mark of every dated note, the CITATION date and the manifest header; "last NONE at" and "next check is due" for Sector
      110; "first four" to "first six" checks with two more intervals; the QLP sentence; "There is no Sector 113 row yet" to
      "That copy has no Sector 113 row"; the range 261-271 to 261-276; the counts in the manifest header. None of that
      assembly was ever published. Item 276 is in the public log of v1.23 as written; this correction goes to the next
      release unless the auditor asks for it in this one.
    - The prompt of item 277 (dda8cdb8...) was rewritten before use: build history as four runs, the list above, the interval
      note of item 277, and that the scheduled check may add a record during the audit. Prompt now SHA-256
      b10ce429d2a9d89e212c94695333673cb17012f798611f652e09c4b6f8e05356 (results/PROMPT_recheck_v1_23.txt).
    - Kept for the record in results/v1_23_build_history/: the assembler as run on 2026-12-04 (SHA-256 6e873130..., as in
      item 272), its diff against the current assembler (612267c8...), and the four training-sector re-run outputs of
      2026-12-04 that the assembler compares (the assembler itself still reads them from the session's temporary folder).

279. 2026-12-07 15:23 UTC — Auditor's re-check of the assembled v1.23 received: results/RECHECK_v1_23.md (SHA-256 8c4b1ecede49e02009d8d7079dc1c41b17883aba2b7a3d3c919807079bc62d5c). Verdict: "publish these bytes as v1.23", for publication on 2026-12-07 UTC.
    - Two minor, non-blocking observations, both for the next release: (1) item 276's "all additions" is inaccurate (local
      correction, item 278; the auditor's wording: "The rebuild added the listed records and also updated dates, counts,
      monitoring deadlines and descriptive wording; the scientific records were unchanged."); (2) the short wrapper summaries
      (result note, READMEs, release notes) name the missing scorer-label guard but not that the wrapper "also did not stop
      on a failed validator return code"; public item 270 and the auditor's report carry both.
    - The auditor states what it did not do (no assembler, scorer or validator run; no FITS read; no MAST query) and that the
      four runs and resets are a retained build account, not events it witnessed.
    - Checked before asking the author: UTC date 2026-12-07; manifest b1e7a83f... and release notes 9d16c627... unchanged;
      72 of 72 manifest hashes match; public_release HEAD and origin/main both ab749327 after a fetch.

280. 2026-12-07 17:57 UTC — v1.23 PUBLISHED on GitHub (second test result: TIC 317134140, Sector 109, PARTIAL). Author's go: asked with the question tool after the verdict of item 279, naming the late check, the wrapper gap, author_journal_check.json (excerpts of the local session record), public items 261-276 with the discarded 2026-12-04 build, and the two non-blocking wording points; answer "Publish now".
    - Commit 90765ecda97d63e02b161ffc007fb1dffb2fddc5, tag v1.23, release
      https://github.com/fergmolina/tess-transit-candidates/releases/tag/v1.23. The publish command tested the UTC date
      (2026-12-07), the manifest and release-notes hashes and origin/main (ab749327) first, and chained every step so that a
      failure would stop it; none failed.
    - Verified afterwards from a fresh clone of the tag: 72 of 72 manifest hashes match, manifest b1e7a83f..., HEAD 90765ecd;
      the commit message has no session link.
    - Zenodo: the v1.23 record had not appeared at the first query (latest still v1.22, 10.5281/zenodo.24471113); DOI to be
      logged when it does.
    - For the next release (public log starts at item 277): results/RECHECK_v1_23.md with both prompts (the superseded one
      and the one used), item 278's correction to item 276, the validator-return-code sentence for the wrapper summaries.

281. 2026-12-07 17:57 UTC — Scheduled Sector 110 selection check for TIC 317134140 (job 3547cbfa), metadata only: status NONE (no candidates). query_utc 2026-12-07T17:57:55.702634Z; record results/selection_records/317134140/S110/sel_20261207T175755Z.json, SHA-256 d98e2d0564a2222259e9ff6abb77802ef16c8410205e139e307ee11bbbe2c70a. Previous check 2026-12-07T14:55:08Z (item 275). Nothing acquired, downloaded or opened.
    - Next Sector 110 check due no later than 2026-12-14T17:57:55Z.
    - This record was made after v1.23 was published (item 280) and is not in it; it goes to the next release.

282. 2026-12-07 18:16 UTC — Zenodo: no v1.23 record yet. The GitHub release was published at 2026-12-07T17:57:01Z; queries of the Zenodo records API by concept DOI up to 18:16:15 UTC and again at the time of this item return v1.22 (10.5281/zenodo.24471113) as the latest version. One request to the concept-DOI page returned HTTP 504 at about 17:59 UTC. Cause not established (Zenodo delay or a failed GitHub hook). Nothing re-triggered; no second release or tag made. Polling continues; the author can see the hook's status on Zenodo's GitHub settings page.

283. 2026-12-07 19:15 UTC — Zenodo: still no v1.23 record at 2026-12-07 19:14:54 UTC, 78 minutes after the GitHub release (polled once a minute from 18:16; latest version still v1.22). Earlier releases appeared within minutes. A failed or dropped GitHub hook is now the likelier explanation; not established. Polling stopped. Nothing re-triggered. Any retry (Zenodo's own re-sync, or a manual upload of the tag's archive as a new version) is a publication step and needs the author's go; the GitHub release v1.23 (commit 90765ecd) stands as published.

284. 2026-12-07 20:23 UTC — Author's decision on the missing Zenodo record, and the plan for v1.23.1. Asked what "rebuild it" should produce (v1.23 is published on GitHub and its bytes cannot be rebuilt), the author chose a new follow-up release, v1.23.1, over a manual Zenodo upload of v1.23 and over waiting.
    - Zenodo at 2026-12-07 20:23:51 UTC: latest version still v1.22 (10.5281/zenodo.24471113). No v1.23 record 2 h 25 min or more after the
      GitHub release. Cause not established.
    - Sector 110 selection check for TIC 317134140 made at this session, metadata only: status NONE. query_utc 2026-12-07T20:23:50.169568Z;
      record results/selection_records/317134140/S110/sel_20261207T202350Z.json, SHA-256
      57c3f8748084dbf390e10ddb9c652cccacdc839c00bfb83f3d672b07914630da. Next due no later than seven days after that time.
    - v1.23.1, documentation only: a correction file for v1.23 (item 276's "all additions"; the wrapper summaries lack the
      validator return code; the truncated/rounded interval; v1.23 has no Zenodo record at the time of writing); the auditor's
      re-check of v1.23 with the prompt used and the superseded prompt; dated notes appended to the scoring README and the
      monitoring README; a README block; the two Sector 110 records made after v1.23; public log items 277-284; CITATION
      1.23.1. No result, result note, lock, config, scorer, validator, registration or prediction file changes; v1.23 is
      preserved. Publishing it sends a new release event to Zenodo; whether Zenodo archives it is not known in advance, and
      v1.23 keeps no DOI of its own unless Zenodo catches up.
    - Then as usual: self-check, the auditor's check of the exact bytes, the author's go, all on the same UTC day.

285. 2026-12-07 20:26 UTC — v1.23.1 ASSEMBLED locally per item 284 (scripts/assemble_v1_23_1.py, SHA-256 fb01c3d589d8acb9a9c028c794a9073306cb9673d02307c8315206f991f1052b; one run, no stop; public_release HEAD still 90765ecd, nothing committed).
    - 11 files: 5 changed (CITATION.cff, DECISIONS.md, README.md, monitoring/README.md, the scoring README) and 6 new (the
      correction file results/corrections/CORRECTION_v1.23_2026-12-07.md, SHA-256
      0b91b8e0347df559a7a453065cad339b493079e4fc2c88f584a817ba9031dddb; RECHECK_v1_23.md with three temporary paths redacted;
      the two prompts; the Sector 110 records of 17:57:55 and 20:23:50 UTC). Manifest public_release/MANIFEST_v1.23.1.md,
      8388c34d84c27d4c53c57af94d7056422b527b86786d07df64613d452d9629eb; release notes zenodo_upload/RELEASE_NOTES_v1.23.1.md,
      076425e2353bc2891be7bd5e9af448a4d810e0ae4676afd3d58067a185625f92.
    - Self-check: 11 of 11 manifest hashes match; manifest set equals git changed + untracked; every other file of the v1.23
      tree byte-identical (asserted against the tree); the two quotation blocks verbatim in the auditor's re-check; scans
      passed. Public log: items 277-284.
    - Next Sector 110 check due no later than 2026-12-14T20:23:50Z.
    - Prompt for the auditor: results/PROMPT_recheck_v1_23_1.txt, SHA-256
      797b438280c181e75740cf517dd32386301ce7866c192745a7d35e347ae755ef; report expected in results/RECHECK_v1_23_1.md. The
      check and the author's go must both happen on 2026-12-07 UTC or the release is rebuilt.

286. 2026-12-09 15:47 UTC — Scheduled Sector 110 selection check for TIC 317134140 (job 3547cbfa), metadata only: status NONE (no candidates). query_utc 2026-12-09T15:47:12.583376Z; record results/selection_records/317134140/S110/sel_20261209T154712Z.json, SHA-256 7d588298367e76310fa0fcef5205aae667ecbc36bcc50055a805d00bf203f7ec. Previous check 2026-12-07T20:23:50Z (item 284). Nothing acquired, downloaded or opened.
    - Next Sector 110 check due no later than 2026-12-16T15:47:12Z.
    - v1.23.1: the assembly of item 285 is dated 2026-12-07 UTC and was not published that day (no
      results/RECHECK_v1_23_1.md; public_release HEAD still 90765ecd, the assembly uncommitted). It is stale and must be
      rebuilt with a new date before any auditor check; this record is not in it.
    - Zenodo at 2026-12-09 15:47 UTC: latest version still v1.22 (10.5281/zenodo.24471113); no v1.23 record two days after
      the GitHub release. Nothing re-triggered.

287. 2026-12-10 14:36 UTC — Sector 110 check, Zenodo status, and the v1.23.1 REBUILD PLAN. The author asked "publish it?" on 2026-12-10. The assembly of item 285 cannot be published: it is dated 2026-12-07, was never sent to the auditor and is stale (item 286). It is rebuilt today, then goes to the auditor and to the author for the go, as for every release.
    - TIC 317134140 Sector 110, metadata only: status NONE. query_utc 2026-12-10T14:35:45.437662Z; record
      results/selection_records/317134140/S110/sel_20261210T143545Z.json, SHA-256
      63b0f30b409e1d80f657a1fc5b18e59356dfd55a95ed457fc7af0a8bcfc72737. Next due no later than 2026-12-17T14:35:45Z.
    - Zenodo at 2026-12-10 14:35:48 UTC: latest version still v1.22 (10.5281/zenodo.24471113). No v1.23 record almost three
      days after the GitHub release. Cause not established; nothing re-triggered.
    - Rebuild: public_release reset to v1.23 (90765ecd), the old release notes deleted, scripts/assemble_v1_23_1.py edited and
      run with the date of the day. Against the 2026-12-07 assembly: two more Sector 110 records (2026-12-09, 2026-12-10)
      with their intervals and the new due time; the correction file is rewritten as
      results/corrections/CORRECTION_v1.23_2026-12-10.md (C1-C3 unchanged in substance; C4 updated to today's Zenodo status
      and saying that this release was first assembled on 2026-12-07); dates, counts and the log range 277-287 updated;
      a "first assembled 2026-12-07" line in the release notes. The 2026-12-07 correction file, assembler and prompt are kept
      in results/v1_23_1_build_history/. That assembly was never published.
    - Unchanged: every file of v1.23 other than the five that receive appended notes or a block.
