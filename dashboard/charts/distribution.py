import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render_category_donut(cat_distribution: dict):
    if not cat_distribution:
        return px.pie(title="No Activity Data Available")

    df = pd.DataFrame(list(cat_distribution.items()), columns=["Category", "DurationSeconds"])
    df["DurationMinutes"] = df["DurationSeconds"] / 60.0

    fig = px.pie(
        df,
        names="Category",
        values="DurationMinutes",
        hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Dark24,
        title="Activity Distribution by Category"
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig


def render_category_bar(cat_distribution: dict):
    if not cat_distribution:
        return px.bar(title="No Activity Data Available")

    df = pd.DataFrame(list(cat_distribution.items()), columns=["Category", "DurationSeconds"])
    df["DurationMinutes"] = df["DurationSeconds"] / 60.0
    df = df.sort_values(by="DurationMinutes", ascending=True)

    fig = px.bar(
        df,
        x="DurationMinutes",
        y="Category",
        orientation="h",
        color="Category",
        title="Time Spent per Category (Minutes)",
        color_discrete_sequence=px.colors.qualitative.Plotly
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Duration (Minutes)",
        yaxis_title="",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig
