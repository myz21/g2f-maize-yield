"""Baseline models as scikit-learn estimators.

All estimators take a DataFrame X with the columns Env, Location, Hybrid, P1, P2
(one row per environment x hybrid) and the absolute yield y. Everything they
learn (means, hybrid effects, PCA, ridge weights) comes from the rows passed to
fit(), i.e. the training years only.

Predictions are built as   location mean + hybrid effect.
The location mean sets the level, which matters for MAE/RMSE but not for the
within-environment correlation. The hybrid effect sets the ranking inside an
environment, which is what the competition metric scores.
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline


class _LocationLevel(BaseEstimator, RegressorMixin):
    """Shared part: global mean, location means, environment-centred residuals."""

    def _fit_level(self, X, y):
        y = pd.Series(np.asarray(y, float), index=X.index)
        self.global_mean_ = float(y.mean())
        self.loc_mean_ = y.groupby(X["Location"]).mean()
        # residual = yield minus its own environment's mean (training envs only)
        return y - y.groupby(X["Env"]).transform("mean")

    def _level(self, X):
        return X["Location"].map(self.loc_mean_).fillna(self.global_mean_).to_numpy(float)


class LocationHybridMean(_LocationLevel):
    """Location mean + the hybrid's average environment-centred yield.

    use_hybrid=False gives the location mean only (no ranking information).
    use_parents=True gives unseen hybrids the mean effect of their parents.
    """

    def __init__(self, use_hybrid=True, use_parents=False):
        self.use_hybrid = use_hybrid
        self.use_parents = use_parents

    def fit(self, X, y):
        resid = self._fit_level(X, y)
        self.hyb_effect_ = resid.groupby(X["Hybrid"]).mean()
        # parent effect: mean effect of all training hybrids that contain the parent
        h = pd.DataFrame({"eff": self.hyb_effect_})
        par = X.drop_duplicates("Hybrid").set_index("Hybrid")[["P1", "P2"]]
        h = h.join(par)
        long = pd.concat([h[["P1", "eff"]].rename(columns={"P1": "P"}),
                          h[["P2", "eff"]].rename(columns={"P2": "P"})]).dropna()
        self.par_effect_ = long.groupby("P")["eff"].mean()
        return self

    def predict(self, X):
        eff = np.zeros(len(X))
        if self.use_hybrid:
            hyb = X["Hybrid"].map(self.hyb_effect_)
            if self.use_parents:
                par = pd.concat([X["P1"].map(self.par_effect_),
                                 X["P2"].map(self.par_effect_)], axis=1).mean(axis=1)
                hyb = hyb.fillna(par)
            eff = hyb.fillna(0.0).to_numpy(float)
        return self._level(X) + eff


class GenotypeRidge(_LocationLevel):
    """Location mean + ridge regression of hybrid effects on SNP principal components.

    The SNP pipeline (mean imputation, PCA, ridge) is fitted on the genotypes
    of training hybrids only. Hybrids without genotype get effect 0.
    """

    def __init__(self, genotypes=None, n_components=50, alpha=10.0, random_state=0):
        self.genotypes = genotypes
        self.n_components = n_components
        self.alpha = alpha
        self.random_state = random_state

    def fit(self, X, y):
        resid = self._fit_level(X, y)
        eff = resid.groupby(X["Hybrid"]).mean()
        eff = eff[eff.index.isin(self.genotypes.index)]
        self.snp_model_ = make_pipeline(
            SimpleImputer(strategy="mean"),
            PCA(n_components=self.n_components, random_state=self.random_state),
            Ridge(alpha=self.alpha),
        )
        self.snp_model_.fit(self.genotypes.loc[eff.index].to_numpy(), eff.to_numpy())
        return self

    def predict(self, X):
        hybs = pd.Index(X["Hybrid"].unique())
        known = hybs[hybs.isin(self.genotypes.index)]
        eff = pd.Series(self.snp_model_.predict(self.genotypes.loc[known].to_numpy()), index=known)
        return self._level(X) + X["Hybrid"].map(eff).fillna(0.0).to_numpy(float)
