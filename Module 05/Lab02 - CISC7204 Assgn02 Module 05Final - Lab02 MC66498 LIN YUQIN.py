"""Final Assignment Part 2 - Automobile Sales Statistics Dashboard.

Run this file and open http://127.0.0.1:8050 in a web browser.
Keep automobile-sales.csv in the same folder for offline use.
"""

from pathlib import Path
import os

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html


DATA_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "d51iMGfp_t0QpO30Lym-dw/automobile-sales.csv"
)
DATA_FILE = Path(__file__).with_name("automobile-sales.csv")


def load_data() -> pd.DataFrame:
    """Load the course data locally when possible, with the course URL as fallback."""
    source = DATA_FILE if DATA_FILE.exists() else DATA_URL
    frame = pd.read_csv(source)
    frame["Year"] = pd.to_numeric(frame["Year"], errors="raise").astype(int)
    frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
    frame["Month_Number"] = frame["Date"].dt.month
    return frame


data = load_data()
YEARS = sorted(data["Year"].dropna().unique().astype(int).tolist())

app = Dash(__name__)
app.title = "Automobile Sales Statistics Dashboard"

# The environment option is useful when producing the two required report images.
DEFAULT_REPORT = os.getenv("AUTOMOBILE_DEFAULT_REPORT", "Yearly Statistics")
if DEFAULT_REPORT not in {"Yearly Statistics", "Recession Period Statistics"}:
    DEFAULT_REPORT = "Yearly Statistics"

