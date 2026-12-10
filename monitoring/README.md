# Monitoring records between releases (2026-11-10 (v1.19.1))

Records made while waiting for test data. All are metadata or mission documents. **No test-sector photometry of any frozen star has
been downloaded, opened or analysed.** Nothing here changes a lock, a config, an evaluator, a registration or a prediction file.
The log entries are DECISIONS 201-210.

- `s106_drn144/`: what the Sector 106 data release notes (DRN 144) report, and an updated forecast of how many predicted events can
  be scored in the seven Sector 106 tests. Start with `NOTE_S106_DRN144_2026-11-10.md`. The forecast is descriptive; the locked
  evaluator and the QLP file decide.
- `selection_records_317134140/`: the weekly metadata-only checks for a SPOC 2-minute light curve of TIC 317134140 in Sectors 108 and
  109, required by the v1.18 lock (`../scoring_317134140_s108_s110/README.md`). Each record is the unedited output of
  `spoc_selection.py select`. All five say `NONE`: no such product was listed at MAST at the query time (2026-10-25, 2026-11-01 and
  2026-11-08 UTC). The checks continue weekly; those for Sector 110 start on 2026-11-26.
- `orbit_table/TESS_orbit_times_lastmod_2026-11-07.csv`: the mission's orbit table as served on 2026-11-08 (Last-Modified
  2026-11-07 05:12:12 GMT). It is the first copy seen that lists Sector 112. Under the v1.19 rule this publishes the end of
  Sector 111, 2026-12-22 08:30 UTC. The first designation snapshot for TIC 80387959 and TIC 120517801 counts only if taken at or
  after that time (DECISIONS 206). Nothing is designated yet.

Also recorded in the log: the Sector 111 2-minute target list includes TIC 80387959 and not TIC 120517801 (DECISIONS 201-203; this
does not yet designate anything), and the author's 2026-11-01 follow-up to the DDT office (DECISIONS 205).

---

## Corrections and new records, 2026-11-10 (v1.19.2)

An independent review of v1.19.1 (`../reviews_v1_19_1/REVIEW_v1_19_1.md`) found two statements above that need correcting. The text
above is kept as published. All corrections are in `../corrections/CORRECTION_v1.19.1_2026-11-10.md`. The wording in quotation
blocks is the reviewer's.

**The checks were not all weekly (C1).** This corrects "the weekly metadata-only checks" above.

> The S108 monitoring schedule was not fully met. The checks at 2026-10-25T00:04:12.835692Z and 2026-11-01T22:32:01.307139Z were
> 7 days 22:27:48.471447 apart, exceeding the locked seven-day interval by 22:27:48.471447. Both retained records are NONE. This
> does not establish continuous unavailability or exclude an intervening replaced delivery. The original records, selection rule and
> cutoff remain unchanged. Subsequent checks will be scheduled no more than seven days apart, with the locked final check retained.

**Scope of the photometry statement (C2).** This replaces "No test-sector photometry of any frozen star has been downloaded, opened
or analysed" above.

> The work reported in v1.19.1 used mission documents, metadata and previously examined in-sample QLP files; it did not acquire or
> examine test-sector photometry. This statement does not supersede the earlier S106 data-availability erratum, including its
> disclosure of a downloaded, reportedly unopened TIC 206620592 S106 cutout. The log records QLP s0106 directory checks returning 404
> on November 8 and November 9; no publication-time check was retained. These checks do not establish the first availability time of
> every QLP light curve. The authors' non-examination statement remains an attestation.

**New records.**
- `selection_records_317134140/S108/sel_20261110T040457Z.json` and `selection_records_317134140/S109/sel_20261110T040457Z.json`: checks made at
  2026-11-10 04:04:57 and 04:04:58 UTC. Both say `NONE`. The next check is due no later than 2026-11-17 04:04 UTC.
