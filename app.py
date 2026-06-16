import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from utils.data_loader import load_rec_cleaned, load_analytics, get_kpis, SAMPLE_SIZE, rec_data_available
from utils.charts import (
    bar_category_rate, horizontal_bar, heatmap,
    histogram, scatter, pie, box, violin, PALETTE,
)

st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="▶️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("▶️ YouTube Analytics")

# ── Load data ─────────────────────────────────────────────────────────────────
HAS_REC = rec_data_available()

if HAS_REC:
    rec, clean_stats = load_rec_cleaned(sample=True)
    uploaded_rec = None
else:
    st.sidebar.markdown("### 📂 העלאת Recommendation Dataset")
    uploaded_rec = st.sidebar.file_uploader(
        "העלה את קובץ youtube recommendation dataset.csv",
        type=["csv"],
        help="הקובץ גדול (82MB) — ההעלאה עשויה לקחת כדקה"
    )
    if uploaded_rec is not None:
        with st.spinner("טוען ומנקה נתונים..."):
            df_raw = pd.read_csv(uploaded_rec, low_memory=False)
            df_raw = df_raw.sample(n=min(SAMPLE_SIZE, len(df_raw)), random_state=42).reset_index(drop=True)
            from utils.data_loader import clean_rec
            rec, clean_stats = clean_rec(df_raw)
            HAS_REC = True
        st.sidebar.success("✅ הקובץ נטען בהצלחה!")
    else:
        rec, clean_stats = pd.DataFrame(), {}

ana = load_analytics()
kpis = get_kpis(rec, ana)

if not HAS_REC:
    st.sidebar.info("⬆️ העלה את קובץ ה-CSV כדי לפתוח את כל העמודים.")
    PAGES = ["🏠 Overview", "🎬 Video Performance", "📈 Content Strategy"]
else:
    st.sidebar.caption(f"Recommendation dataset sampled to {SAMPLE_SIZE:,} rows.")
    PAGES = [
        "🏠 Overview",
        "🧹 Data Cleaning",
        "📊 Recommendation Analysis",
        "👥 User Behavior",
        "🎬 Video Performance",
        "📈 Content Strategy",
    ]
