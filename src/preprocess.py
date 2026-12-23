"""Stateless preprocessing: clean the raw files and build model-ready tables.

Every value here is computed from one plot or from one environment's own records.
Nothing is fitted across environments or years, so these steps cannot leak
information between training and validation years. Steps that learn from data
(imputation, scaling, PCA, target encodings) must be fitted inside each CV fold
and are deliberately not done here.

Outputs (written by ``run()`` to ``data/processed/``, which is git-ignored):
  plots_clean.parquet   one row per field plot, after row cleaning
  env_hybrid.parquet    one row per (Env, Hybrid): mean yield of the replicate plots
  env_features.parquet  one row per environment (training and 2026): weather, soil,
                        metadata and EC features, with missing-data flags
  test_rows.parquet     the 2026 submission rows (Env, Hybrid, parents)

The tables keep the 2025 rows. 2025 is the locked local test year: downstream code
must drop it for development work (``Year < LOCKED_TEST_YEAR``).
"""
import re

import numpy as np
import pandas as pd

from .data import (DATA_DIR, ID_COLS, LEAKAGE_COLS, LOCKED_TEST_YEAR, TARGET, TEST_DIR,
                   TRAIN_DIR, split_parents)

PROCESSED_DIR = DATA_DIR / "processed"

# Generic check names: the same label stands for different commercial hybrids at
# different sites, so the name does not identify a genotype.
GENERIC_HYBRID = re.compile(r"^(COMMERCIAL\d*|LOCAL_CHECK)$")

# Weather window in days after planting. Every training harvest came at least 124
# days after planting, so days 0-119 are inside the growing season everywhere.
# The weather files start 14 days before planting and (in training) end 14 days
# after harvest. The 2026 file ends on 9 Nov because harvest dates are not released.
WINDOW_DAYS = 120
PHASES = {"veg": (0, 60), "rep": (60, 120)}   # roughly: before / after flowering

SOIL_COLS = {
    "1:1 Soil pH": "soil_ph",
    "Organic Matter LOI %": "soil_om",
    "Nitrate-N ppm N": "soil_nitrate",
    "Potassium ppm K": "soil_k",
    "Mehlich P-III ppm P": "soil_p",
    "CEC/Sum of Cations me/100g": "soil_cec",
    "% Sand": "soil_sand",
    "% Silt": "soil_silt",
    "% Clay": "soil_clay",
}
LAT = "Weather_Station_Latitude (in decimal numbers NOT DMS)"
LON = "Weather_Station_Longitude (in decimal numbers NOT DMS)"


# ---------------------------------------------------------------- plots / rows

def read_raw_trait():
    return pd.read_csv(TRAIN_DIR / "1_Training_Trait_Data_2014_2025.csv", low_memory=False)


def robust_z(raw):
    """Robust z-score of yield within its own environment (median and MAD)."""
    g = raw.groupby("Env")[TARGET]
    med = g.transform("median")
    mad = g.transform(lambda s: (s - s.median()).abs().median())
    return (raw[TARGET] - med) / (1.4826 * mad)


def clean_plots(raw):
    """Row cleaning of the plot table. Returns (clean table, step log)."""
    log = []
    d = raw.copy()

    def step(name, keep, why):
        log.append({"step": name, "rows_before": len(d), "removed": int((~keep).sum()), "why": why})
        return d[keep].copy()

    d = step("missing yield", d[TARGET].notna(),
             "no label to learn from")
    d = step("generic check name", ~d["Hybrid"].astype(str).str.match(GENERIC_HYBRID),
             "name is not one genotype")

    d["robust_z"] = robust_z(d)
    d["outlier_z5"] = d["robust_z"].abs() > 5          # flagged, not removed
    # Location from Field_Location, so MOH1_1_2018 and MOH1_2_2018 share history with MOH1.
    d["Location"] = d["Field_Location"]
    keep_layout = ["Replicate", "Block"]               # kept for a possible BLUE target
    d = d.drop(columns=[c for c in LEAKAGE_COLS + ID_COLS if c in d.columns and c not in keep_layout])
    log = pd.DataFrame(log)
    log["rows_after"] = log["rows_before"] - log["removed"]
    return d, log


def env_hybrid_table(plots, genotype_ids=None):
    """One row per (Env, Hybrid): mean yield over replicate plots."""
    out = (plots.groupby(["Env", "Hybrid"], as_index=False)
                .agg(Year=("Year", "first"), Location=("Location", "first"),
                     n_plots=(TARGET, "size"), n_outlier_plots=("outlier_z5", "sum"),
                     **{TARGET: (TARGET, "mean")}))
    out = out.join(split_parents(out["Hybrid"]))
    if genotype_ids is not None:
        out["has_genotype"] = out["Hybrid"].isin(genotype_ids)
    return out


# ---------------------------------------------------------------- environments

def planting_dates(raw_trait):
    """Planting date per environment: training from the trait file (earliest date of
    the environment, which is the date the weather files are aligned to: they start
    exactly 14 days before it), 2026 from the test metadata."""
    tr = raw_trait[["Env", "Date_Planted"]].dropna()
    tr = tr.assign(d=pd.to_datetime(tr["Date_Planted"], format="mixed"))
    train = tr.groupby("Env")["d"].min()
    te = pd.read_csv(TEST_DIR / "2_Testing_Meta_Data_2026.csv")
    test = pd.to_datetime(te.set_index("Env")["Date_Planted"], format="mixed")
    return pd.concat([train, test]).rename("planting_date")


def _gdd(tmax, tmin, base=10.0, cap=30.0):
    """Maize growing degree days (deg C): capped Tmax, floored Tmin."""
    return ((tmax.clip(upper=cap) + tmin.clip(lower=base)) / 2 - base).clip(lower=0)


def weather_features(planting):
    """Weather summaries over a fixed window after planting, same rule for every year."""
    files = [TRAIN_DIR / "4_Training_Weather_Data_2014_2025_seasons_only.csv",
             TEST_DIR / "4_Testing_Weather_Data_2026_seasons_only.csv"]
    wx = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    wx["Date"] = pd.to_datetime(wx["Date"].astype(str), format="%Y%m%d")
    wx["day"] = (wx["Date"] - wx["Env"].map(planting)).dt.days
    wx["gdd"] = _gdd(wx["T2M_MAX"], wx["T2M_MIN"])
    wx["hot"] = (wx["T2M_MAX"] > 32).astype(float)

    feats = {}
    for name, (a, b) in {"season": (0, WINDOW_DAYS), **PHASES}.items():
        w = wx[(wx["day"] >= a) & (wx["day"] < b)].groupby("Env")
        feats.update({
            f"wx_{name}_tmean": w["T2M"].mean(),
            f"wx_{name}_tmax": w["T2M_MAX"].mean(),
            f"wx_{name}_tmin": w["T2M_MIN"].mean(),
            f"wx_{name}_hot_days": w["hot"].sum(),
            f"wx_{name}_gdd": w["gdd"].sum(),
            f"wx_{name}_precip": w["PRECTOTCORR"].sum(),
            f"wx_{name}_rh": w["RH2M"].mean(),
            f"wx_{name}_rad": w["ALLSKY_SFC_SW_DWN"].mean(),
            f"wx_{name}_soil_wet": w["GWETROOT"].mean(),
        })
    out = pd.DataFrame(feats)
    out["wx_window_days"] = wx[(wx["day"] >= 0) & (wx["day"] < WINDOW_DAYS)].groupby("Env").size()
    return out


def soil_features():
    files = [TRAIN_DIR / "3_Training_Soil_Data_2015_2025.csv", TEST_DIR / "3_Testing_Soil_Data_2026.csv"]
    soil = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    return soil.set_index("Env")[list(SOIL_COLS)].rename(columns=SOIL_COLS).apply(pd.to_numeric, errors="coerce")


def meta_features():
    files = [TRAIN_DIR / "2_Training_Meta_Data_2014_2025.csv", TEST_DIR / "2_Testing_Meta_Data_2026.csv"]
    meta = pd.concat([pd.read_csv(f) for f in files], ignore_index=True).set_index("Env")
    irr = meta["Irrigated"].astype("string").str.strip().str.lower()
    prev = meta["Previous_Crop"].astype("string").str.strip().str.lower()
    treat = meta["Treatment"].astype("string").str.strip().str.lower()
    return pd.DataFrame({
        "lat": pd.to_numeric(meta[LAT], errors="coerce"),
        "lon": pd.to_numeric(meta[LON], errors="coerce"),
        "irrigated": irr.map({"yes": 1.0, "no": 0.0}),
        "prev_soybean": np.where(prev.isna(), np.nan, (prev == "soybean").astype(float)),
        "treatment_standard": np.where(treat.isna(), np.nan, treat.str.startswith("standard").astype(float)),
        "treatment": meta["Treatment"],
    }, index=meta.index)


def ec_features():
    files = [TRAIN_DIR / "6_Training_EC_Data_2014_2025.csv", TEST_DIR / "6_Testing_EC_Data_2026.csv"]
    ec = pd.concat([pd.read_csv(f) for f in files], ignore_index=True).set_index("Env")
    return ec.add_prefix("ec_")


