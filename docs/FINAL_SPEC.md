# Final app contract (December 4)

This supersedes the five-listener dataset/UI constraints in the historical BUILD_SPEC.md. It preserves the original M4 KPI definitions and M5 own-MBID-credit definitions.

- Default real data: the committed data/analysis.parquet, derived from data/listens.parquet. Exact population, dates, sample policy and official checksum are in data/manifest.json. Do not fetch a changing API sample at browser runtime.
- Date selection: independent start/end dates, inclusive UTC days; show the actual applied scope. Reversed dates are errors, dates outside observed coverage yield explicit empty results. Calendar clicks and completed typed dates must both work. Reset and recent-window buttons are explicit actions, not hidden date substitution.
- Listener scope applies to every view. An All listeners checkbox avoids thousands of selected chips; unchecking it reveals a searchable selector, and selecting none means none.
- Shortlist controls only affect the table and artist picker, not headline cards or listener summaries. Min listeners defaults to 5; this is a user-adjustable evidence threshold, not an external popularity measure. Incompatible audience thresholds are explained, with an explicit adjustment action.
- M4: first credited MBID/name identity and suspected double-scrobbles within 60 seconds, as in kpi_analysis.py. SQL values must agree with pandas regressions on the frozen archive.
- M5: all own-MBID credits, including secondary credits; all logged listens. Never compute these figures from only M4 first-credit rows.
- Missing momentum is n/a, not zero. Inferred artist IDs do not become asserted source MBIDs. The logged extract is not complete listening history and cannot establish market popularity.
- Query the full selected dataset with a 384MB DuckDB memory budget and spill support; do not secretly thin data to render a control response. Cache one global selection. Fetch only selected-artist rows for detail.
- The full-data default may use precomputed tables only when source data, calculation fingerprint and per-table checksums match. Custom dates/cohorts query all selected events; cached tables are regression-checked against a fresh query.
- Listeners tab starts with an aggregate total-listens chart; choosing a listener shows that listener's counts and distinct artists. Distinct artists are never summed across listeners as though they were globally unique.
- Preserve the existing forest/cream design. Charts, scope labels, units, recovery messages and CSV exports must reflect the current selection.
