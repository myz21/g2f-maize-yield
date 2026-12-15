# G2F Maize Yield Prediction (CENG463 Machine Learning)

Team project for CENG463 (2026/2027 Fall), based on the
[2026 G2F Maize G×E Prediction Competition](https://eval.ai/web/challenges/challenge-page/2742).

**Goal:** predict maize hybrid grain yield (Mg/ha at 15.5% moisture) in new environments
and compare course-scope models (ridge regression on SNP principal components, random
forest, gradient boosting). **Primary metric:** mean within-environment Pearson r (the
competition metric). We also report MAE, RMSE and R².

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
- For course submissions that must not contain raw data, delete `data/` and place the
  extracted competition folders `Training_Data/` and `Testing_Data/` under `data/` again
  before running.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Tested with Python 3.12.

## Reproducing the results
Run the notebooks in order from the `notebooks/` folder (each runs top to bottom):

| Notebook | Content | Outputs |
|---|---|---|
| `01_data_exploration.ipynb` | Tables, head/describe of every file, target, variance sources, hybrids and parents, weather, soil, EC, genotype PCA | figures in the notebook |
| `02_split_and_baseline.ipynb` | M2: data quality audit, leakage columns, year-based split, leak-free pipeline, baselines | `results/m2_*.csv` |

Non-interactive run:
```bash
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_data_exploration.ipynb
jupyter nbconvert --to notebook --execute --inplace 02_split_and_baseline.ipynb
```

## Validation design
- Unit of modelling: one row per (environment, hybrid), the mean of replicate plots.
- **Forward-chaining CV by year:** train on 2014 to V−1, validate on V, for
  V = 2021, 2022, 2023, 2024. Results are reported as mean ± std over the four folds, and
  separately for hybrids seen and not seen in training.
- **Locked local test:** 2025, used once at the end (M4).
- **External test:** 2026 environments, scored on the EvalAI leaderboard.
- Everything learned from data (means, hybrid/parent effects, imputation, PCA, ridge) is
  fitted on the training years of each fold only.

## Code
- `src/data.py`: loading, leakage/ID column removal, (Env, Hybrid) table, weather summaries
- `src/evaluate.py`: within-environment Pearson r, MAE, RMSE, R²
- `src/baselines.py`: baseline estimators (location mean, hybrid mean, hybrid/parent mean, genotype ridge)
