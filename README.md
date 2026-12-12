# G2F Maize Yield Prediction (CENG463 Machine Learning)

Team project for CENG463 (2026/2027 Fall), based on the
[2026 G2F Maize G×E Prediction Competition](https://eval.ai/web/challenges/challenge-page/2742).

**Goal:** predict maize hybrid grain yield (Mg/ha) in the 2026 test environments and
compare ridge regression (rrBLUP-style), random forest and gradient boosting.
Metric: mean within-environment Pearson r.

## Team
- Muhammed Yıldız (23050151035)
- Ayşe Atik (23050951014)
- Lokman Örküt (22050111022)

## Data
The data are **not** stored in this repository. They are on Kaggle as a private
dataset shared with the team. Place the extracted files under `data/` to run locally.

## Validation
Train on 2014 to 2024, validate on 2025 (also 2023 and 2024). All preprocessing is fitted
on training years only.
