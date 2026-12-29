# results/: what each file is

Every number in `report.pdf` is read from a file in this folder. Files are grouped by the
project step that wrote them. Prefixes tell the source: `m2_` notebook 02, `ens_` notebook 06,
`mlp_` notebook 07, `nf_` notebook 09, `test2025_` and `err_` notebook 11, `g2f/` notebook 10.
Within-field r = mean Pearson r inside each field (the competition metric). CV = the four
validation years 2021 to 2024 (107 fields).

**Start here.** The main results of the report are in four files:

| File | Report | Content |
|---|---|---|
| `ens_cv_summary.csv` | Table II | CV score of every baseline and model (mean ± std, seen/unseen hybrids, train–val gap, MAE, RMSE, R²) |
| `ens_bootstrap.csv` | Table IV | Is model A better than model B? Paired bootstrap difference with 95% interval |
| `test2025_scores.csv` | Table VI | Locked 2025 test: Voting against the B3 baseline, scored once |
| `g2f/dev_fold_metrics.csv` | Tables II, V | CV score of Voting4 and its four members per year |

## M2: split and baselines (notebook 02)

| File | Report | Content |
|---|---|---|
| `m2_split_table.csv` | Table I | Rows, fields, hybrids and seen-hybrid share for each validation year |
| `m2_baseline_cv_summary.csv` | M2 report | Baselines B0–B3 and SNP ridge, mean over folds |
| `m2_baseline_cv_folds.csv` | M2 report | Same, per fold |
| `m2_baseline_cv_seen_unseen.csv` | M2 report | Same, split into seen and unseen hybrids |

## M3: model comparison (notebook 06)

| File | Report | Content |
|---|---|---|
| `ens_cv_summary.csv` | Table II | Mean ± std over folds for every model |
| `ens_cv_folds.csv` | Fig. 4 | Same, one row per model and year |
| `ens_bootstrap.csv` | Table IV | Paired bootstrap differences (Voting vs B3, bagging vs forest, weather window, ...) |
| `ens_controlled.csv` | Section IV-C | Controlled comparisons E4 (tree ensembles) and E5 (weather window) |
| `ens_stacking_weights.csv` | Section IV-A | Weights the stacking model gave ridge, forest and HistGB in each fold |
| `ens_tab_*.tex` | M3 report | Same tables formatted for LaTeX |
| `figures/ens_fold_r.pdf` | M3 report | Score per year and model |

## M4: neural network and combinations (notebook 07)

| File | Report | Content |
|---|---|---|
| `mlp_inner_search.csv` | Table III | The 64 MLP settings and their score on the inner split (train 2014–2019, validate 2020) |
| `mlp_cv_summary.csv` | Table II | CV score of the MLP and of every vote/stack that includes it |
| `mlp_cv_folds.csv` | | Same, per fold |
| `mlp_bootstrap.csv` | Table IV | MLP vs B3, Voting + MLP vs Voting |
| `mlp_stacking_weights.csv` | | Stacking weights with the MLP added |
| `mlp_tab_main.tex`, `figures/mlp_voting_combos.pdf` | | Same results formatted for LaTeX and as a figure |

## M4: three new features (notebook 09)

| File | Report | Content |
|---|---|---|
| `nf_cv_summary.csv` | Section IV-C | CV score with plant height, flowering × heat and stability added |
| `nf_cv_folds.csv` | | Same, per fold |
| `nf_bootstrap.csv` | Table IV | Difference to Voting without the feature (none helped) |

## M4: locked 2025 test and error analysis (notebook 11)

| File | Report | Content |
|---|---|---|
| `test2025_scores.csv` | Table VI | B3 and Voting on 2025: r with 95% interval, MAE, RMSE, R² |
| `test2025_field_r.csv` | Fig. 5 | r of B3 and Voting in each of the 24 test fields |
| `test2025_boot.csv` | Table VI | Bootstrap intervals for B3, Voting, Voting4 and their differences (written by `reports/m4/make_tables.py`) |
| `other_metrics.csv` | Tables II, VI | MAE, RMSE and R² of every model on CV and on 2025 |
| `err_field_r.csv` | Fig. 7 | Voting's r on each of the 107 validation fields, with field size, mean yield and share of new hybrids |
| `err_by_field_type.csv` | Table VII | Mean r when fields are split into thirds by four properties |
| `err_example.csv` | Section V-B | The failure example: hybrids in field SCH1_2021, predicted and true rank |
| `figures/err_field_r.pdf` | Fig. 7 | Figure of `err_field_r.csv` |

## M4: Voting4 (notebook 10, folder `g2f/`)

| File | Report | Content |
|---|---|---|
| `g2f/dev_fold_metrics.csv` | Tables II, V | r, MAE, RMSE, R² of ridge, forest, HistGB, GBLUP, Voting3, Voting4 per year |
| `g2f/dev_bias_groups.csv` | Table VIII, Section V-C | Errors grouped by seen/unseen hybrid, known parents, yield quartile |
| `g2f/test2025_metrics.csv` | Table VI | Voting4 and its members on 2025 (repeat evaluation) |
| `g2f/audit.json` | Section II | Row counts and data checks of the notebook 10 pipeline |
| `g2f/dev_202X_predictions.csv` | | Row-level CV predictions per year (inputs for the tables above) |
| `g2f/test2025_predictions.csv` | Table VI | Row-level 2025 predictions, used for the Voting4 interval |
| `g2f/predictions_2026_full.csv` | | Row-level 2026 predictions before formatting for submission |
| `g2f/.test2025_done` | | Lock file: the 2025 cell refuses to run again |

Results of the first M3 pipeline (random search, experiments E1–E3, Table III) are in
`m3_first_pipeline/results/`.
