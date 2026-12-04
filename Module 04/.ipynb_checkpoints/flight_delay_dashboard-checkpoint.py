"""Module 04 Lab 04 - Flight Delay Time Statistics Dashboard.

Run this file with Python, then open http://127.0.0.1:8052/.
Entering a year from 2010 through 2020 updates all five charts.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html


DATA_FILE = Path(__file__).with_name("airline_data.csv")
RESULT_FILE = Path(__file__).with_name("flight_delay_dashboard_result.html")
DEFAULT_YEAR = 2010
MIN_YEAR = 2010
MAX_YEAR = 2020

DELAY_CHARTS = (
    (
        "CarrierDelay",
        "Average carrier delay time (minutes) by airline",
        "Carrier Delay (minutes)",
    ),
    (
        "WeatherDelay",
        "Average weather delay time (minutes) by airline",
        "Weather Delay (minutes)",
    ),
    (
        "NASDelay",
        "Average NAS delay time (minutes) by airline",
        "NAS Delay (minutes)",
    ),
    (
        "SecurityDelay",
        "Average security delay time (minutes) by airline",
        "Security Delay (minutes)",
    ),
    (
        "LateAircraftDelay",
        "Average late aircraft delay time (minutes) by airline",
        "Late Aircraft Delay (minutes)",
    ),
)


def load_airline_data() -> pd.DataFrame:
    """Read the Airline Reporting Carrier On-Time Performance dataset."""
    return pd.read_csv(
        DATA_FILE,
        encoding="ISO-8859-1",
        dtype={
            "Div1Airport": "string",
            "Div1TailNum": "string",
            "Div2Airport": "string",
            "Div2TailNum": "string",
        },
        low_memory=False,
    )


airline_data = load_airline_data()


def empty_figure(title: str, year) -> go.Figure:
    """Return an informative figure when the selected year is invalid."""
    figure = go.Figure()
    figure.add_annotation(
        text=f"No data available for {year}. Enter a year from {MIN_YEAR} to {MAX_YEAR}.",
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font={"size": 17},
    )
    figure.update_layout(
        title=title,
        xaxis_title="Month",
        yaxis_title="Average Delay (minutes)",
        template="plotly_white",
    )
    return figure


def create_delay_figures(entered_year) -> tuple[go.Figure, ...]:
    """Create the five monthly average delay charts for one year."""
    try:
        selected_year = int(entered_year)
    except (TypeError, ValueError):
        selected_year = DEFAULT_YEAR

    year_data = airline_data.loc[airline_data["Year"] == selected_year].copy()
    if year_data.empty or not MIN_YEAR <= selected_year <= MAX_YEAR:
        return tuple(empty_figure(title, entered_year) for _, title, _ in DELAY_CHARTS)

    figures: list[go.Figure] = []
    for column, title, y_label in DELAY_CHARTS:
        monthly_average = (
            year_data.groupby(["Month", "Reporting_Airline"], as_index=False)[column]
            .mean()
            .dropna(subset=[column])
            .sort_values(["Reporting_Airline", "Month"])
        )

        figure = px.line(
            monthly_average,
            x="Month",
            y=column,
            color="Reporting_Airline",
            markers=True,
            title=title,
            labels={
                "Month": "Month",
                column: y_label,
                "Reporting_Airline": "Reporting Airline",
            },
        )
        figure.update_layout(
            template="plotly_white",
            legend_title_text="Reporting Airline",
            hovermode="x unified",
            margin={"l": 55, "r": 25, "t": 75, "b": 55},
        )
        figure.update_xaxes(dtick=1, range=[0.8, 12.2])
        figures.append(figure)

    return tuple(figures)


app = Dash(__name__)
app.title = "Flight Delay Time Statistics"

GRAPH_BOX_STYLE = {"width": "50%", "minWidth": "500px"}
GRAPH_ROW_STYLE = {"display": "flex", "flexWrap": "wrap"}

app.layout = html.Div(
    children=[
        html.H1(
            "Flight Delay Time Statistics",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 40},
        ),
        html.Div(
            [
                "Input Year: ",
                dcc.Input(
                    id="input-year",
                    value=DEFAULT_YEAR,
                    type="number",
                    min=MIN_YEAR,
                    max=MAX_YEAR,
                    step=1,
                    style={"height": "50px", "fontSize": 35},
                ),
            ],
            style={"fontSize": 40},
        ),
        html.P(
            f"Enter a year between {MIN_YEAR} and {MAX_YEAR}.",
            style={"color": "#555", "fontSize": 17},
        ),
        html.Div(
            [
                html.Div(dcc.Graph(id="carrier-plot"), style=GRAPH_BOX_STYLE),
                html.Div(dcc.Graph(id="weather-plot"), style=GRAPH_BOX_STYLE),
            ],
            style=GRAPH_ROW_STYLE,
        ),
        html.Div(
            [
                html.Div(dcc.Graph(id="nas-plot"), style=GRAPH_BOX_STYLE),
                html.Div(dcc.Graph(id="security-plot"), style=GRAPH_BOX_STYLE),
            ],
            style=GRAPH_ROW_STYLE,
        ),
        html.Div(
            dcc.Graph(id="late-plot"),
            style={"width": "72%", "minWidth": "500px", "margin": "0 auto"},
        ),
    ],
    style={"maxWidth": "1700px", "margin": "0 auto", "padding": "20px"},
)


@app.callback(
    Output("carrier-plot", "figure"),
    Output("weather-plot", "figure"),
    Output("nas-plot", "figure"),
    Output("security-plot", "figure"),
    Output("late-plot", "figure"),
    Input("input-year", "value"),
)
def update_delay_charts(entered_year):
    """Update all five output graphs from one year input."""
    return create_delay_figures(entered_year)


def save_static_result(year: int = DEFAULT_YEAR) -> None:
    """Save a self-contained HTML copy of the default dashboard result."""
    figures = create_delay_figures(year)
    chart_html: list[str] = []
    for index, figure in enumerate(figures):
        chart_html.append(
            figure.to_html(
                full_html=False,
                include_plotlyjs=True if index == 0 else False,
                config={"displaylogo": False, "responsive": True},
            )
        )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Flight Delay Time Statistics - Saved Result</title>
  <style>
    body {{ font-family: Arial, sans-serif; color: #222; margin: 0; background: #fff; }}
    main {{ max-width: 1700px; margin: 0 auto; padding: 20px; }}
    h1 {{ text-align: center; color: #503D36; font-size: 40px; }}
    .year {{ font-size: 40px; margin: 12px 0 6px; }}
    .year input {{ height: 50px; width: 290px; font-size: 35px; }}
    .note {{ color: #555; font-size: 16px; }}
    .row {{ display: grid; grid-template-columns: repeat(2, minmax(450px, 1fr)); }}
    .last {{ width: 72%; min-width: 500px; margin: 0 auto; }}
    @media (max-width: 1000px) {{ .row {{ grid-template-columns: 1fr; }} .last {{ width: 100%; }} }}
  </style>
</head>
<body>
  <main>
    <h1>Flight Delay Time Statistics</h1>
    <div class="year">Input Year: <input type="number" value="{year}" readonly></div>
    <p class="note">Saved run result for {year}. Run the Python file to change the year interactively.</p>
    <div class="row"><div>{chart_html[0]}</div><div>{chart_html[1]}</div></div>
    <div class="row"><div>{chart_html[2]}</div><div>{chart_html[3]}</div></div>
    <div class="last">{chart_html[4]}</div>
  </main>
</body>
</html>
"""
    RESULT_FILE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    save_static_result(DEFAULT_YEAR)
    app.run(debug=False, host="127.0.0.1", port=8052)