def env_feature_table(raw_trait):
    planting = planting_dates(raw_trait)
    parts = {"weather": weather_features(planting), "soil": soil_features(),
             "meta": meta_features(), "ec": ec_features()}
    envs = pd.Index(sorted(set(raw_trait["Env"]) | set(planting.index)), name="Env")
    flags = pd.DataFrame({f"has_{name}": envs.isin(df.index) for name, df in parts.items()}, index=envs)
    year = pd.Series(envs.str[-4:].astype(int), index=envs, name="Year")
    return pd.concat([year, planting.reindex(envs), flags,
                      *[df.reindex(envs) for df in parts.values()]], axis=1)


# ---------------------------------------------------------------- quality checks

def quality_checks(raw_trait, plots, env_features, genotype_ids):
    """Audit table: one row per check, with the count found and what we do about it.

    Pass training-period data only (Year < LOCKED_TEST_YEAR) when reporting numbers.
    """
    hyb = pd.Series(plots["Hybrid"].unique())
    rev = hyb.str.split("/").str[::-1].str.join("/")
    reciprocal = int((rev.isin(set(hyb)) & (rev != hyb)).sum() // 2)
    no_geno = hyb[~hyb.isin(genotype_ids)]
    norm = lambda s: s.str.upper().str.replace(r"\s+", "", regex=True)
    fixable = int(norm(no_geno).isin(set(norm(pd.Series(list(genotype_ids))))).sum())

    y = plots[TARGET]
    env_mean = plots.groupby("Env")[TARGET].mean()
    n_hyb = plots.groupby("Env")["Hybrid"].nunique()
    files = [TRAIN_DIR / "4_Training_Weather_Data_2014_2025_seasons_only.csv",
             TEST_DIR / "4_Testing_Weather_Data_2026_seasons_only.csv"]
    wx = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    soil = soil_features()
    texture = soil[["soil_sand", "soil_silt", "soil_clay"]].sum(axis=1, min_count=3)
    ec = env_features[[c for c in env_features.columns if c.startswith("ec_")]]

    rows = [
        ("exact duplicate plot rows", int(raw_trait.duplicated().sum()), "none expected"),
        ("yield above 25 Mg/ha (implausible)", int((y > 25).sum()), "would be removed"),
        ("yield below 0.5 Mg/ha", int((y < 0.5).sum()), "kept, flagged by robust z"),
        ("hybrid names differing only in case/spaces", int(hyb.groupby(norm(hyb)).size().gt(1).sum()), "would be merged"),
        ("hybrids without genotype", len(no_geno), "kept, imputed inside the model"),
        ("  of these, matched after name normalisation", fixable, "would be renamed"),
        ("reciprocal pairs (A/B and B/A both present)", reciprocal, "kept as separate names, parent effects already pool them"),
        ("environments with fewer than 10 hybrids", int((n_hyb < 10).sum()), "kept for training, not scored by the metric"),
        ("environments with mean yield below 3 Mg/ha", int((env_mean < 3).sum()), "kept, noted as failed trials"),
        ("weather days with Tmax < Tmin", int((wx["T2M_MAX"] < wx["T2M_MIN"]).sum()), "would be set to NaN"),
        ("weather days with negative precipitation", int((wx["PRECTOTCORR"] < 0).sum()), "would be set to NaN"),
        ("soil pH outside 3-10", int(((soil["soil_ph"] < 3) | (soil["soil_ph"] > 10)).sum()), "would be set to NaN"),
        ("soil texture not summing to 100 +/- 5", int(((texture - 100).abs() > 5).sum()), "would be set to NaN"),
        ("constant EC columns", int((ec.nunique() <= 1).sum()), "would be dropped"),
    ]
    return pd.DataFrame(rows, columns=["check", "found", "action"])


# ---------------------------------------------------------------- driver

def genotype_ids():
    g = pd.read_csv(TRAIN_DIR / "5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt",
                    sep="\t", skiprows=1, usecols=[0])
    return set(g.iloc[:, 0])


def run(save=True):
    raw = read_raw_trait()
    plots, log = clean_plots(raw)
    gids = genotype_ids()
    eh = env_hybrid_table(plots, gids)
    env = env_feature_table(raw)
    test = pd.read_csv(TEST_DIR / "1_Submission_Template_2026.csv")[["Env", "Hybrid"]]
    test = test.join(split_parents(test["Hybrid"]))
    test["has_genotype"] = test["Hybrid"].isin(gids)
    out = {"plots_clean": plots, "env_hybrid": eh, "env_features": env, "test_rows": test}
    if save:
        PROCESSED_DIR.mkdir(exist_ok=True)
        for name, df in out.items():
            df.to_parquet(PROCESSED_DIR / f"{name}.parquet")
    return out, log
