"""Module 05 Practice Project Part 02 - Australia Wildfire Dashboard.

Run this file with Python, then open http://127.0.0.1:8053/.
The region radio buttons and year dropdown update both dashboard charts.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html


DATA_FILE = Path(__file__).with_name("Historical_Wildfires.csv")
RESULT_FILE = Path(__file__).with_name("Dash_wildfire_result.html")
DEFAULT_REGION = "NSW"
DEFAULT_YEAR = 2005

REGION_OPTIONS = [
    {"label": "New South Wales", "value": "NSW"},
    {"label": "Northern Territory", "value": "NT"},
    {"label": "Queensland", "value": "QL"},
    {"label": "South Australia", "value": "SA"},
    {"label": "Tasmania", "value": "TA"},
    {"label": "Victoria", "value": "VI"},
    {"label": "Western Australia", "value": "WA"},
]


def load_wildfire_data() -> pd.DataFrame:
    """Load the course dataset and derive Month and Year columns."""
    data = pd.read_csv(DATA_FILE)
    parsed_dates = pd.to_datetime(data["Date"])
    data["Month"] = parsed_dates.dt.month_name()
    data["Year"] = parsed_dates.dt.year
    return data


df = load_wildfire_data()
YEAR_OPTIONS = sorted(int(year) for year in df["Year"].dropna().unique())


def empty_figure(title: str, message: str) -> go.Figure:
    """Create a readable placeholder if a selection has no records."""
    figure = go.Figure()
    figure.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font={"size": 18},
    )
    figure.update_layout(title=title, template="plotly_white")
    return figure


def create_wildfire_figures(input_region: str, input_year: int | str):
    """Create the monthly fire-area pie chart and pixel-count bar chart."""
    try:
        selected_year = int(input_year)
    except (TypeError, ValueError):
        selected_year = DEFAULT_YEAR

    selected_region = input_region if input_region in {item["value"] for item in REGION_OPTIONS} else DEFAULT_REGION
    region_data = df.loc[df["Region"] == selected_region]
    year_region_data = region_data.loc[region_data["Year"] == selected_year]

    pie_title = (
        f"{selected_region} : Monthly Average Estimated Fire Area in year {selected_year}"
    )
    bar_title = (
        f"{selected_region} : Average Count of Pixels for Presumed Vegetation Fires "
        f"in year {selected_year}"
    )

    if year_region_data.empty:
        message = f"No wildfire records are available for {selected_region} in {selected_year}."
        return empty_figure(pie_title, message), empty_figure(bar_title, message)

    estimated_area = (
        year_region_data.groupby("Month", as_index=False)["Estimated_fire_area"]
        .mean()
        .dropna(subset=["Estimated_fire_area"])
    )
    pie_figure = px.pie(
        estimated_area,
        values="Estimated_fire_area",
        names="Month",
        title=pie_title,
        labels={"Estimated_fire_area": "Average Estimated Fire Area (km²)"},
    )
    pie_figure.update_traces(textposition="inside", textinfo="percent+label")
    pie_figure.update_layout(template="plotly_white", legend_title_text="Month")

    vegetation_pixels = (
        year_region_data.groupby("Month", as_index=False)["Count"]
        .mean()
        .dropna(subset=["Count"])
    )
    bar_figure = px.bar(
        vegetation_pixels,
        x="Month",
        y="Count",
        title=bar_title,
        labels={"Month": "Month", "Count": "Average Count"},
        color_discrete_sequence=["#636EFA"],
    )
    bar_figure.update_layout(template="plotly_white", showlegend=False)
    bar_figure.update_xaxes(tickangle=25)

    return pie_figure, bar_figure


app = Dash(__name__)
app.title = "Australia Wildfire Dashboard"
app.config.suppress_callback_exceptions = True

app.layout = html.Div(
    children=[
        html.H1(
            "Australia Wildfire Dashboard",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 26},
        ),
        html.Div(
            [
                html.Div(
                    [
                        html.H2("Select Region:", style={"marginRight": "2em"}),
                        dcc.RadioItems(
                            options=REGION_OPTIONS,
                            value=DEFAULT_REGION,
                            id="region",
                            inline=True,
                            labelStyle={"marginRight": "16px"},
                        ),
                        html.H2("Select Year:", style={"marginRight": "2em"}),
                        dcc.Dropdown(
                            options=[{"label": str(year), "value": year} for year in YEAR_OPTIONS],
                            value=DEFAULT_YEAR,
                            id="year",
                            clearable=False,
                            style={"maxWidth": "650px"},
                        ),
                    ],
                    style={"padding": "0 8px 22px"},
                ),
                html.Div(
                    [
                        html.Div([], id="plot1", style={"width": "50%", "minWidth": "500px"}),
                        html.Div([], id="plot2", style={"width": "50%", "minWidth": "500px"}),
                    ],
                    style={"display": "flex", "flexWrap": "wrap"},
                ),
            ]
        ),
    ],
    style={"maxWidth": "1600px", "margin": "0 auto", "padding": "20px"},
)


@app.callback(
    Output("plot1", "children"),
    Output("plot2", "children"),
    Input("region", "value"),
    Input("year", "value"),
)
def reg_year_display(input_region, input_year):
    """Update both graphs whenever the selected region or year changes."""
    figure1, figure2 = create_wildfire_figures(input_region, input_year)
    return dcc.Graph(figure=figure1), dcc.Graph(figure=figure2)


def save_static_result(region: str = DEFAULT_REGION, year: int = DEFAULT_YEAR) -> None:
    """Save a self-contained HTML copy of the default dashboard result."""
    pie_figure, bar_figure = create_wildfire_figures(region, year)
    pie_html = pie_figure.to_html(
        full_html=False,
        include_plotlyjs=True,
        config={"displaylogo": False, "responsive": True},
    )
    bar_html = bar_figure.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"displaylogo": False, "responsive": True},
    )

    region_labels = " ".join(
        f'<label><input type="radio" name="region" '
        f'{"checked" if item["value"] == region else ""} disabled> '
        f'{item["label"]}</label>'
        for item in REGION_OPTIONS
    )
    year_options = "".join(
        f'<option value="{option}" {"selected" if option == year else ""}>{option}</option>'
        for option in YEAR_OPTIONS
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Australia Wildfire Dashboard - Saved Result</title>
  <style>
    body {{ font-family: Arial, sans-serif; color: #222; margin: 0; background: #fff; }}
    main {{ max-width: 1600px; margin: 0 auto; padding: 20px; }}
    h1 {{ text-align: center; color: #503D36; font-size: 26px; }}
    h2 {{ font-size: 20px; margin: 18px 0 10px; }}
    .radios label {{ margin-right: 16px; white-space: nowrap; }}
    select {{ width: 650px; max-width: 100%; height: 38px; font-size: 16px; }}
    .note {{ color: #555; font-size: 14px; }}
    .charts {{ display: grid; grid-template-columns: repeat(2, minmax(500px, 1fr)); }}
    @media (max-width: 1050px) {{ .charts {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <main>
    <h1>Australia Wildfire Dashboard</h1>
    <h2>Select Region:</h2>
    <div class="radios">{region_labels}</div>
    <h2>Select Year:</h2>
    <select disabled>{year_options}</select>
    <p class="note">Saved run result for {region}, {year}. Run the Python file to change the selections interactively.</p>
    <div class="charts"><div>{pie_html}</div><div>{bar_html}</div></div>
  </main>
</body>
</html>
"""
    RESULT_FILE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    save_static_result(DEFAULT_REGION, DEFAULT_YEAR)
    app.run(debug=False, host="127.0.0.1", port=8053)
