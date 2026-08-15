import pandas as pd
import plotly.express as px


def render_activity_timeline(activities: list):
    if not activities:
        return px.scatter(title="No Activity Timeline Available")

    df = pd.DataFrame(activities)
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")

    fig = px.scatter(
        df,
        x="timestamp",
        y="domain",
        color="category",
        size="duration_seconds",
        hover_data=["title", "activity_type", "ai_summary"],
        title="Browser Activity Timeline"
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Time",
        yaxis_title="Domain",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig
