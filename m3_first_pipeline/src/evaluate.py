"""Evaluation metrics for the G2F project.

Primary metric (competition): mean over environments of the Pearson r between
predicted and observed yield within each environment. A constant prediction
inside an environment has no ranking information, so its r is defined as 0.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

MIN_HYBRIDS_PER_ENV = 10


def within_env_pearson(df: pd.DataFrame, pred: str, obs: str = "Yield_Mg_ha",
                       env: str = "Env", min_n: int = MIN_HYBRIDS_PER_ENV) -> pd.Series:
    """Pearson r per environment (environments with fewer than min_n rows are skipped)."""
    out = {}
    for e, g in df.groupby(env):
        if len(g) < min_n:
            continue
        p, o = g[pred].to_numpy(float), g[obs].to_numpy(float)
        constant = np.ptp(p) < 1e-9 or np.ptp(o) < 1e-9
        out[e] = 0.0 if constant else float(np.corrcoef(p, o)[0, 1])
    return pd.Series(out, name="r", dtype=float)


def score(df: pd.DataFrame, pred: str, obs: str = "Yield_Mg_ha") -> dict:
    """All project metrics for one prediction column."""
    r = within_env_pearson(df, pred, obs)
    return {
        "mean_env_r": r.mean(),
        "MAE": mean_absolute_error(df[obs], df[pred]),
        "RMSE": float(np.sqrt(mean_squared_error(df[obs], df[pred]))),
        "R2": r2_score(df[obs], df[pred]),
        "n_env": len(r),
        "n_rows": len(df),
    }


def score_by_group(df: pd.DataFrame, pred: str, group: str, obs: str = "Yield_Mg_ha") -> pd.DataFrame:
    """Mean within-environment r computed separately for each value of `group`
    (e.g. hybrids seen vs. not seen in training)."""
    rows = []
    for k, g in df.groupby(group):
        r = within_env_pearson(g, pred, obs)
        rows.append({group: k, "mean_env_r": r.mean(), "n_env": len(r), "n_rows": len(g)})
    return pd.DataFrame(rows)
