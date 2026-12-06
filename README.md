# Discovery Atlas: Emerging Artist Discovery

**User and decision:** playlist editors and A&R curators deciding which artists deserve a closer look using observed repeat engagement rather than raw play totals. Require evidence from several sampled listeners, inspect the artist's depth/returns, and export a shortlist for editorial review. The data does not establish market popularity or prove that an artist is commercially emerging.

- **Live app:** https://discovery-atlas-dso576-final.streamlit.app/
- **Repository / active app branch:** https://github.com/lewisli1027/dso576-group-project/tree/dashboard-phase3
- **Deployed branch:** `dashboard-phase3`; entry `app.py`; Python `3.12`.
- **Final demo:** [new five-speaker recording script](FINAL_DEMO_SCRIPT.md) and [Word guide](docs/FINAL_DEMO_SCRIPT.docx), with English narration and Chinese actions; target about 7.5 minutes. Actual final recording/upload and viewable video link are still pending. The earlier Phase 3 video does not demonstrate this revision.
- **Showcase preference:** Decide later; all-member consent has not been confirmed.

## What changed for the final

- Expanded from 1,940 events / five listeners to **1,000,000 genuine events / 15,819 listeners**.
- Streamed the **complete 20,806,693-event official ListenBrainz dump**, verified its published SHA-256, and used fixed-seed reservoir sampling instead of a biased first-million slice. No synthetic or duplicated inflation.
- Independent UTC start/end calendars; inclusive day filtering, reversed-date validation, explicit empty states, visible reset and recent-date actions.
- Bounded-memory DuckDB/Parquet queries over all selected events and a checksum-validated precomputed full-data view, with a configurable minimum audience threshold and full shortlist CSV export.
- Added an actually used [PORTS QA skill](skills/dashboard-audit/SKILL.md), [feedback responses](docs/feedback-action-list.md), [skill-use evidence](docs/skill-use.md), [contributions](docs/contributions.md), and [verification results](docs/final-validation.json).

The original `listenbrainz_final_cleaned.csv` and M4/M5 modules are preserved for regression. [Final contract](docs/FINAL_SPEC.md) supersedes the old small-data scope in BUILD_SPEC.md.

## Use it for an editorial decision

1. Choose the dates, or use Last 30 / 90 observed days. Calendar clicks apply immediately; after typing, leave the date field to commit it. Inspect Data coverage and source before interpreting absent dates.
2. Use All listeners or explicitly choose a cohort. All views use that same date/listener selection.
3. In Shortlist filters, require several listeners and active listening days; optionally exclude established names. These criteria change the shortlist and artist picker, while cards retain the broader selection's scope.
4. Inspect an artist's observed return rate, days, tracks, momentum and MBID coverage. M4 requires distinct UTC days; M5's 30-day return includes same-day later plays and uses the event's own MBID credits, including secondary artists. Denominators differ and are labeled.
5. Check listener coverage, then download the complete matching shortlist with stable artist IDs and numeric metrics. Empty/incompatible selections explain recovery rather than retaining stale results.

## Run and test

From the repository root, with Python 3.12 and uv installed:

```sh
uv sync --locked --python 3.12
uv run streamlit run app.py
uv run pytest -q tests
```

Alternatively, create a Python 3.12 virtual environment, install `requirements.txt`, and run `python -m streamlit run app.py`. No API key, database service or secrets are needed. Source paths are project-relative. CI runs the regression suite on pushes and PRs. The expanded app's December 4 verification covered: calendar selection, keyboard year changes, recent dates, invalid/empty/reset recovery, both chart tabs and CSV export. The [December 6 review](docs/review-2026-12-06.md) records the current live checks and tested revision; docs/final-validation.json retains the December 4 evidence.

Rebuild the exact sample and analysis (downloads/streams the full official dump; not required to run the app):

```sh
uv sync --locked --group data-build
uv run --group data-build python scripts/build_expanded_data.py
uv run --group data-build python scripts/prepare_analysis.py
uv run --group data-build python scripts/build_default_cache.py
```

## Data scope and limitations

Source, acquisition date, complete-dump checksum, raw/derived checksums, observed dates and cohort concentration are recorded in [data/manifest.json](data/manifest.json). Source listens are CC0. The raw sample keeps submitted names/IDs; the derived file applies the original cleaning/identity/countability rules. No live API extraction occurs at app runtime.

The sample covers plays observed **2005-02-13 to 2026-12-03**, but was sampled from a **single daily submission/import dump**, not a uniformly collected 21-year panel. Historical imports, unequal user activity and selective submission create bias. One listener contributes **25.7%** of retained events; the top five contribute **34.8%**. This is disclosed, not removed or disguised. The sample has no arbitrary 500-listen per-user cap.

Only **2.1%** of events have submitted artist MBIDs. M4 preserves name-based evidence and its chart; M5 is explicitly limited to own-MBID-matched events and can be unavailable.

Sampling omits real plays and can understate active days, distinct tracks and returns. First observed plays are not true first plays; absent records are not proof of inactivity. Missing identifiers retain a name fallback; multi-artist credits and the M4/M5 denominators differ. Missing momentum is `n/a`. Curator filters define a shortlist, not a validated popularity or audience-growth model.

## Deployment and final handoff

The old deployment remains reachable at https://dso576-group-project-a638hnfcszabvqo6mgvwfs.streamlit.app/ but is disconnected from the current owner workspace and did not load later fixes. Use the new live link above for recording and final handoff. A fresh deployment was created in the lewisli1027 workspace on December 6, with public access verified anonymously.

Streamlit Community Cloud: repository above; branch `dashboard-phase3`; main file `app.py`; Python `3.12`; no secrets. The root `uv.lock` is authoritative. The app must remain public and available through finals week; the instructor also needs access to the source repository. Source visibility remains a team decision against course requirements; it has not been changed automatically.

The December 4 assignment requires one `response-letter.pdf` on **Brightspace Hand In Work**, including the GitHub, live-app and viewable final-video links, all feedback responses, PORTS instructions/use/advice, and one verifiable contribution per teammate. The final recording script is ready after the December 6 live review. The video URL and response letter must use the actual final recording; neither is claimed submitted here.
