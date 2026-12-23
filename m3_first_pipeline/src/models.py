"""M3 candidate models: location level + a model of the within-environment deviation."""
import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from .features import HybridFeatures, centred_target

SEED = 0
FEATURE_PARAMS = ("genotype", "n_components", "interactions")


def make_estimator(family: str, params: dict):
    """The final estimator (with scaling for ridge) as a Pipeline."""
    p = {k: v for k, v in params.items() if k not in FEATURE_PARAMS}
    if family == "Ridge":
        return Pipeline([("scale", StandardScaler()), ("model", Ridge(**p))])
    if family == "Decision tree":
        return Pipeline([("model", DecisionTreeRegressor(random_state=SEED, **p))])
    if family == "Random forest":
        return Pipeline([("model", RandomForestRegressor(
            n_estimators=100, max_samples=0.3, n_jobs=-1, random_state=SEED, **p))])
    if family == "HistGB":
        return Pipeline([("model", HistGradientBoostingRegressor(
            early_stopping=False, random_state=SEED, **p))])
    raise ValueError(family)


class YieldModel(BaseEstimator, RegressorMixin):
    """prediction = location mean of the training years + model(features)."""

    def __init__(self, family="Ridge", params=None, genotypes=None):
        self.family = family
        self.params = params
        self.genotypes = genotypes

    def fit(self, X, y):
        params = dict(self.params or {})
        y = np.asarray(y, float)
        self.global_mean_ = y.mean()
        self.loc_mean_ = X.assign(_y=y).groupby("Location")["_y"].mean()
        self.features_ = HybridFeatures(self.genotypes, random_state=SEED,
                                        **{k: params[k] for k in FEATURE_PARAMS if k in params})
        Z = self.features_.fit_transform(X, y)
        self.estimator_ = make_estimator(self.family, params).fit(Z, centred_target(X, y))
        # predictions on the training matrix the model was fitted on (cross-fitted effects)
        self.train_pred_ = self.level(X) + self.estimator_.predict(Z)
        return self

    def level(self, X):
        return X["Location"].map(self.loc_mean_).fillna(self.global_mean_).to_numpy(float)

    def predict(self, X):
        return self.level(X) + self.estimator_.predict(self.features_.transform(X))