- `qlp_s0106_checks/head_20261110T040457Z.txt`: status line and date of a header request to the QLP Sector 106 directory at MAST (HTTP 404 at
  2026-11-10 04:04:59 GMT). It is a status request; no data product was requested.
- Checks for Sector 110 start at 2026-11-26 04:15 UTC, the sector end in the lock.

Log entries: DECISIONS 211-216.


---

## New records, 2026-11-13 (v1.20)

- `selection_records_317134140/S108/sel_20261112T045349Z.json` and `S109/sel_20261112T045349Z.json`: checks at 2026-11-12 04:53:49
  and 04:53:50 UTC. Both say `NONE`.
- `selection_records_317134140/S108/sel_20261113T195427Z.json`: check at 2026-11-13 19:54:28 UTC. It says `SELECTED`, with exactly
  one candidate. This is the first `SELECTED` record for Sector 108 and it ends the Sector 108 checks. It was made after a daily
  metadata monitor reported that the Sector 108 light-curve manifest had appeared. The result is in
  `../scoring_317134140_s108_s110/results/S108/`.
- `selection_records_317134140/S109/sel_20261113T195427Z.json`: check at 2026-11-13 19:54:46 UTC. It says `NONE`. The next Sector 109
  check is due no later than 2026-11-20 19:54 UTC.
- `orbit_table/TESS_orbit_times_lastmod_2026-11-11.csv`: the mission's orbit table as re-issued on 2026-11-11. Compared with the
  2026-11-07 copy only the comment line "# Created ..." changed; every data row is identical.
- Intervals between consecutive checks since the last note: Sector 108, 2 d 0 h 49 min and 1 d 15 h 1 min; Sector 109, 2 d 0 h 49 min
  and 1 d 15 h 1 min. All are under seven days.

Log entries: DECISIONS 217-229.


---

## New records, 2026-11-23 (v1.22)

The work reported here used mission documents, metadata and previously examined in-sample QLP files. It did not acquire or examine
test-sector photometry of the Sector 107 stars. This statement is limited to that work; it does not supersede the Sector 106
data-availability erratum of 2026-10-20, and the authors' non-examination statement remains an attestation. (The Sector 108 light curve
of TIC 317134140, already scored in v1.20, was re-executed; see `../scoring_317134140_s108_s110/reproduction/S108/`.)

- `s107_drn145/`: an eligibility forecast for the Sector 107 tests of TIC 24526743 and TIC 160330868, from the segment times of the
  Sector 107 data release notes (DRN 145). Start with `NOTE_S107_FORECAST_2026-11-19.md`. Result: TIC 160330868 has no eligible
  event in any case, which agrees with the advance statement published with its lock (expected INSUFFICIENT). TIC 24526743 has two
  eligible events with the release-note segments alone and in four of seven past gap patterns, and one in the other three; that
  "2 of 2" is a fragile conditional scenario, not an established expectation. The forecast is descriptive: the locked evaluator and
  the QLP file decide. The note names the script as `scripts/conformance_s107_forecast_drn145.py`; it is in this folder.
  `NOTE_S107_FORECAST_2026-11-19_as_checked_by_auditor.md` is the version the auditor checked, before the wording corrections it
  asked for. The auditor's check is in `../scoring_317134140_s108_s110/reproduction/S108/REPRODUCTION_S108_auditor.md`.
- `qlp_s0107_checks/head_20261123T134940Z.txt`: status line and date of a header request to the QLP Sector 107 directory at MAST
  (HTTP 404 at 2026-11-23 13:49:40 GMT), made when this release was assembled. It is a status request; no data product was
  requested. It does not establish the first availability time of every QLP light curve.
