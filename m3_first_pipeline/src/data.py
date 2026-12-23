"""Data loading and table preparation for the G2F 2026 maize yield project.

All functions are pure: they read the raw competition files and return tables.
Nothing here is fitted on data, so these steps cannot leak information between
training and validation years. Anything that learns from data (imputation,
scaling, PCA, models) lives in scikit-learn pipelines in the notebooks / models.
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"   # shared data/ folder of the repo
TRAIN_DIR = DATA_DIR / "Training_Data"
TEST_DIR = DATA_DIR / "Testing_Data"

TARGET = "Yield_Mg_ha"

# Trait columns that are measured in the field during or after the season.
# They are not available for the 2026 test set, so using them as features
# would be target leakage.
LEAKAGE_COLS = [
    "Stand_Count_plants", "Pollen_DAP_days", "Silk_DAP_days", "Plant_Height_cm",
    "Ear_Height_cm", "Root_Lodging_plants", "Stalk_Lodging_plants",
    "Grain_Moisture", "Twt_kg_m3", "Date_Harvested",
]
# Identifier / layout columns with no predictive meaning for a new year.
ID_COLS = ["Experiment", "Replicate", "Block", "Plot", "Range", "Pass",
           "Hybrid_orig_name", "Plot_Area_ha"]

# Year split used throughout the project (see notebooks/02_split_and_baseline).
CV_VAL_YEARS = [2021, 2022, 2023, 2024]   # forward-chaining validation folds
LOCKED_TEST_YEAR = 2025                    # opened only once, at the end (M4)


def location(env: pd.Series) -> pd.Series:
    """'DEH1_2014' -> 'DEH1'."""
    return env.str.rsplit("_", n=1).str[0]


def split_parents(hybrid: pd.Series) -> pd.DataFrame:
    """'A/B' -> P1='A', P2='B'; NaN when the name has no single '/'."""
    parts = hybrid.str.split("/")
    ok = parts.str.len() == 2
    return pd.DataFrame({
        "P1": parts.str[0].where(ok),
        "P2": parts.str[1].where(ok),
    }, index=hybrid.index)


def load_trait(path: Path = TRAIN_DIR / "1_Training_Trait_Data_2014_2025.csv") -> pd.DataFrame:
    """Plot-level training records, with leakage and ID columns removed."""
    df = pd.read_csv(path, low_memory=False)
    df = df.drop(columns=[c for c in LEAKAGE_COLS + ID_COLS if c in df.columns])
    df["Location"] = location(df["Env"])
    return df


def env_hybrid_table(trait: pd.DataFrame) -> pd.DataFrame:
    """One row per (Env, Hybrid): mean yield over replicate plots.

    The competition predicts one value per environment and hybrid, so this is
    the unit we train and evaluate on. Plots without yield are dropped.
    """
    d = trait.dropna(subset=[TARGET])
    out = (d.groupby(["Env", "Hybrid"], as_index=False)
             .agg(Year=("Year", "first"), Location=("Location", "first"),
                  n_plots=(TARGET, "size"), **{TARGET: (TARGET, "mean")}))
    return out.join(split_parents(out["Hybrid"]))


def load_test_template(path: Path = TEST_DIR / "1_Submission_Template_2026.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Year"] = 2026
    df["Location"] = location(df["Env"])
    return df.join(split_parents(df["Hybrid"]))


def load_genotypes(path: Path = TRAIN_DIR / "5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt") -> pd.DataFrame:
    """Hybrid x SNP matrix coded 0 / 0.5 / 1 (NaN = missing)."""
    g = pd.read_csv(path, sep="\t", skiprows=1, index_col=0, na_values="NA")
    g.index.name = "Hybrid"
    return g.loc[:, ~g.columns.str.startswith("Unnamed")].astype("float32")


def seasonal_weather(paths=(TRAIN_DIR / "4_Training_Weather_Data_2014_2025_seasons_only.csv",
                            TEST_DIR / "4_Testing_Weather_Data_2026_seasons_only.csv")) -> pd.DataFrame:
    """Growing-season weather summaries, one row per environment.

    Each environment's summary uses only that environment's own days, so
    combining the training and test files here does not leak information.
    """
    wx = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
    g = wx.groupby("Env")
    return pd.DataFrame({
        "wx_T_mean": g["T2M"].mean(),
        "wx_Tmax_mean": g["T2M_MAX"].mean(),
        "wx_Tmin_mean": g["T2M_MIN"].mean(),
        "wx_hot_days": g["T2M_MAX"].apply(lambda s: (s > 32).sum()),
        "wx_precip": g["PRECTOTCORR"].sum(),
        "wx_rh": g["RH2M"].mean(),
        "wx_rad": g["ALLSKY_SFC_SW_DWN"].mean(),
        "wx_soil_wet": g["GWETROOT"].mean(),
        "wx_days": g.size(),
    })