page = st.sidebar.radio("Navigate", PAGES)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: Overview
# ═════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("YouTube Analytics Dashboard")
    st.markdown("An end-to-end analysis of **1M recommendation events** and **10K video analytics** records.")

    if HAS_REC:
        st.markdown("### 📌 Recommendation Dataset KPIs")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Records (sample)", f"{kpis['rec_rows']:,}")
        c2.metric("Recommendation Rate", f"{kpis['rec_rec_rate']:.1f}%")
        c3.metric("Click-Through Rate", f"{kpis['rec_ctr']:.1f}%")
        c4.metric("Comment Rate", f"{kpis['rec_comment_rate']:.1f}%")
        c5.metric("Subscribe Rate", f"{kpis['rec_sub_rate']:.1f}%")

    st.markdown("### 📌 Analytics Dataset KPIs")
    a1, a2, a3 = st.columns(3)
    a1.metric("Videos", f"{kpis['ana_rows']:,}")
    a2.metric("Avg Engagement Rate", f"{kpis['ana_avg_engagement']:.1f}%")
    a3.metric("Avg Views per Video", f"{kpis['ana_avg_views']:.0f}")

    st.markdown("---")
    col1, col2 = st.columns(2)
    if HAS_REC:
        with col1:
            st.markdown("#### Recommendation Dataset — column overview")
            st.dataframe(rec.describe(include="all").T, use_container_width=True)
        with col2:
            st.markdown("#### Analytics Dataset — column overview")
            st.dataframe(ana.describe(include="all").T, use_container_width=True)
    else:
        with col1:
            st.markdown("#### Analytics Dataset — column overview")
            st.dataframe(ana.describe(include="all").T, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: Data Cleaning
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🧹 Data Cleaning":
    st.title("🧹 Data Cleaning Report")
    st.markdown("Three major quality issues were identified and fixed in the recommendation dataset.")

    # liked
    st.markdown("### 1. `liked` column — mixed types")
    liked_before = clean_stats["liked"]["before"]
    st.markdown(f"**{clean_stats['liked']['invalid_removed']:,}** rows had invalid values (`2`, `yes`, `no`, NaN) and were set to `NaN`.")
    b_df = pd.DataFrame(liked_before.items(), columns=["Value", "Count"]).sort_values("Count", ascending=False)
    st.dataframe(b_df, use_container_width=True, hide_index=True)

    # category
    st.markdown("### 2. `category` column — typos & duplicates")
    mapping_df = pd.DataFrame([
        {"Raw value": k, "→ Cleaned to": v}
        for k, v in {
            "gamingg": "Gaming", "MUsic": "Music", "music": "Music",
            "Tech ": "Tech", "Ed": "Education", "COMEDY": "Comedy",
        }.items()
    ])
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"Unique categories **before**: `{clean_stats['category']['before_unique']}`")
        st.markdown(f"Unique categories **after**: `{clean_stats['category']['after_unique']}`")
    with col2:
        st.dataframe(mapping_df, use_container_width=True, hide_index=True)

    # watch_percent
    st.markdown("### 3. `watch_percent` — infinity values")
    st.markdown(f"**{clean_stats['watch_percent']['inf_removed']:,}** rows contained `∞` — replaced with `NaN`.")
    fig = histogram(rec["watch_percent_clean"], "watch_percent distribution (after cleaning)")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("### Cleaned data sample")
    display_cols = ["user_id", "video_id", "category_clean", "device",
                    "liked_clean", "commented", "watch_percent_clean", "recommended", "clicked"]
    st.dataframe(rec[display_cols].head(200), use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: Recommendation Analysis
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📊 Recommendation Analysis":
    st.title("📊 Recommendation Analysis")

    col1, col2 = st.columns(2)
    with col1:
        fig = bar_category_rate(rec, "recommended", "category_clean",
                                "Recommendation Rate by Category (%)")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        ctr = rec.groupby("device")["clicked"].mean().reset_index()
        ctr["clicked"] = ctr["clicked"] * 100
        ctr = ctr.sort_values("clicked")
        fig = horizontal_bar(ctr, "clicked", "device", "Click-Through Rate by Device (%)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Engagement Heatmap: Device × Time of Day")
    pivot = rec.groupby(["device", "watch_time_of_day"])["recommended"].mean() * 100
    pivot = pivot.unstack(fill_value=0)
    fig = heatmap(pivot, "Recommendation Rate (%) — Device × Time of Day")
    st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = bar_category_rate(rec, "clicked", "category_clean",
                                "CTR by Category (%)")
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        fig = histogram(rec["watch_percent_clean"], "Watch Percent Distribution")
        st.plotly_chart(fig, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: User Behavior
# ═════════════════════════════════════════════════════════════════════════════
elif page == "👥 User Behavior":
    st.title("👥 User Behavior")

    # engagement rates grouped bar
    st.markdown("### Engagement Rates by Category")
    eng = rec.groupby("category_clean")[["liked_clean", "commented", "subscribed_after"]].mean() * 100
    eng = eng.reset_index().melt(id_vars="category_clean", var_name="action", value_name="rate")
    fig = px.bar(eng, x="category_clean", y="rate", color="action",
                 barmode="group", color_discrete_sequence=PALETTE,
                 labels={"rate": "%", "category_clean": "Category"})
    fig.update_layout(paper_bgcolor="#1a1f2e", plot_bgcolor="#0e1117", font_color="#e0e0e0")
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Time-of-Day Activity")
        tod = rec["watch_time_of_day"].value_counts().reset_index()
        tod.columns = ["time", "count"]
        fig = pie(tod, "time", "count", "Sessions by Time of Day")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("### Watch Time vs Video Duration")
        fig = scatter(rec, "video_duration", "watch_time", "device",
                      "Watch Time vs Video Duration (by Device)", sample=4000)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Device Usage Distribution")
    dev = rec["device"].value_counts().reset_index()
    dev.columns = ["device", "count"]
    fig = pie(dev, "device", "count", "Sessions by Device")
    st.plotly_chart(fig, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: Video Performance
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🎬 Video Performance":
    st.title("🎬 Video Performance")

    st.markdown("### Top 10 Videos by Engagement Rate")
    top10 = ana.nlargest(10, "engagement_rate")[
        ["title", "channel_name", "category", "region",
         "view_count", "like_count", "comment_count", "engagement_rate"]
    ].reset_index(drop=True)
    st.dataframe(top10, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = box(ana, "category", "engagement_rate",
                  "Engagement Rate by Category")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = box(ana, "region", "engagement_rate",
                  "Engagement Rate by Region")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Regional Heatmap — Avg Engagement Rate")
    pivot = ana.groupby(["region", "category"])["engagement_rate"].mean() * 100
    pivot = pivot.unstack(fill_value=0)
    fig = heatmap(pivot, "Avg Engagement Rate (%) — Region × Category", colorscale="Viridis")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Title Length vs Engagement Rate")
    fig = scatter(ana, "title_length", "engagement_rate", "category",
                  "Title Length vs Engagement Rate")
    st.plotly_chart(fig, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: Content Strategy
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📈 Content Strategy":
    st.title("📈 Content Strategy Insights")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Emoji in Title vs Engagement")
        fig = violin(ana, "has_emoji", "engagement_rate",
                     "Engagement Rate — With vs Without Emoji")
        fig.update_xaxes(ticktext=["No Emoji", "Has Emoji"], tickvals=[False, True])
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("### Video Duration Category vs Like Rate")
        dur = ana.groupby("video_length_category")["like_per_view"].mean().reset_index()
        dur.columns = ["duration", "like_rate"]
        order = ["Short (<1m)", "Medium (1-5m)", "Long (5-10m)", "Extended (10-30m)", "Very Long (>30m)"]
        dur["duration"] = pd.Categorical(dur["duration"], categories=order, ordered=True)
        dur = dur.sort_values("duration")
        fig = px.bar(dur, x="duration", y="like_rate", color="duration",
                     color_discrete_sequence=PALETTE,
                     labels={"like_rate": "Likes per View", "duration": "Duration Category"})
        fig.update_layout(paper_bgcolor="#1a1f2e", plot_bgcolor="#0e1117", font_color="#e0e0e0")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Days Since Published vs View Count")
    fig = scatter(ana, "days_since_published", "view_count", "category",
                  "Days Since Published vs View Count")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Live vs Non-Live Video Engagement")
    live = ana.groupby("is_live")[["engagement_rate", "like_per_view", "comment_per_view"]].mean() * 100
    live.index = ["Non-Live", "Live"]
    live = live.reset_index().melt(id_vars="index", var_name="metric", value_name="value")
    fig = px.bar(live, x="index", y="value", color="metric", barmode="group",
                 color_discrete_sequence=PALETTE,
                 labels={"index": "Stream Type", "value": "%"})
    fig.update_layout(paper_bgcolor="#1a1f2e", plot_bgcolor="#0e1117", font_color="#e0e0e0")
    st.plotly_chart(fig, use_container_width=True)