- `selection_records_317134140/S109/sel_20261114T150448Z.json`, `sel_20261119T151140Z.json` and `sel_20261123T134156Z.json`: checks at
  2026-11-14 15:04:48, 2026-11-19 15:11:40 and 2026-11-23 13:41:56 UTC. All say `NONE`. Intervals between consecutive Sector 109
  checks since the last note: 0 d 19 h 10 min, 5 d 0 h 6 min and 3 d 22 h 30 min; all are under seven days. The next check is due no later
  than 2026-11-30 13:41 UTC. Checks for Sector 110 start at 2026-11-26 04:15 UTC.
- `orbit_table/TESS_orbit_times_lastmod_2026-11-16.csv` and `TESS_orbit_times_fetched_20261123T134155Z.csv`: the mission's orbit table
  as served on 2026-11-16 and 2026-11-23. Each adds one Sector 112 row to the copy before it. The end of Sector 111 is unchanged
  (2026-12-22 08:30 UTC). The end of Sector 112 is not final.
- `ddt/DDT104_CTL_09.01_fetched_20261119T151139Z.csv`: the target list of TESS DDT 104 as served by the mission on 2026-11-19. Its
  single target is TIC 80387959, at 2-minute cadence. Under the v1.19 rule DDT lists never decide the product of record for
  Sectors 111 to 114; only the per-sector 2-minute target lists do (`../scoring_s111_80387959_120517801/`).

Log entries: DECISIONS 237-260.


---

## New records, 2026-12-07 (v1.23)

Except for the Sector 109 light curve of TIC 317134140, which was acquired and scored (see
`../scoring_317134140_s108_s110/results/S109/`), the work reported here used archive listings, mission tables and status requests
only. This statement is limited to that work; it does not supersede the Sector 106 data-availability erratum of 2026-10-20, and the
authors' non-examination statement remains an attestation.

- `selection_records_317134140/S109/sel_20261130T135708Z.json` and `sel_20261130T143132Z.json`: checks at 2026-11-30 13:57:08 and
  14:31:33 UTC. Both say `NONE`.
- **Late check.** One weekly check was late: the Sector 109 checks at 2026-11-23 13:41:56 and 2026-11-30 13:57:08 UTC are 7 days 0 h 15 min 12 s apart, 15 min 12 s over the locked limit. Both say `NONE`; that does not establish continuous unavailability or exclude a delivery that appeared and was replaced in between. Author-reported cause, not provable from the records: the checks are made only in working
  sessions; none was open between 2026-11-25 16:19 UTC and the late check, and in the session of 2026-11-25 the due time was noted
  but no check was made. This is the second late interval under this lock (the first is in `../corrections/CORRECTION_v1.19.1_2026-11-10.md`, C1).
  Before the first check of 2026-11-30, four invocations of the selection tool failed on usage errors; none issued a query or wrote
  a record.
- `selection_records_317134140/S109/sel_20261204T214453Z.json`: check at 2026-12-04 21:44:53 UTC. It says `SELECTED`, with exactly
  one candidate. This is the first `SELECTED` record for Sector 109 and it ends the Sector 109 checks. It was made after a daily
  metadata monitor reported the listing; the record of selection is this check, not the monitor's sighting.
- Intervals between consecutive Sector 109 checks since the last note: 7 d 0 h 15 min (late), 0 d 0 h 34 min and 4 d 7 h 13 min.
- `selection_records_317134140/S110/`: the first six Sector 110 checks, at 2026-11-30 13:57:10 and 14:31:37 UTC, 2026-12-04
  21:45:05 and 22:28:27 UTC, 2026-12-05 15:47:12 UTC and 2026-12-07 14:55:08 UTC. All say `NONE`. The first was made 4 d 9 h 42 min after the sector end at which the locked rule
  starts the weekly checks (2026-11-26 04:15 UTC); the following intervals are 0 d 0 h 34 min, 4 d 7 h 13 min, 0 d 0 h 43 min, 0 d 17 h 18 min and 1 d 23 h 7 min.
  The next check is due no later than 2026-12-14 14:55 UTC.
