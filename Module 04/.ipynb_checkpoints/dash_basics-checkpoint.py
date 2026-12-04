"""Module 04 Lab 02: Dash Basics - HTML and Core Components."""

from pathlib import Path

import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html


# TASK 1 - Data preparation
DATA_FILE = Path(__file__).with_name("airline_data.csv")

airline_data = pd.read_csv(
    DATA_FILE,
    encoding="ISO-8859-1",
    dtype={
        "Div1Airport": str,
        "Div1TailNum": str,
        "Div2Airport": str,
        "Div2TailNum": str,
    },
)

# Use the same reproducible sample required by the lab.
data = airline_data.sample(n=500, random_state=42).copy()

# Create the distance-group pie chart.
fig = px.pie(
    data,
    values="Flights",
    names="DistanceGroup",
    title="Distance group proportion by flights",
)


# TASK 2 - Create the Dash application
app = Dash(__name__)
app.title = "Airline On-time Performance Dashboard"


# TASKS 3-5 - Add the title, description, and graph.
# The title below also completes Practice Task 1 (updated title and font size 50).
app.layout = html.Div(
    children=[
        html.H1(
            "Airline On-time Performance Dashboard",
            style={
                "textAlign": "center",
                "color": "#503D36",
                "fontSize": 50,
            },
        ),
        html.P(
            "Proportion of distance group "
            "(250 mile distance interval group) by flights.",
            style={
                "textAlign": "center",
                "color": "#F57241",
            },
        ),
        dcc.Graph(
            id="distance-group-pie-chart",
            figure=fig,
        ),
    ]
)


# TASK 6 - Run the application.
# Practice Task 3: press Ctrl+C in the terminal to stop the app.
if __name__ == "__main__":
    print(f"Loaded {len(airline_data):,} rows; dashboard sample: {len(data)} rows.")
    app.run(host="127.0.0.1", port=8050, debug=False)
