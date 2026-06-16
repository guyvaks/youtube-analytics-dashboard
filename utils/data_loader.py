import pandas as pd
import numpy as np
import streamlit as st
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
REC_CSV = BASE_DIR / "youtube recommendation dataset.csv"
ANA_CSV = BASE_DIR / "youtube_analytics_dataset.csv"
ANA_PARQUET = BASE_DIR / "youtube_analytics_dataset.parquet"

CATEGORY_MAP = {
    "gamingg": "Gaming",
    "MUsic": "Music",
    "music": "Music",
    "Tech ": "Tech",
    "Ed": "Education",
    "COMEDY": "Comedy",
}

SAMPLE_SIZE = 100_000


def rec_data_available() -> bool:
    return REC_CSV.exists()


@st.cache_data(show_spinner="Loading recommendation data...")
def load_rec_raw() -> pd.DataFrame:
    if not REC_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(REC_CSV, low_memory=False)
    return df


@st.cache_data(show_spinner="Loading analytics data...")
def load_analytics() -> pd.DataFrame:
    if ANA_PARQUET.exists():
        df = pd.read_parquet(ANA_PARQUET)
    else:
        df = pd.read_csv(ANA_CSV)
    return df


def clean_rec(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {}
    df = df.copy()

    # --- liked column ---
    before_liked = df["liked"].value_counts(dropna=False).to_dict()
    liked_map = {"yes": 1, "no": 0, "1": 1, "0": 0, 1: 1, 0: 0}
    df["liked_clean"] = df["liked"].map(liked_map)
    invalid_liked = df["liked_clean"].isna().sum()
    stats["liked"] = {
        "before": before_liked,
        "invalid_removed": int(invalid_liked),
    }

    # --- category column ---
    before_cat = df["category"].value_counts().to_dict()
    df["category_clean"] = df["category"].replace(CATEGORY_MAP)
    after_cat = df["category_clean"].value_counts().to_dict()
    stats["category"] = {"before_unique": len(before_cat), "after_unique": len(after_cat)}

    # --- watch_percent ---
    inf_count = np.isinf(df["watch_percent"]).sum()
    df["watch_percent_clean"] = df["watch_percent"].replace([np.inf, -np.inf], np.nan)
    stats["watch_percent"] = {"inf_removed": int(inf_count)}

    return df, stats


@st.cache_data(show_spinner="Cleaning data...")
def load_rec_cleaned(sample: bool = True) -> tuple[pd.DataFrame, dict]:
    df = load_rec_raw()
    if sample:
        df = df.sample(n=min(SAMPLE_SIZE, len(df)), random_state=42).reset_index(drop=True)
    df, stats = clean_rec(df)
    return df, stats


def get_kpis(rec: pd.DataFrame, ana: pd.DataFrame) -> dict:
    kpis = {
        "ana_rows": len(ana),
        "ana_avg_engagement": ana["engagement_rate"].mean() * 100,
        "ana_avg_views": ana["view_count"].mean(),
        "ana_avg_likes": ana["like_count"].mean(),
    }
    if not rec.empty:
        kpis.update({
            "rec_rows": len(rec),
            "rec_rec_rate": rec["recommended"].mean() * 100,
            "rec_ctr": rec["clicked"].mean() * 100,
            "rec_comment_rate": rec["commented"].mean() * 100,
            "rec_sub_rate": rec["subscribed_after"].mean() * 100,
        })
    return kpis
