---
name: dashboard-audit
description: Check Discovery Atlas date controls, sparse-data recovery, and expanded-data results against independent calculations after feedback-driven changes.
---

## Purpose
Help a playlist editor decide which artists have repeat-engagement evidence without confusing a sparse extract, invalid dates, or single-listener effects with audience popularity.

## Outputs
Produce exact input selections, actual versus independently expected results, regression tests for failures, and a concise evidence log in docs/final-validation.json and docs/skill-use.md. Mark unverified live behavior explicitly.

## Rules
- Query all selected real events; never silently downsample or replace missing data with synthetic listens.
- Treat start/end dates as inclusive UTC days. Check same-day, reversed, outside-coverage, no-listener, and reset cases.
- Compare the expanded query backend with the original M4 code on the frozen archive and calculate raw counts independently on expanded records.
- Report date coverage and cohort size. Distinguish empty selection from zero engagement and do not silently snap user dates to other dates.
- Verify aggregation denominators, missing identities, and source checksums. Preserve privacy: teammate review ratings are not project-source material.
- Explain a recommendation accepted and a candidate changed/rejected. Do not describe this skill as an independent human or agent.

## Tools
Python, pytest, DuckDB, Streamlit AppTest, and the app's public HTTP endpoints. Use an available browser for calendar/visual QA; report unavailable browser checks. No credential changes or publishing authority is supplied by this skill.

## Sources
app.py; final_backend.py; kpi_analysis.py; member5-aggregations/aggregation_functions.py; data/manifest.json and Parquet files; original listenbrainz_final_cleaned.csv; docs/feedback-action-list.md; tests/.
