"""Models for ranking hybrids inside an environment.

Every model has the same two parts:

    prediction = level + deviation

* level: the mean yield of the location in the training years (global mean for a
  new location). It matters for MAE / RMSE but not for the within-environment r.
* deviation: a regression model of y minus its environment mean. This part sets
  the ranking inside an environment, which is what the competition metric scores.

Features for the deviation model (class HybridFeatures), all fitted on the
training rows of a fold only:

* hybrid, parent-1 and parent-2 effects: mean past deviation and log count
  (target encoding) plus a "hybrid seen" flag. For the training rows they are
  cross-fitted by year (the effects for year Y come from the other training
  years), so no row sees its own yield through a feature.
* environment features (e.g. weather of the 120 days after planting), missing
  values filled with the training median.
* genotype: SNPs mean-imputed and reduced with PCA fitted on training hybrids.

The data come from src/preprocess.py (data/processed/).
"""
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import (BaggingRegressor, HistGradientBoostingRegressor,
                              RandomForestRegressor)
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from .data import TARGET

SEED = 0


def deviation(X, y):
    """Yield minus the mean of its own environment."""
    y = pd.Series(np.asarray(y, float), index=X.index)
    return (y - y.groupby(X["Env"]).transform("mean")).to_numpy()


class HybridFeatures:
    """Builds the feature matrix of one fold (see module docstring)."""

    def __init__(self, genotypes, env_cols, n_components=50):
        self.genotypes = genotypes
        self.env_cols = list(env_cols)
        self.n_components = n_components

    # -- target encodings of hybrid and parents
    @staticmethod
    def _effects(X, dev):
        d = pd.DataFrame({"Hybrid": X["Hybrid"].to_numpy(), "P1": X["P1"].to_numpy(),
                          "P2": X["P2"].to_numpy(), "dev": dev})
        hyb = d.groupby("Hybrid")["dev"].agg(["mean", "size"])
        par = (pd.concat([d[["P1", "dev"]].rename(columns={"P1": "P"}),
                          d[["P2", "dev"]].rename(columns={"P2": "P"})])
                 .dropna().groupby("P")["dev"].agg(["mean", "size"]))
        return hyb, par

    @staticmethod
    def _encode(X, hyb, par):
        cols = []
        for key, table in (("Hybrid", hyb), ("P1", par), ("P2", par)):
            cols.append(X[key].map(table["mean"]).fillna(0.0).to_numpy(float))
            cols.append(np.log1p(X[key].map(table["size"]).fillna(0.0).to_numpy(float)))
        cols.append(X["Hybrid"].isin(hyb.index).to_numpy(float))
        return np.column_stack(cols)

    # -- genotype principal components, one row per hybrid
    def _genotype(self, X):
        hybs = pd.Index(X["Hybrid"].unique())
        G = self.genotypes.reindex(hybs).to_numpy(np.float32)       # unknown hybrid: all NaN
        G = np.where(np.isnan(G), self.snp_mean_, G)
        return self.pca_.transform(G)[hybs.get_indexer(X["Hybrid"])]

    def _assemble(self, X, effects):
        env = X[self.env_cols].fillna(self.env_median_).to_numpy(float)
        return np.hstack([effects, env, self._genotype(X)]).astype(np.float32)

    def fit_transform(self, X, y):
        dev = deviation(X, y)
        self.hyb_, self.par_ = self._effects(X, dev)
        self.env_median_ = X[self.env_cols].median()
        hybs = pd.Index(X["Hybrid"].unique())
        G = self.genotypes.reindex(hybs[hybs.isin(self.genotypes.index)]).to_numpy(np.float32)
        self.snp_mean_ = np.nan_to_num(np.nanmean(G, axis=0))
        self.pca_ = PCA(n_components=self.n_components, svd_solver="randomized",
                        random_state=SEED).fit(np.where(np.isnan(G), self.snp_mean_, G))
        # cross-fitted effects for the training rows
        year = X["Year"].to_numpy()
        effects = np.zeros((len(X), 7))
        for yr in np.unique(year):
            own = year == yr
            hyb, par = self._effects(X[~own], dev[~own])
            effects[own] = self._encode(X[own], hyb, par)
        return self._assemble(X, effects)

    def transform(self, X):
        return self._assemble(X, self._encode(X, self.hyb_, self.par_))


def make_estimator(family, params):
    """Deviation model of one family. `params` are that family's hyperparameters."""
    p = dict(params)
    if family == "Ridge":
        return make_pipeline(StandardScaler(), Ridge(**p))
    if family == "Decision tree":
        return DecisionTreeRegressor(random_state=SEED, **p)
    if family == "Bagged trees":
        tree = DecisionTreeRegressor(min_samples_leaf=p.pop("min_samples_leaf", 1),
                                     max_depth=p.pop("max_depth", None))
        return BaggingRegressor(tree, n_jobs=-1, random_state=SEED, **p)
    if family == "Random forest":
        return RandomForestRegressor(n_jobs=-1, random_state=SEED, **p)
    if family == "HistGB":
        return HistGradientBoostingRegressor(early_stopping=False, random_state=SEED, **p)
    if family == "MLP":
        # fixed number of epochs (chosen on an inner split), no random early-stopping split
        return make_pipeline(StandardScaler(),
                             MLPRegressor(early_stopping=False, random_state=SEED, **p))
    raise ValueError(family)


def location_level(train, rows):
    """Location mean of the training rows (global mean for a new location)."""
    loc = train.groupby("Location")[TARGET].mean()
    return rows["Location"].map(loc).fillna(train[TARGET].mean()).to_numpy(float)


def fit_fold(train, valid, specs, genotypes):
    """Fit every model in `specs` on `train` and predict `valid`.

    specs: {name: (family, params, n_components, env_cols)}
    The feature matrix is built once per (n_components, env_cols) and shared.
    Returns {name: (train deviation prediction, valid deviation prediction)}.
    The train prediction uses the cross-fitted features, like a validation row.
    """
    cache, out = {}, {}
    dev = deviation(train, train[TARGET])
    for name, (family, params, n_comp, env_cols) in specs.items():
        key = (n_comp, tuple(env_cols))
        if key not in cache:
            feats = HybridFeatures(genotypes, env_cols, n_comp)
            cache[key] = (feats.fit_transform(train, train[TARGET]), feats.transform(valid))
        Z_tr, Z_va = cache[key]
        est = make_estimator(family, params).fit(Z_tr, dev)
        out[name] = (est.predict(Z_tr), est.predict(Z_va))
    return out


def stacking_meta(oof_preds, oof_dev):
    """Meta-model of the stack: non-negative linear weights on the base predictions."""
    return LinearRegression(positive=True).fit(oof_preds, oof_dev)
