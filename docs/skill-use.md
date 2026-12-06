# Actual PORTS skill use

Skill: **dashboard-audit**, stored at `skills/dashboard-audit/SKILL.md`.
All five PORTS sections are in the instructions actually used in this repository: Purpose, Outputs, Rules, Tools and Sources. It is a project-local QA skill executed by the coding assistant, not an independent human or an independently spawned agent.

## Invocation and work performed

Use the dashboard-audit skill to examine the instructor's calendar/scale feedback, compare expanded results with independent calculations, exercise invalid/empty/UTC selections, and record exact evidence. Follow its rules against synthetic inflation, silent resampling after a control change, and date snapping.

- Compared final_backend against the team's original pandas M4 backend on the complete frozen archive, a single UTC day, and a listener-specific selection. Tests compare individual artist metrics, including return momentum, not just headline totals.
- Independently counted the selected UTC day's original Unix timestamps instead of reusing the date-filter implementation.
- Used Streamlit AppTest for reversed dates, dates with no observations, no selected listeners, reset recovery, same-day results and audience filters.
- Tested the actual date-picker popup and keyboard year changes in isolated Chrome. Browser evidence is recorded separately from simulated AppTest evidence; see final-validation.json for completed checks.
- Checked raw/derived file hashes and cohort concentration.
- Compared every precomputed full-data table against a fresh complete-data query and tested rejection after the calculation fingerprint changes. This improves initial load without reducing the cohort.

## Advice accepted

Retain explicit requested dates, show the actual UTC selection and coverage, and give a visible reset action instead of silently changing the query. Also require a configurable minimum listener audience in the shortlist (default 5), so a one-listener 100% return rate is not automatically presented as broad evidence. With a smaller explicitly selected cohort, the app explains an incompatible threshold and offers a user-triggered adjustment; it does not ignore the threshold.

## Advice changed/corrected

The first acquisition candidate used the first million archive events. Measurement found 63.95% of those rows belonged to one listener and 93.67% to the top five. Merely increasing row count was not enough. We changed that candidate to a fixed-seed Algorithm R reservoir sample over the COMPLETE official daily dump, verified against its published compressed SHA-256. The manifest discloses the resulting concentration and the remaining submission-day/import bias. A uniform sample of that dump still does not establish population representativeness.

## Failures caught and repaired

- The artist detail query initially limited M5 to first-credit rows. It now queries all own-MBID credits, with a regression for secondary artists.
- During browser QA, the preview process still had an older imported backend module. It was restarted, and subsequent checks used the fresh process.
- Database connection timezone initially inherited the local timezone, shifting displayed UTC coverage dates by a day. The connection now explicitly sets UTC; raw-timestamp day-boundary tests protect the correction.
- A test harness used a relative app.py path resolved against tests/; the harness was corrected to an absolute project entry path. This was a test configuration failure, not a live-app defect.
- Type-only differences between SQL and pandas index storage were separated from numeric correctness checks; values still use exact keys and tight tolerances.

The instructor's original calendar click sequence is unavailable. We therefore claim verified behavior for documented selections, not that the exact grading session was replayed. Live verification is only marked passed after checking the deployed app.

## December 6 follow-up

The same skill was used again for the requested live review. Actual browser rendering exposed a legacy dtick=1 coverage axis that produced 1,001 overlapping tick labels after cohort expansion. The axis now uses a small number of automatic integer ticks for large cohorts, while retaining unit steps for small cohorts. We also checked Mission of Burma's own-MBID rows independently: M4 has five resolved-identity listeners, while M5 matches one listener with 17 logged events and no subsequent play within 30 days of that listener's first observed play. The M5 denominator is now displayed. These are presentation clarifications, not altered KPI formulas.

A native keyboard search was used to exercise the actual artist combobox reliably; automation attempts that only clicked or programmatically filled its input did not always open the option list. The final recording instructions say to search and select the named artist. The new live deployment and complete recording workflow passed; exact inputs/results are in review-2026-12-06.md.