app.layout = html.Div(
    style={
        "fontFamily": "Arial, sans-serif",
        "maxWidth": "1500px",
        "margin": "0 auto",
        "padding": "18px",
        "backgroundColor": "#f7f8fa",
        "minHeight": "100vh",
    },
    children=[
        html.H1(
            "Automobile Sales Statistics Dashboard",
            style={
                "textAlign": "center",
                "color": "#503D36",
                "fontSize": 24,
            },
        ),
        html.Div(
            style={
                "display": "flex",
                "gap": "20px",
                "justifyContent": "center",
                "alignItems": "end",
                "flexWrap": "wrap",
                "marginBottom": "18px",
            },
            children=[
                html.Div(
                    style={"width": "440px", "maxWidth": "100%"},
                    children=[
                        html.Label(
                            "Select Statistics:",
                            style={"fontWeight": "bold", "color": "#503D36"},
                        ),
                        dcc.Dropdown(
                            id="dropdown-statistics",
                            options=[
                                {
                                    "label": "Yearly Statistics",
                                    "value": "Yearly Statistics",
                                },
                                {
                                    "label": "Recession Period Statistics",
                                    "value": "Recession Period Statistics",
                                },
                            ],
                            placeholder="Select a report type",
                            value=DEFAULT_REPORT,
                            clearable=False,
                            style={
                                "width": "100%",
                                "padding": "3px",
                                "fontSize": "18px",
                            },
                        ),
                    ],
                ),
                html.Div(
                    style={"width": "260px", "maxWidth": "100%"},
                    children=[
                        html.Label(
                            "Select Year:",
                            style={"fontWeight": "bold", "color": "#503D36"},
                        ),
                        dcc.Dropdown(
                            id="select-year",
                            options=[{"label": year, "value": year} for year in YEARS],
                            value=YEARS[0],
                            placeholder="Select-year",
                            clearable=False,
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            id="output-container",
            className="chart-grid",
            style={"display": "flex", "flexDirection": "column", "gap": "14px"},
        ),
    ],
)


@app.callback(
    Output(component_id="select-year", component_property="disabled"),
    Input(component_id="dropdown-statistics", component_property="value"),
)
def update_input_container(selected_statistics):
    """Enable year selection only for the yearly report."""
    return selected_statistics != "Yearly Statistics"


def graph_card(graph):
    """Wrap a graph so two charts can share each dashboard row."""
    return html.Div(
        graph,
        style={
            "flex": "1 1 520px",
            "minWidth": "0",
            "backgroundColor": "white",
            "borderRadius": "8px",
            "boxShadow": "0 1px 5px rgba(0, 0, 0, 0.12)",
            "overflow": "hidden",
        },
    )


def chart_rows(*graphs):
    """Arrange four graphs in two responsive rows."""
    return [
        html.Div(
            [graph_card(graphs[0]), graph_card(graphs[1])],
            className="chart-item",
            style={"display": "flex", "gap": "14px", "flexWrap": "wrap"},
        ),
        html.Div(
            [graph_card(graphs[2]), graph_card(graphs[3])],
            className="chart-item",
            style={"display": "flex", "gap": "14px", "flexWrap": "wrap"},
        ),
    ]


@app.callback(
    Output(component_id="output-container", component_property="children"),
    [
        Input(component_id="dropdown-statistics", component_property="value"),
        Input(component_id="select-year", component_property="value"),
    ],
)
def update_output_container(selected_statistics, input_year):
    """Build the four plots requested for the selected report."""
    if selected_statistics == "Recession Period Statistics":
        recession_data = data[data["Recession"] == 1]

        # Plot 1: automobile sales fluctuation over recession years.
        yearly_rec = (
            recession_data.groupby("Year", as_index=False)["Automobile_Sales"].mean()
        )
        r_chart1 = dcc.Graph(
            figure=px.line(
                yearly_rec,
                x="Year",
                y="Automobile_Sales",
                markers=True,
                title="Average Automobile Sales Fluctuation over Recession Period",
                labels={"Automobile_Sales": "Average Automobile Sales"},
            )
        )

        # Plot 2: average number of vehicles sold by vehicle type.
        average_sales = (
            recession_data.groupby("Vehicle_Type", as_index=False)[
                "Automobile_Sales"
            ].mean()
        )
        r_chart2 = dcc.Graph(
            figure=px.bar(
                average_sales,
                x="Vehicle_Type",
                y="Automobile_Sales",
                color="Vehicle_Type",
                title="Average Vehicles Sold by Vehicle Type during Recessions",
                labels={"Automobile_Sales": "Average Automobile Sales"},
            )
        )

        # Plot 3: advertising expenditure share by vehicle type.
        exp_rec = (
            recession_data.groupby("Vehicle_Type", as_index=False)[
                "Advertising_Expenditure"
            ].sum()
        )
        r_chart3 = dcc.Graph(
            figure=px.pie(
                exp_rec,
                values="Advertising_Expenditure",
                names="Vehicle_Type",
                title="Advertising Expenditure Share by Vehicle Type during Recessions",
            )
        )

        # Plot 4: unemployment rate, vehicle type and average sales.
        unemp_data = (
            recession_data.groupby(
                ["unemployment_rate", "Vehicle_Type"], as_index=False
            )["Automobile_Sales"].mean()
        )
        r_chart4 = dcc.Graph(
            figure=px.bar(
                unemp_data,
                x="unemployment_rate",
                y="Automobile_Sales",
                color="Vehicle_Type",
                barmode="group",
                title="Effect of Unemployment Rate on Vehicle Type and Sales",
                labels={
                    "unemployment_rate": "Unemployment Rate",
                    "Automobile_Sales": "Average Automobile Sales",
                },
            )
        )
        return chart_rows(r_chart1, r_chart2, r_chart3, r_chart4)

    if selected_statistics == "Yearly Statistics":
        selected_year = int(input_year) if input_year is not None else YEARS[0]
        yearly_data = data[data["Year"] == selected_year]

        # Plot 1: average yearly automobile sales for the whole period.
        yearly_sales = data.groupby("Year", as_index=False)["Automobile_Sales"].mean()
        y_chart1 = dcc.Graph(
            figure=px.line(
                yearly_sales,
                x="Year",
                y="Automobile_Sales",
                markers=True,
                title="Yearly Automobile Sales",
                labels={"Automobile_Sales": "Average Automobile Sales"},
            )
        )

        # Plot 2: total monthly sales in the selected year.
        monthly_sales = (
            yearly_data.groupby(["Month_Number", "Month"], as_index=False)[
                "Automobile_Sales"
            ]
            .sum()
            .sort_values("Month_Number")
        )
        y_chart2 = dcc.Graph(
            figure=px.line(
                monthly_sales,
                x="Month",
                y="Automobile_Sales",
                markers=True,
                title=f"Total Monthly Automobile Sales in {selected_year}",
                labels={"Automobile_Sales": "Total Automobile Sales"},
            )
        )

        # Plot 3: average vehicles sold by vehicle type in the selected year.
        average_vehicle_data = (
            yearly_data.groupby("Vehicle_Type", as_index=False)[
                "Automobile_Sales"
            ].mean()
        )
        y_chart3 = dcc.Graph(
            figure=px.bar(
                average_vehicle_data,
                x="Vehicle_Type",
                y="Automobile_Sales",
                color="Vehicle_Type",
                title=f"Average Vehicles Sold by Vehicle Type in {selected_year}",
                labels={"Automobile_Sales": "Average Automobile Sales"},
            )
        )

        # Plot 4: advertising expenditure by vehicle type in the selected year.
        exp_data = (
            yearly_data.groupby("Vehicle_Type", as_index=False)[
                "Advertising_Expenditure"
            ].sum()
        )
        y_chart4 = dcc.Graph(
            figure=px.pie(
                exp_data,
                values="Advertising_Expenditure",
                names="Vehicle_Type",
                title=f"Advertisement Expenditure by Vehicle Type in {selected_year}",
            )
        )
        return chart_rows(y_chart1, y_chart2, y_chart3, y_chart4)

    return html.Div(
        "Please select a report type.",
        style={"textAlign": "center", "padding": "40px", "color": "#503D36"},
    )


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