- `orbit_table/TESS_orbit_times_fetched_20261130T135731Z.csv`: the mission's orbit table as served on 2026-11-30. It adds one row
  to the 2026-11-23 copy, the second segment of orbit 236, which gives the end of Sector 112 as 2027-01-17 16:35 UTC. The end of
  Sector 111 is unchanged (2026-12-22 08:30 UTC). That copy has no Sector 113 row.
- `orbit_table/TESS_orbit_times_fetched_20261207T145515Z.csv`: the orbit table as served on 2026-12-07 (footer "Created
  2026-12-07"). Against the 2026-11-30 copy it adds the first Sector 113 row, the first segment of orbit 237 (2027-01-17 21:35 to
  2027-01-23 21:45 UTC). That gives the start of Sector 113, not its end. It also replaces four rows that were all labelled
  Sector 102, orbit 215 (2026-03-27 to 2026-05-04) by six rows labelled 102/215, 102/216 and 103/217, with two new breaks
  (2026-04-02 11:25 to 13:00 and 2026-04-15 15:05 to 20:05 UTC). Sectors 102 and 103 are not test sectors of any lock here. Whether
  any earlier note of this project used the old labels of those rows has not been checked. The ends of Sectors 111 and 112 are
  unchanged.
- `target_lists/all_targets_S112_v1_fetched_20261125T161920Z.csv`: the mission's 2-minute target list for Sector 112 as served on
  2026-11-25 (created 2026-11-23; 12,268 targets). TIC 80387959 is on it (camera 3, CCD 4); TIC 120517801 is not. This is an early
  observation, not a designation: under the v1.19 rule the product of record for Sector 112 is fixed by the first complete snapshot
  at or after the published end of that sector (`../scoring_s111_80387959_120517801/`). The lists for Sectors 113 and 114 were not
  posted on that date.
- `qlp_s0107_checks/head_20261123T154346Z.txt`, and `head_20261204T223202Z.txt` and `head_20261207T145606Z.txt` in both
  `qlp_s0106_checks/` and `qlp_s0107_checks/`: status line and date of header requests to the QLP Sector 107 and Sector 106
  directories at MAST. All answered HTTP 404 (2026-11-23 15:43:46 GMT, just before v1.22 was published; 2026-12-04 22:32:03 GMT,
  when this release was first assembled; 2026-12-07 14:56:06 GMT, when it was rebuilt). They are status requests; no data product was requested. They do not establish the first
  availability time of every QLP light curve.

Log entries: DECISIONS 261-276.


---

## Corrections and new records, 2026-12-10 (v1.23.1)

The work reported here used archive listings and status requests only. This statement is limited to that work; it does not
supersede the Sector 106 data-availability erratum of 2026-10-20, and the authors' non-examination statement remains an attestation.

- `selection_records_317134140/S110/sel_20261207T175755Z.json`, `sel_20261207T202350Z.json`, `sel_20261209T154712Z.json` and
  `sel_20261210T143545Z.json`: the seventh to tenth Sector 110 checks, at 2026-12-07 17:57:55 and 20:23:50 UTC, 2026-12-09
  15:47:12 UTC and 2026-12-10 14:35:45 UTC. All say `NONE`. The intervals after the check of 2026-12-07 14:55:08 UTC are
  0 d 3 h 2 min, 0 d 2 h 25 min, 1 d 19 h 23 min and 0 d 22 h 48 min. The next check is due no later than 2026-12-17 14:35 UTC. This replaces "The next check is due no later than
  2026-12-14 14:55 UTC" above.
- An interval printed two ways: log item 274 says "about 17 h 19 min" for the interval that the note above prints as
  "0 d 17 h 18 min". It is 17 h 18 min 45 s, rounded in one place and truncated in the other
  (`../corrections/CORRECTION_v1.23_2026-12-10.md`, C3).
- Log item 276 calls the rebuild of v1.23 "all additions"; it also updated dates, counts, deadlines and wording (same file, C1).

Log entries: DECISIONS 277-287.
