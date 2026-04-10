"""
dashboard.py
Interactive real-time dashboard. Opens at http://127.0.0.1:8050
"""

import sqlite3
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from dash import Dash, dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objects as go
import plotly.express as px

DB_FILE = "clicks.db"

app = Dash(__name__)

app.layout = html.Div(
    style={"fontFamily": "Arial, sans-serif", "backgroundColor": "#f4f6f9", "padding": "20px"},
    children=[
        html.H1("Real-Time User Click Analytics",
                style={"textAlign": "center", "color": "#2c3e50"}),
        html.P("Auto-refreshes every 5 seconds.",
               style={"textAlign": "center", "color": "#7f8c8d"}),

        dcc.Interval(id="interval", interval=5000, n_intervals=0),

        html.Div(id="kpi-row", style={"display": "flex", "gap": "20px", "marginBottom": "20px"}),

        html.Div(style={"display": "flex", "gap": "20px", "marginBottom": "20px"}, children=[
            html.Div(dcc.Graph(id="bar-products"), style={"flex": 1}),
            html.Div(dcc.Graph(id="pie-pages"), style={"flex": 1}),
        ]),

        dcc.Graph(id="line-timeseries", style={"marginBottom": "20px"}),
        dcc.Graph(id="line-forecast"),
    ]
)


def load_df():
    try:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql_query("SELECT * FROM clicks", conn)
        conn.close()
        if df.empty:
            return df
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df
    except Exception:
        return pd.DataFrame()


def kpi_card(title, value, color):
    return html.Div(
        style={"flex": 1, "backgroundColor": color, "borderRadius": "10px",
               "padding": "15px", "textAlign": "center", "color": "white"},
        children=[
            html.H2(value, style={"margin": 0, "fontSize": "2rem"}),
            html.P(title, style={"margin": 0}),
        ]
    )


@app.callback(
    [Output("kpi-row", "children"),
     Output("bar-products", "figure"),
     Output("pie-pages", "figure"),
     Output("line-timeseries", "figure"),
     Output("line-forecast", "figure")],
    Input("interval", "n_intervals")
)
def update(n):
    df = load_df()

    if df.empty:
        empty = go.Figure()
        empty.update_layout(title="No data yet - run simulate_clicks.py and pipeline.py first")
        return [], empty, empty, empty, empty

    total_clicks = len(df)
    unique_users = df["user_id"].nunique()
    top_product = df["product"].value_counts().idxmax()
    avg_session = df["session_duration_sec"].mean()

    kpis = [
        kpi_card("Total Clicks", f"{total_clicks:,}", "#3498db"),
        kpi_card("Unique Users", str(unique_users), "#2ecc71"),
        kpi_card("Top Product", top_product, "#e67e22"),
        kpi_card("Avg Session", f"{avg_session:.0f}s", "#9b59b6"),
    ]

    prod_counts = df["product"].value_counts().reset_index()
    prod_counts.columns = ["product", "clicks"]
    bar_fig = px.bar(prod_counts, x="product", y="clicks",
                     title="Clicks by Product", color="clicks",
                     color_continuous_scale="Blues")

    page_counts = df["page"].value_counts().reset_index()
    page_counts.columns = ["page", "clicks"]
    pie_fig = px.pie(page_counts, names="page", values="clicks",
                     title="Clicks by Page", hole=0.4)

    df["minute"] = df["timestamp"].dt.floor("min")
    ts = df.groupby("minute").size().reset_index(name="clicks")

    line_fig = go.Figure()
    line_fig.add_trace(go.Scatter(
        x=ts["minute"], y=ts["clicks"],
        mode="lines+markers", name="Clicks/min",
        line=dict(color="#3498db", width=2)
    ))

    mean = ts["clicks"].mean()
    std = ts["clicks"].std() if len(ts) > 1 else 0
    anomalies = ts[ts["clicks"] > mean + 2 * std]
    if not anomalies.empty:
        line_fig.add_trace(go.Scatter(
            x=anomalies["minute"], y=anomalies["clicks"],
            mode="markers", name="Anomaly",
            marker=dict(color="red", size=10, symbol="x")
        ))

    line_fig.update_layout(title="Click Volume Over Time (with anomaly detection)",
                           xaxis_title="Time", yaxis_title="Clicks/min")

    forecast_fig = go.Figure()
    if len(ts) >= 3:
        ts["t"] = np.arange(len(ts))
        model = LinearRegression()
        model.fit(ts[["t"]], ts["clicks"])

        future_t = np.arange(len(ts), len(ts) + 10).reshape(-1, 1)
        future_clicks = np.maximum(0, model.predict(future_t))
        last_time = ts["minute"].max()
        future_times = [last_time + pd.Timedelta(minutes=i + 1) for i in range(10)]

        forecast_fig.add_trace(go.Scatter(x=ts["minute"], y=ts["clicks"],
                                          mode="lines", name="Historical",
                                          line=dict(color="#3498db")))
        forecast_fig.add_trace(go.Scatter(x=future_times, y=future_clicks,
                                          mode="lines+markers", name="Forecast",
                                          line=dict(color="#e74c3c", dash="dash")))
        forecast_fig.update_layout(title="Demand Forecast (next 10 minutes)",
                                   xaxis_title="Time", yaxis_title="Predicted Clicks/min")
    else:
        forecast_fig.update_layout(title="Need more data for forecast")

    return kpis, bar_fig, pie_fig, line_fig, forecast_fig


if __name__ == "__main__":
    print("Dashboard starting at http://127.0.0.1:8050")
    app.run(debug=False)
