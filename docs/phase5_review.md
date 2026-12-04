# Phase 5 Report Review

Reviewed: `reports/phase5/phase5.tex` (commit `54a17b1`) against `docs/spec/phase5_details.pdf`.
Checked against: `notebooks/modeling.ipynb` and `notebooks/feature_engineering.ipynb` as rerun on 2026-12-04
(9/9 final checks pass), and `data/processed/predictions_test.parquet` (written 2026-12-04 01:07).
Build: `latexmk -pdf -outdir=build phase5.tex` builds cleanly: 15 pages, no Overfull or undefined warnings.

## Spec coverage

| Spec item | Where in the report | Verdict |
|---|---|---|
| 1a. Relate results to the goals and research questions | §2.1–2.6, objectives table (Table 6) | Objectives are covered. The five research sub-questions (§1.2) are never answered one by one (see S1) |
| 1b. What the findings mean in the real world | §2.7 and a "practical perspective" paragraph in every subsection | Covered |
| 2. Charts and dashboards that show the key patterns | §3: KPI dashboard and 7 figures, plus 6 more in the appendix | Covered. The "dashboard" is a static KPI block, which is acceptable for a PDF |
| 3a. Practical suggestions | §4.1–4.2 | Covered, but thin (three sentences per audience) |
| 3b. Limitations and improvements | §4.3–4.4 | Covered |
| 4. Final presentation (10–15 min) | not in the repo | **Missing** from the package (M2) |
| Deliverable: all figures and dashboards | `reports/phase5/figures/` | Two figures have no code behind them, and five copies are now out of date (M3) |
| Deliverable: references and citations | inline `thebibliography`, 5 entries | Covered. The methods themselves are not cited (N3) |

## Must fix

**M1. Some numbers no longer match the notebook.** The gradient-boosting results shift slightly between runs
(details below), so every number that depends on gradient boosting has moved since the report was written.
The run-rate, Ridge, benchmark and EDA numbers all still match.

| Location | Report says | Notebook now | Source |
|---|---|---|---|
| Abstract, §2.2 text, Table 1, KPI, Table 6, Conclusion | GB MAE £3.60 | £3.59 (3.589) | modeling cell 37 |
| Table 1 | GB RMSE £8.06 | £8.00 (8.002) | cell 37 |
| KPI "MAE reduction" | 5.2% | 5.5% (1 − 3.589/3.797) | cell 37 |
| Table 2, dashboard bars | GB day 7: 5.083 / £5.08 | 5.062 / £5.06 | cell 37 |
| Table 2, dashboard bars | GB day 14: 3.594 / £3.59 | 3.585 / £3.59 (no change once rounded) | cell 37 |
| Abstract, §2.3, Table 3, KPI, Table 6, §3.2 | CQR coverage 88.9% | 89.0% | cell 43 |
| §2.3, Table 3, §3.2 | mean width £14.44 | £14.48 (14.481) | cell 43 |
| Table 3 | large households 87.1% | 87.2% | cell 43 |
| Table 3 | day 21 86.6% | 86.8% | cell 43 |
| Table 5 | GB point rule 85.5 / 70.6 / 77.4 | 85.4 / 71.0 / 77.5 | cell 48 |
| Table 5 | lower-bound rule 98.4 / 31.3 / 47.5 | 98.4 / 31.4 / 47.6 | cell 48 |
| §3.4 | high-expenditure day-21 upper bound £65.74 | £65.64 | DuckDB query on the export |

Unchanged and verified: the run-rate alert at 79.7% / 79.7% / 79.7% and the confusion counts
1722 / 438 / 438 / 13509; the household figures (4,118 households, 16,107 household-months, 29 excluded); the EDA figures
(315.96 / 250.29 kWh; winter 48.1% above summer; median shares 22.8 / 45.7 / 68.6%; p10–p90 at day 14 40.7–51.4%; weekend +3.5%);
the pooled-vs-household table; Nov 2013 coverage 86.3%; the three household examples (MAC005471, MAC000839, MAC002770)
and their claims (GB closer than the run-rate 9 of 9 times, 8 of 9 intervals cover, the medium example stays within £1).

Fix the drift before re-syncing these numbers, or they will move again on the next rerun. The seeds are fixed
(`RANDOM_STATE = 42`), and the run-rate and Ridge results come out identical across runs, so the likely cause is
row order. `features_day_d.parquet` is written without an `ORDER BY`, and
`HistGradientBoostingRegressor` decides its bins from a seeded random sample of 200k rows, so a different row order picks a
different sample. Sorting by `LCLid, month, d` when writing the file, or right after reading it, should make reruns identical.
The Phase 4 report and the README quote the same numbers, so they need the same update.

**M2. The presentation is missing.** Spec task 4 and the deliverables list ask for a 10–15 minute presentation. Nothing
in the repo covers it. The report's structure (dashboard, then patterns, performance, household examples and
recommendations) would work as the deck outline.

**M3. The household figures can't be reproduced, and the report says so.** No code in `notebooks/` or `src/`
produces `p5_household_forecasts.png` or `p5_household_alerts.png`. The source note at the end of §3 says the examples came from a
separate export with "small differences" and that "aggregate equivalence … has not been independently verified". A grader
will read that as a weakness. It also breaks the rule in `reports/CLAUDE.md` that figures are generated, never hand-made.
Fix: generate both figures from `predictions_test.parquet` in a notebook cell, then delete the source note. The selections
are easy to rebuild, since I reproduced all three household picks with one query. Also, five of the copied figures in
`reports/phase5/figures/` (`p3_share_by_day`, all four `p4_*`) no longer match `reports/figures/` after the rerun (see N1).

**M4. Precision = recall = 79.7% will look like a bug.** When precision and recall come out exactly equal, readers
start looking for leakage. The data shows it is a coincidence: on day 14 the run-rate fired 2,160 alerts and there were
2,160 real overruns, so false positives = false negatives = 438. On day 7 those counts are 695 and 647, and on day 21 they
are 265 and 299. Add one sentence saying so. Also change "precision and recall of approximately 79.7%" (abstract, Table 6):
"approximately" with a figure to one decimal place reads oddly.

## Should fix

**S1. Answer the research questions directly.** §1.2 asks five sub-questions, but the objectives table (Table 6) maps
*objectives*, not questions. The spec says to "relate results back to the initial project goals and research questions".
A short table or bulleted list with one question per line and a one-line answer would close this. For example:
"Accuracy vs. day: MAE £5.06 → £3.59 → £2.12."

**S2. Back up "statistically significant".** §2.2 says the gains on days 7 and 21 are significant and the one on day 14 is
not, but doesn't name the test. Name it (household-block bootstrap, 1,000 resamples) and give the intervals.
Day 7: −£0.47 (95% CI −0.54 to −0.40). Day 14: −£0.02 (−0.06 to +0.02). Day 21: −£0.13 (−0.16 to −0.10).
These are from cell 40, current run.

**S3. State the gain in pounds as well as percent.** "A modest but meaningful improvement" (§2.2) and "approximately 5%"
(abstract) work out to about £0.21 per monthly bill. For one household that is small. The value lies in day 7 (−£0.47)
and in the intervals. The dashboard callout already makes this point well; bring the same honesty into §2.2 and the abstract.

**S4. The alert counts include 29 household-months that have no baseline.** "The performance counts retain all
cases" (§3.5): those 29 rows can never trigger an alert or count as an overrun, so they land in the true-negative count
(13,509) and inflate it slightly. Either drop them, so the table sums to 16,078, or add a footnote.

**S5. "Run-rate MdAPE is 4.2% at day 14" (appendix, `p3_runrate_error`).** The notebook gives 4.3% over all rows and
4.2% over the rows where both history benchmarks are available (feature_engineering cell 47). Say which one, because
the figure plots the second.

**S6. Repetition.** The day-by-day MAE appears three times (Table 2, the dashboard bars, Figure `p4_test_error`), and so do
the coverage and alert results. §2 (Insight Interpretation) and §3 (Visual Communication) restate the same numbers. Keep
the numbers in §2 and let §3 talk about what the charts show, or merge the two.

**S7. Recommendations are thin.** §4.1–4.2 are three sentences each. The spec asks for "practical suggestions, decisions,
or future opportunities". Concrete decisions the results support:
- show the interval from day 7 but alert only at day 14;
- alert on the run-rate rule, but use the lower bound for a stronger "certain overrun" message (98% precision);
- recalibrate the intervals each season, since coverage dropped in November.

## Nice to have (team conventions)

**N1. The report doesn't use the shared template.** Phases 1–4 load `reports/_template/preamble`, use
`references.bib` + biber and keep figures in `reports/figures/` through `graphicspath`. Phase 5 has its own preamble,
an inline `thebibliography`, a second copy of the figures, the filename `phase5.tex` instead of `main.tex`, and no
submission date. The figure copy has already gone out of date (M3), which is the real cost. Pointing `graphicspath` at
`../figures/` and deleting `reports/phase5/figures/` fixes that part alone.

**N2. The README stops at Phase 4.** Add a Phase 5 line (report path and how to build it) to the layout section and to
the results summary.

**N3. Citations.** The Kaggle entry is missing the version (21) and access date that Phase 4's `references.bib` has.
The modelling methods (scikit-learn, histogram gradient boosting/LightGBM, Lei et al. 2018 for split conformal) are not
cited, even though the report relies on them. Phase 4's `references.bib` already has those entries.

**N4. Small wording points.**
- §3.4: "the low-expenditure example approaches its actual bill". On day 21 the forecast (£25.03) is below the actual
  (£25.67). "Ends within £0.65" is more precise.
- §2.4: "approximately 20 months per household" is the median; say "median".
