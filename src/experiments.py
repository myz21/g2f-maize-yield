"""Helpers for validation experiments: folds, per-fold scores, summaries, bootstrap.

Nothing here touches the locked test year: callers pass development data
(Year < LOCKED_TEST_YEAR) only.
"""
import numpy as np
import pandas as pd

from .data import CV_VAL_YEARS, TARGET
from .evaluate import score, within_env_pearson

SEED = 0


def folds(dev):
    """Forward-chaining folds: train on years before V, validate on V."""
    for year in CV_VAL_YEARS:
        yield year, dev[dev.Year < year], dev[dev.Year == year]


def fold_scores(train, valid, train_pred, valid_pred):
    """All metrics of one model on one fold. Predictions are absolute yields."""
    va = valid.assign(pred=valid_pred, seen=valid.Hybrid.isin(set(train.Hybrid)))
    tr = train.assign(pred=train_pred)
    return {**score(va, "pred"),
            "train_r": within_env_pearson(tr, "pred").mean(),
            "seen_r": within_env_pearson(va[va.seen], "pred").mean(),
            "unseen_r": within_env_pearson(va[~va.seen], "pred").mean()}, va


def summarise(cv, reference="B1 Location mean"):
    """Mean and std over folds per model, plus the train-validation gap and an
    RMSE skill score against the reference model (1 - RMSE / RMSE_ref, per fold)."""
    ref = cv[cv.model == reference].set_index("fold")["RMSE"]
    cv = cv.assign(skill=1 - cv["RMSE"] / cv["fold"].map(ref))
    cols = ["mean_env_r", "seen_r", "unseen_r", "train_r", "MAE", "RMSE", "R2", "skill"]
    s = cv.groupby("model", sort=False)[cols].agg(["mean", "std"])
    s.columns = [f"{a}_{b}" for a, b in s.columns]
    s["gap"] = s["train_r_mean"] - s["mean_env_r_mean"]
    return s


def env_r(preds):
    """Within-environment r of every validation environment (all folds pooled)."""
    return within_env_pearson(preds, "pred")


def bootstrap_diff(preds_a, preds_b, n=10000):
    """Paired bootstrap over validation environments of mean r(a) - r(b)."""
    d = (env_r(preds_a) - env_r(preds_b)).dropna().to_numpy()
    boot = d[np.random.default_rng(SEED).integers(0, len(d), (n, len(d)))].mean(axis=1)
    return {"diff": d.mean(), "ci_low": np.quantile(boot, 0.025),
            "ci_high": np.quantile(boot, 0.975), "n_env": len(d)}


def pm(mean, std, d=3):
    """LaTeX 'mean ± std'."""
    return f"{mean:.{d}f}$\\pm${std:.{d}f}"
