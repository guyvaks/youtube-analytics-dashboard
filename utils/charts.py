import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

PALETTE = px.colors.qualitative.Safe
BG = "#0e1117"
PAPER = "#1a1f2e"


def _base_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=title,
        plot_bgcolor=BG,
        paper_bgcolor=PAPER,
        font_color="#e0e0e0",
        margin=dict(l=40, r=20, t=50, b=40),
    )
    return fig


def bar_category_rate(df: pd.DataFrame, col: str, cat_col: str, title: str) -> go.Figure:
    rates = df.groupby(cat_col)[col].mean().reset_index()
    rates.columns = [cat_col, "rate"]
    rates["rate"] = rates["rate"] * 100
    rates = rates.sort_values("rate", ascending=False)
    fig = px.bar(rates, x=cat_col, y="rate", color=cat_col,
                 color_discrete_sequence=PALETTE, labels={"rate": "%"})
    return _base_layout(fig, title)


def horizontal_bar(df: pd.DataFrame, x: str, y: str, title: str) -> go.Figure:
    fig = px.bar(df, x=x, y=y, orientation="h",
                 color=y, color_discrete_sequence=PALETTE)
    return _base_layout(fig, title)


def heatmap(pivot: pd.DataFrame, title: str, colorscale: str = "Blues") -> go.Figure:
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=colorscale,
        text=pivot.round(1).values,
        texttemplate="%{text}%",
    ))
    return _base_layout(fig, title)


def histogram(series: pd.Series, title: str, nbins: int = 50) -> go.Figure:
    fig = px.histogram(series.dropna(), nbins=nbins, color_discrete_sequence=[PALETTE[0]])
    return _base_layout(fig, title)


def scatter(df: pd.DataFrame, x: str, y: str, color: str | None, title: str,
            sample: int = 3000) -> go.Figure:
    d = df.sample(min(sample, len(df)), random_state=42)
    kwargs = dict(color=color, color_discrete_sequence=PALETTE) if color else {}
    fig = px.scatter(d, x=x, y=y, opacity=0.5, **kwargs)
    return _base_layout(fig, title)


def pie(df: pd.DataFrame, names: str, values: str, title: str) -> go.Figure:
    fig = px.pie(df, names=names, values=values, color_discrete_sequence=PALETTE, hole=0.4)
    return _base_layout(fig, title)


def box(df: pd.DataFrame, x: str, y: str, title: str) -> go.Figure:
    fig = px.box(df, x=x, y=y, color=x, color_discrete_sequence=PALETTE)
    return _base_layout(fig, title)


def violin(df: pd.DataFrame, x: str, y: str, title: str) -> go.Figure:
    fig = px.violin(df, x=x, y=y, color=x, box=True, color_discrete_sequence=PALETTE)
    return _base_layout(fig, title)
