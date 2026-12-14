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
The competition files we use are in `data/` (about 100 MB): trait, metadata, soil,
weather and environmental covariate tables for training (2014 to 2025) and testing (2026),
the 2,425-SNP numeric genotype file and the organisers' README. The original package also
contains two VCF genotype files (2k and 400k sites, 58 MB and 417 MB); they are not used
and are not stored here. The data licence is still being confirmed with the organisers,
so this repository must stay private.

## Validation
Train on 2014 to 2024, validate on 2025 (also 2023 and 2024). All preprocessing is fitted
on training years only.
