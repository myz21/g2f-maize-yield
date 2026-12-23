"""M3 experiments: data, validation-only search and controlled comparisons.

The 2025 rows are removed right after loading; nothing in this module can
evaluate the locked test year.
"""
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import ParameterSampler

from .data import (CV_VAL_YEARS, LOCKED_TEST_YEAR, TARGET, TRAIN_DIR, env_hybrid_table,
                   load_genotypes, load_trait, seasonal_weather)
from .evaluate import score, within_env_pearson
from .models import SEED, YieldModel

N_ITER = 12     # search budget: the same for every model family

SPACES = {
    "Ridge": {"alpha": list(np.logspace(1, 5, 9)), "n_components": [25, 50, 100, 200, 400],
              "interactions": [False, True]},
    "Decision tree": {"max_depth": [3, 4, 6, 8, 12, None], "min_samples_leaf": [20, 50, 200, 1000],
                      "n_components": [25, 50, 100]},
    "Random forest": {"max_depth": [6, 10, 14, None], "min_samples_leaf": [5, 20, 100, 500],
                      "max_features": [0.1, 0.3, "sqrt"], "n_components": [25, 50, 100]},
    "HistGB": {"learning_rate": [0.02, 0.05, 0.1], "max_iter": [100, 200, 400],
               "max_leaf_nodes": [7, 15, 31, 63], "min_samples_leaf": [50, 200, 1000],
               "l2_regularization": [0.0, 1.0, 10.0], "n_components": [25, 50, 100]},
}


def load_development_data():
    """(Env, Hybrid) table of 2014-2024 with weather summaries, and genotypes."""
    trait = load_trait()
    trait = trait[trait["Year"] < LOCKED_TEST_YEAR]
    eh = env_hybrid_table(trait).join(seasonal_weather(), on="Env")
    assert eh["Year"].max() < LOCKED_TEST_YEAR
    return eh.reset_index(drop=True), load_genotypes()


def folds(eh):
    for year in CV_VAL_YEARS:
        yield year, eh[eh.Year < year], eh[eh.Year == year]


def evaluate_config(eh, geno, family, params, train_filter=None):
    """Forward-chaining CV. Returns one row per fold and the validation predictions."""
    rows, preds = [], []
    for year, tr, va in folds(eh):
        if train_filter is not None:
            tr = train_filter(tr)
        start = time.time()
        m = YieldModel(family, params, geno).fit(tr, tr[TARGET])
        va = va.assign(pred=m.predict(va), level=m.level(va),
                       seen=va.Hybrid.isin(set(tr.Hybrid)))
        fit_s = time.time() - start
        train_r = within_env_pearson(tr.assign(pred=m.train_pred_), "pred").mean()
        unseen = within_env_pearson(va[~va.seen], "pred")
        seen = within_env_pearson(va[va.seen], "pred")
        rows.append({"fold": year, **score(va, "pred"), "train_r": train_r,
                     "seen_r": seen.mean(), "unseen_r": unseen.mean(), "seconds": fit_s})
        preds.append(va[["Env", "Hybrid", "Year", "seen", TARGET, "level", "pred"]].assign(fold=year))
    return pd.DataFrame(rows), pd.concat(preds, ignore_index=True)


def search(eh, geno, family, log=print):
    """Random search with N_ITER configurations, scored by mean within-env r."""
    records = []
    for i, params in enumerate(ParameterSampler(SPACES[family], N_ITER, random_state=SEED)):
        res, _ = evaluate_config(eh, geno, family, params)
        rec = {"family": family, "config": i, "params": repr({k: (float(v) if isinstance(v, np.floating) else v)
                                                              for k, v in params.items()}),
               "mean_env_r": res.mean_env_r.mean(), "std_env_r": res.mean_env_r.std(),
               "train_r": res.train_r.mean(), "RMSE": res.RMSE.mean(), "seconds": res.seconds.sum()}
        rec.update({f"r_{f}": r for f, r in zip(res.fold, res.mean_env_r)})
        records.append(rec)
        log(f"{family:14s} {i:2d} r={rec['mean_env_r']:.3f} train={rec['train_r']:.3f} "
            f"{rec['seconds']:.0f}s {rec['params']}")
    return pd.DataFrame(records)


def prequential(results: pd.DataFrame) -> pd.DataFrame:
    """Honest check of the selection step: for year V use the configuration that
    was best on the validation years before V, then score it on V."""
    rows = []
    for family, g in results.groupby("family", sort=False):
        for i, year in enumerate(CV_VAL_YEARS[1:], start=1):
            earlier = [f"r_{y}" for y in CV_VAL_YEARS[:i]]
            best = g.loc[g[earlier].mean(axis=1).idxmax()]
            rows.append({"family": family, "fold": year, "config": best["config"],
                         "mean_env_r": best[f"r_{year}"]})
    return pd.DataFrame(rows)


def drop_outlier_plots(z_max=5.0):
    """Training filter: rebuild (Env, Hybrid) means without plots whose robust
    z-score inside their environment exceeds z_max. Validation rows are untouched."""
    trait = load_trait()
    trait = trait[trait["Year"] < LOCKED_TEST_YEAR].dropna(subset=[TARGET])
    g = trait.groupby("Env")[TARGET]
    dev = trait[TARGET] - g.transform("median")
    mad = dev.abs().groupby(trait["Env"]).transform("median")
    clean = env_hybrid_table(trait[(dev / (1.4826 * mad)).abs() <= z_max])
    clean = clean.set_index(["Env", "Hybrid"])[TARGET]

    def apply(tr):
        y = clean.reindex(pd.MultiIndex.from_frame(tr[["Env", "Hybrid"]])).to_numpy()
        return tr.assign(**{TARGET: y}).dropna(subset=[TARGET])

    return apply


def bootstrap_diff(pred_a, pred_b, n=10000):
    """Paired bootstrap over validation environments of r(a) - r(b)."""
    d = (within_env_pearson(pred_a, "pred") - within_env_pearson(pred_b, "pred")).to_numpy()
    rng = np.random.default_rng(SEED)
    boot = d[rng.integers(0, len(d), (n, len(d)))].mean(axis=1)
    return {"diff": d.mean(), "ci_low": np.quantile(boot, 0.025),
            "ci_high": np.quantile(boot, 0.975), "n_env": len(d)}
