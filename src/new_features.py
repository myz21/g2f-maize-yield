"""Extra genotype features from a closer look at the data (notebook 09).

Three groups, all built from training rows only and cross-fitted by year for the
training rows (the values for year Y come from the other training years), like the
hybrid and parent effects in src/models.py:

* height (A): mean height deviation (height minus its field mean) of the hybrid
  and of each parent in earlier trials.
* flowering_heat (B): the parents' mean silking-day deviation, alone and multiplied
  by a few centred weather variables of the field.
* stability (C): Finlay-Wilkinson slope, per parent, the slope of its hybrids' yield deviation on the
  field mean yield, shrunk towards 0 for parents seen in few fields, multiplied by the
  expected level of the field (location mean in the training years minus the overall
  mean). The real mean of a new field is never used.

Height and silking days are measured during the season, so they are only used as
averages over earlier trials, never for the row being predicted.
"""
import numpy as np
import pandas as pd

from .data import TARGET, TRAIN_DIR

GROUPS = {
    "height": ["height_hybrid", "height_p1", "height_p2"],
    "flowering_heat": ["flowering_parents", "flowering_x_tmax", "flowering_x_soil_wet", "flowering_x_gdd"],
    "stability": ["stability_p1", "stability_p2"],
}
WX_FLOWERING = ["wx_season_tmax", "wx_season_soil_wet", "wx_season_gdd"]


def trait_table(max_year):
    """Mean plant height and silking days per (Env, Hybrid), as deviations from the field mean.

    Only years below max_year are read (pass 2025 during development)."""
    cols = ["Env", "Year", "Hybrid", "Plant_Height_cm", "Silk_DAP_days"]
    t = pd.read_csv(TRAIN_DIR / "1_Training_Trait_Data_2014_2025.csv", usecols=cols)
    t = t[t.Year < max_year].groupby(["Env", "Hybrid"])[["Plant_Height_cm", "Silk_DAP_days"]].mean()
    dev = t - t.groupby(level="Env").transform("mean")
    return dev.rename(columns={"Plant_Height_cm": "h_dev", "Silk_DAP_days": "s_dev"})


def _parent_long(d, cols):
    """Stack P1 and P2 so every row counts once for each of its parents."""
    a = d[["P1", *cols]].rename(columns={"P1": "P"})
    b = d[["P2", *cols]].rename(columns={"P2": "P"})
    return pd.concat([a, b]).dropna(subset=["P"])


class TraitFeatures:
    def __init__(self, traits, shrink=20.0):
        self.traits = traits
        self.shrink = shrink

    # -- tables learned from a set of training rows
    def _tables(self, X, dev):
        d = X[["Env", "Hybrid", "P1", "P2", "Location"]].copy()
        d["dev"] = dev
        d["y"] = X[TARGET].to_numpy()
        d = d.join(self.traits, on=["Env", "Hybrid"])
        tab = {}
        # A and B: hybrid and parent means of the trait deviations
        tab["height_hybrid"] = d.groupby("Hybrid")["h_dev"].mean()
        long = _parent_long(d, ["h_dev", "s_dev"])
        tab["height_par"] = long.groupby("P")["h_dev"].mean()
        tab["flowering_parents"] = long.groupby("P")["s_dev"].mean()
        # C: Finlay-Wilkinson slope per parent, x = field mean yield minus the mean of field means
        env_mean = d.groupby("Env")["y"].mean()
        d["e"] = d["Env"].map(env_mean - env_mean.mean())
        long = _parent_long(d, ["e", "dev", "Env"])
        g = long.groupby("P")
        ec = long["e"] - g["e"].transform("mean")
        dc = long["dev"] - g["dev"].transform("mean")
        sxy = (ec * dc).groupby(long["P"]).sum()
        sxx = (ec * ec).groupby(long["P"]).sum()
        n_env = g["Env"].nunique()
        b = (sxy / sxx.where(sxx > 0)).fillna(0.0)
        b = b.where(n_env >= 3, 0.0) * n_env / (n_env + self.shrink)
        tab["stability"] = b
        # expected field level: location mean of the training rows minus their overall mean
        tab["loc_level"] = d.groupby("Location")["y"].mean() - d["y"].mean()
        return tab

    def _encode(self, X, tab):
        out = pd.DataFrame(index=X.index)
        out["height_hybrid"] = X["Hybrid"].map(tab["height_hybrid"])
        out["height_p1"] = X["P1"].map(tab["height_par"])
        out["height_p2"] = X["P2"].map(tab["height_par"])
        silk = pd.concat([X["P1"].map(tab["flowering_parents"]), X["P2"].map(tab["flowering_parents"])], axis=1).mean(axis=1)
        out["flowering_parents"] = silk
        for c in WX_FLOWERING:
            out[f"flowering_x_{c.removeprefix('wx_season_')}"] = silk.fillna(0.0) * (X[c].fillna(self.wx_mean_[c]) - self.wx_mean_[c])
        level = X["Location"].map(tab["loc_level"]).fillna(0.0)
        out["stability_p1"] = X["P1"].map(tab["stability"]).fillna(0.0) * level
        out["stability_p2"] = X["P2"].map(tab["stability"]).fillna(0.0) * level
        return out.fillna(0.0)        # unknown hybrid or parent: average (0)

    def fit_transform(self, X, dev):
        self.wx_mean_ = X[WX_FLOWERING].mean()
        self.tab_ = self._tables(X, dev)
        year = X["Year"].to_numpy()
        parts = []
        for yr in np.unique(year):
            own = year == yr
            parts.append(self._encode(X[own], self._tables(X[~own], dev[~own])))
        return pd.concat(parts).loc[X.index]

    def transform(self, X):
        return self._encode(X, self.tab_)
