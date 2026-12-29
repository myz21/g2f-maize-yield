# G2F Maize Yield Prediction (CENG463 Machine Learning)

Team project for CENG463 (2026/2027 Fall), based on the
[2026 G2F Maize G×E Prediction Competition](https://eval.ai/web/challenges/challenge-page/2742).

**Repository:** <https://github.com/myz21/g2f-maize-yield> (private, access on request)

**Goal:** predict maize hybrid grain yield (Mg/ha at 15.5% moisture) in new environments
and compare course-scope models (ridge regression, decision tree, bagging, random forest,
gradient boosting, voting and stacking). **Primary metric:** mean within-environment Pearson r
(the competition metric). We also report MAE, RMSE, R² and an RMSE skill score against the
location-mean baseline. All models are trained by minimising squared error. These metrics are
computed on the validation year only.

## Team
- Muhammed Yıldız (23050151035)
- Ayşe Atik (23050951014)
- Lokman Örküt (22050111022)

## Data
- **Source:** Genomes to Fields (G2F) initiative, 2026 Maize G×E Prediction Competition.
  Registered participants download the package from the link in the organisers' README
  (`data/COMPETITION_DATA_README.md`). Rules: <https://www.maizegxeprediction.org/about/>.
- **Terms of use:** The competition rules allow participants to publish their models and
  results. G2F's released datasets are public under the ODC Public Domain Dedication and
  Licence (e.g. the 2024 competition data, <https://doi.org/10.25739/78mn-4394>).
- **Files used** (in `data/`, about 100 MB): trait, metadata, soil, weather and
  environmental covariate tables for training (2014 to 2025) and testing (2026), and the
  2,425-SNP numeric genotype file. The two VCF genotype files in the original package
  (58 MB and 417 MB) are not used and not stored here.
- For course submissions that must not contain raw data, place the extracted competition
  folders `Training_Data/` and `Testing_Data/` under `data/` before running.
- A plain-language guide to every file and column is in `docs/` (`DATA_DICTIONARY.md`,
  Turkish).

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Tested with Python 3.12. Notebook 04 needs a separate environment because ydata-profiling
requires pandas 2 (`requirements-explore.txt`, see the notebook header).

## Reproducing the results
Run the notebooks in order from the `notebooks/` folder (each runs top to bottom):

| Notebook | Content | Outputs |
|---|---|---|
| `01_data_exploration.ipynb` | Tables, head/describe of every file, target, variance sources, hybrids and parents, weather, soil, EC, genotype PCA (2014–2024 only) | figures in the notebook |
| `02_split_and_baseline.ipynb` | M2: data quality audit, leakage columns, year-based split, leak-free pipeline, baselines | `results/m2_*.csv` |
| `04_explore_duckdb_profiling.ipynb` | Optional: DuckDB queries, ydata-profiling reports, PyGWalker (separate environment) | `reports/profiling/` |
| `05_data_preprocessing.ipynb` | Explains every file and how the files join, quality checks, row and column cleaning, weather over the first 120 days after planting, environment feature table | `data/processed/*.parquet` |
| `06_ensembles.ipynb` | M3 model comparison: B0–B3, ridge, decision tree, bagging, random forest, HistGB, voting, stacking, controlled comparisons E4–E5, paired bootstrap. About 15 minutes on 12 cores | `results/ens_*.csv`, `results/ens_tab_*.tex`, `results/figures/ens_fold_r.pdf` |
| `07_mlp_combinations.ipynb` | Neural network (MLPRegressor) tuned on an inner split, then voting over all 11 subsets of Ridge, RF, HistGB and MLP, and stacking with and without the MLP, paired bootstrap | `results/mlp_*.csv`, `results/mlp_tab_main.tex`, `results/figures/mlp_voting_combos.pdf` |
| `08_submission_2026.ipynb` | Competition submission: Voting (Ridge + RF + HistGB) with the notebook 06 settings, trained on 2014–2025, predicts the 2026 template and checks it against the template rules | `submissions/voting_rfg_2026.csv` |
| `09_new_features.ipynb` | Three features from earlier-year traits (plant height, flowering × heat, Finlay–Wilkinson stability) added to Voting, same CV and paired bootstrap. None improved the score | `results/nf_*.csv` |
| `10_g2f_voting4.ipynb` | Independent pipeline that reads the raw files directly: Voting4 = Ridge + RF + HistGB + GBLUP with dominance PCs and reaction-norm features, history from earlier years only, executable leakage checks, CV 2021–2024, locked 2025 test, 2026 submission | `results/g2f/`, `submissions/voting4_g2f_2026.csv` |
| `11_locked_test_and_errors.ipynb` | Locked 2025 test of Voting (notebook 06) against B3 with bootstrap intervals, error analysis on the validation folds (per-field r, hard field types, one concrete failure), MAE/RMSE/R² table | `results/test2025_*.csv`, `results/err_*.csv`, `results/other_metrics.csv`, `results/figures/err_field_r.pdf` |

Notebooks 06, 07, 08, 09 and 11 read the tables written by notebook 05, so run 05 first.
Notebook 10 does not use `src/` or `data/processed/`: it reads `data/Training_Data` and
`data/Testing_Data` directly. Its locked 2025 cell runs only once (it writes `results/g2f/.test2025_done`).

EvalAI submissions (team TooHotEncoder), mean within-environment r on the 2026 trials:

| Submission | Model | CV r 2021–2024 | Locked 2025 r | 2026 r |
|---|---|---|---|---|
| `submissions/voting_rfg_2026.csv` | Voting (Ridge + RF + HistGB), notebook 08 | 0.357 | 0.454 | 0.353 |
| `submissions/second_sent_submission_voting4.csv` | Voting4 (+ GBLUP), notebook 10 | 0.377 | 0.472 | 0.362 |

Non-interactive run:
```bash
cd notebooks
for nb in 01_data_exploration 02_split_and_baseline 05_data_preprocessing 06_ensembles 07_mlp_combinations 08_submission_2026 09_new_features 10_g2f_voting4 11_locked_test_and_errors; do
  jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 $nb.ipynb
done
```

### First M3 pipeline (`m3_first_pipeline/`)
The first M3 pipeline (random hyperparameter search with 12 configurations per family,
selection-optimism check, controlled comparisons E1–E3) used the earlier weather summary.
Its code, notebook `03_model_comparison.ipynb` and results are kept unchanged in
`m3_first_pipeline/`, because the M3 report cites them and notebook 06 reuses the selected
hyperparameters. Run it from `m3_first_pipeline/notebooks/` (about 30 minutes). It reads the
same `data/` folder.

A guide to every file in `results/` (what it holds, which notebook wrote it, which report table
uses it) is in [`results/README.md`](results/README.md).

### Final report (`report.pdf`, M4)
The M4 ZIP also contains the report sources in `reports/m4/` (this folder is not in the git
repository). After the notebooks have run:
```bash
python reports/m4/make_tables.py    # tables/*.tex and results/test2025_boot.csv, from results/*.csv
python reports/m4/make_figures.py   # figures/test2025_fields.pdf
cd reports/m4 && pdflatex M4_Report.tex && pdflatex M4_Report.tex
```
Report figures: Fig. 2, 4 and 6 were drawn for the M3 report from the notebook 06 and
`m3_first_pipeline/` results and are included as PDFs in `reports/m4/figures/`. Fig. 7 is
`results/figures/err_field_r.pdf` (notebook 11).
Tables IV and V read `results/ens_*`, `mlp_*`, `nf_*` and `results/g2f/`, Table VI the 2025 files.

## Validation design
- Unit of modelling: one row per (environment, hybrid), the mean of replicate plots.
- **Forward-chaining CV by year:** train on 2014 to V−1, validate on V, for
  V = 2021, 2022, 2023, 2024. Results are reported as mean ± std over the four folds, and
  separately for hybrids seen and not seen in training.
- **Locked local test:** 2025, used once at the end (M4). Its yields are not used in the EDA,
  the data audit, training or tuning. Voting was scored on it first (notebook 11), Voting4
  afterwards with its own frozen configuration (notebook 10).
- **External test:** 2026 environments, scored on the EvalAI leaderboard.
- Everything learned from data (means, hybrid/parent effects, imputation, PCA, model weights,
  stacking weights) is fitted on the training years of each fold only.

## Code
- `src/data.py`: loading, leakage/ID column removal, (Env, Hybrid) table
- `src/preprocess.py`: stateless preprocessing (row cleaning, quality checks, weather window, environment features), writes `data/processed/`
- `src/evaluate.py`: within-environment Pearson r, MAE, RMSE, R²
- `src/baselines.py`: baseline estimators (location mean, hybrid mean, hybrid/parent mean, genotype ridge)
- `src/models.py`: feature builder (cross-fitted hybrid/parent effects, environment features, SNP PCA) and the model families
- `src/experiments.py`: folds, per-fold scores, summaries, paired bootstrap
- `src/new_features.py`: trait features for notebook 09 (height, flowering × heat, stability), built from earlier years only

Generative AI use is documented in [`AI_USAGE.md`](AI_USAGE.md).
