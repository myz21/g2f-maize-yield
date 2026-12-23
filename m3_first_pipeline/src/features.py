"""Feature construction for the M3 candidate models.

HybridFeatures is a scikit-learn transformer: everything it learns (hybrid and
parent effects, SNP imputation and PCA, weather medians and scaling) comes from
the rows given to fit / fit_transform, i.e. the training years of a fold.

The hybrid and parent effects are target encodings. For the training rows they
are cross-fitted by year (fit_transform computes the effects of year Y from the
other training years), so a row never sees its own yield through a feature.
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA

WX_COLS = ["wx_T_mean", "wx_Tmax_mean", "wx_Tmin_mean", "wx_hot_days", "wx_precip",
           "wx_rh", "wx_rad", "wx_soil_wet", "wx_days"]


def centred_target(X: pd.DataFrame, y) -> np.ndarray:
    """Yield minus the mean of its own environment (training rows only)."""
    y = pd.Series(np.asarray(y, float), index=X.index)
    return (y - y.groupby(X["Env"]).transform("mean")).to_numpy()


class HybridFeatures(BaseEstimator, TransformerMixin):
    """Columns: effects (7), weather (9), genotype block, optional SNP x weather.

    genotype: "none", "pc" (first n_components principal components) or "snp" (all SNPs).
    """

    def __init__(self, genotypes=None, genotype="pc", n_components=50,
                 interactions=False, random_state=0):
        self.genotypes = genotypes
        self.genotype = genotype
        self.n_components = n_components
        self.interactions = interactions
        self.random_state = random_state

    @staticmethod
    def _effects(X, resid):
        d = pd.DataFrame({"Hybrid": X["Hybrid"], "P1": X["P1"], "P2": X["P2"], "r": resid})
        hyb = d.groupby("Hybrid")["r"].agg(["mean", "size"])
        par = (pd.concat([d[["P1", "r"]].rename(columns={"P1": "P"}),
                          d[["P2", "r"]].rename(columns={"P2": "P"})])
                 .dropna().groupby("P")["r"].agg(["mean", "size"]))
        return hyb, par

    @staticmethod
    def _encode(X, hyb, par):
        cols = []
        for key, table in (("Hybrid", hyb), ("P1", par), ("P2", par)):
            n = X[key].map(table["size"]).fillna(0).to_numpy(float)
            cols += [X[key].map(table["mean"]).fillna(0).to_numpy(float), np.log1p(n)]
        cols.append((X["Hybrid"].map(hyb["size"]).notna()).to_numpy(float))
        return np.column_stack(cols)

    def _fit_state(self, X, y):
        resid = centred_target(X, y)
        self.hyb_, self.par_ = self._effects(X, resid)
        wx = X[WX_COLS]
        self.wx_median_ = wx.median()
        filled = wx.fillna(self.wx_median_)
        self.wx_mean_, self.wx_std_ = filled.mean(), filled.std().replace(0, 1)

        if self.genotype != "none":
            hybs = pd.Index(X["Hybrid"].unique())
            G = self.genotypes.reindex(hybs[hybs.isin(self.genotypes.index)]).to_numpy(np.float32)
            self.snp_mean_ = np.nan_to_num(np.nanmean(G, axis=0))
            if self.genotype == "pc":
                G = np.where(np.isnan(G), self.snp_mean_, G)
                self.pca_ = PCA(n_components=self.n_components, svd_solver="randomized",
                                random_state=self.random_state).fit(G)
        return resid

    def _genotype_block(self, X):
        hybs = pd.Index(X["Hybrid"].unique())
        G = self.genotypes.reindex(hybs).to_numpy(np.float32)     # unknown hybrid: all NaN
        G = np.where(np.isnan(G), self.snp_mean_, G)
        Z = self.pca_.transform(G) if self.genotype == "pc" else G - self.snp_mean_
        return Z.astype(np.float32)[hybs.get_indexer(X["Hybrid"])]

    def _assemble(self, X, effects):
        wx = X[WX_COLS].fillna(self.wx_median_)
        blocks = [effects.astype(np.float32), wx.to_numpy(np.float32)]
        if self.genotype != "none":
            Z = self._genotype_block(X)
            blocks.append(Z)
            if self.interactions:
                w = ((wx - self.wx_mean_) / self.wx_std_).to_numpy(np.float32)
                top = Z[:, :10]
                blocks.append((top[:, :, None] * w[:, None, :]).reshape(len(X), -1))
        return np.hstack(blocks)

    def fit(self, X, y):
        self._fit_state(X, y)
        return self

    def transform(self, X):
        return self._assemble(X, self._encode(X, self.hyb_, self.par_))

    def fit_transform(self, X, y):
        resid = self._fit_state(X, y)
        year = X["Year"].to_numpy()
        effects = np.zeros((len(X), 7))
        for yr in np.unique(year):
            own = year == yr
            hyb, par = self._effects(X[~own], resid[~own])
            effects[own] = self._encode(X[own], hyb, par)
        return self._assemble(X, effects)
