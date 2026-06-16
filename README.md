# YouTube Analytics Dashboard

A Streamlit dashboard for exploring and cleaning YouTube recommendation and analytics data.

## Features

- **Overview** — KPIs for both datasets at a glance
- **Data Cleaning** — before/after report for 3 quality issues in the recommendation dataset
- **Recommendation Analysis** — rates by category, device, time of day
- **User Behavior** — engagement patterns, watch time, device usage
- **Video Performance** — top videos, engagement by region & category
- **Content Strategy** — emoji impact, duration, publish timing

## Datasets

| File | Size | Rows |
|------|------|------|
| `youtube recommendation dataset.csv` | 82 MB | 1,000,000 |
| `youtube_analytics_dataset.csv` | 1.7 MB | 10,000 |

> The large recommendation CSV is excluded from git. Place it in the project root before running locally.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

Deployed on [Streamlit Cloud](https://streamlit.io/cloud).  
Connect this GitHub repo → set main file to `app.py`.
