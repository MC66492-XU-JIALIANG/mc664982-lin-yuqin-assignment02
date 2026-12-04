"""Module 04 Lab 03 - Dash interactivity practice exercise.

Run this file with Python, then open http://127.0.0.1:8051/.
The dashboard updates the bar chart when the input year changes.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html


DATA_FILE = Path(__file__).with_name("airline_data.csv")
RESULT_FILE = Path(__file__).with_name("dash_interactivity_barplot_result.html")
DEFAULT_YEAR = 2010


def load_airline_data() -> pd.DataFrame:
    """Read the Airline Reporting Carrier On-Time Performance data."""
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


def make_bar_figure(entered_year: int | float | str | None) -> go.Figure:
    """Build the destination-state flight chart for the selected year."""
    try:
        selected_year = int(entered_year) if entered_year is not None else DEFAULT_YEAR
    except (TypeError, ValueError):
        selected_year = DEFAULT_YEAR

    year_data = airline_data.loc[airline_data["Year"] == selected_year].copy()

    if year_data.empty:
        figure = go.Figure()
        figure.add_annotation(
            text=f"No flight records are available for {selected_year}.",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
            font={"size": 20},
        )
        figure.update_layout(
            title="Flights to Destination State",
            xaxis_title="DestState",
            yaxis_title="Flights",
        )
        return figure

    # Compute the total flights for every destination-state/airline combination.
    bar_data = (
        year_data.groupby(["DestState", "Reporting_Airline"], as_index=False)["Flights"]
        .sum()
        .sort_values(["DestState", "Reporting_Airline"])
    )

    figure = px.bar(
        bar_data,
        x="DestState",
        y="Flights",
        color="Reporting_Airline",
        title="Flights to Destination State",
        labels={
            "DestState": "Destination State",
            "Flights": "Total Number of Flights",
            "Reporting_Airline": "Reporting Airline",
        },
    )
    figure.update_layout(
        barmode="stack",
        template="plotly_white",
        xaxis={"categoryorder": "category ascending"},
        legend_title_text="Reporting Airline",
    )
    return figure


app = Dash(__name__)
app.title = "Airline Destination Dashboard"

app.layout = html.Div(
    children=[
        html.H1(
            "Total number of flights to the destination state split by reporting airline",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 40},
        ),
        html.Div(
            [
                "Input Year: ",
                dcc.Input(
                    id="input-year",
                    value=DEFAULT_YEAR,
                    type="number",
                    min=int(airline_data["Year"].min()),
                    max=int(airline_data["Year"].max()),
                    step=1,
                    style={"height": "50px", "fontSize": 35},
                ),
            ],
            style={"fontSize": 40},
        ),
        html.Br(),
        html.Br(),
        html.Div(dcc.Graph(id="bar-plot")),
    ],
    style={"maxWidth": "1500px", "margin": "0 auto", "padding": "20px"},
)


@app.callback(Output("bar-plot", "figure"), Input("input-year", "value"))
def update_bar_chart(entered_year):
    """Update the chart whenever the user enters a different year."""
    return make_bar_figure(entered_year)


def save_static_result(year: int = DEFAULT_YEAR) -> None:
    """Save a self-contained HTML copy of the default dashboard result."""
    figure_html = make_bar_figure(year).to_html(
        full_html=False,
        include_plotlyjs=True,
        config={"displaylogo": False, "responsive": True},
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Airline Destination Dashboard - Saved Result</title>
  <style>
    body {{ font-family: Arial, sans-serif; color: #222; margin: 0; background: #fff; }}
    main {{ max-width: 1500px; margin: 0 auto; padding: 20px; }}
    h1 {{ text-align: center; color: #503D36; font-size: 40px; }}
    .year {{ font-size: 40px; margin: 12px 0 28px; }}
    .year input {{ height: 50px; width: 290px; font-size: 35px; }}
    .note {{ color: #555; font-size: 14px; }}
  </style>
</head>
<body>
  <main>
    <h1>Total number of flights to the destination state split by reporting airline</h1>
    <div class="year">Input Year: <input type="number" value="{year}" readonly></div>
    <p class="note">Saved run result for {year}. Run the Python file to change the year interactively.</p>
    {figure_html}
  </main>
</body>
</html>
"""
    RESULT_FILE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    save_static_result(DEFAULT_YEAR)
    app.run(debug=False, host="127.0.0.1", port=8051)
