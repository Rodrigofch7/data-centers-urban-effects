import pandas as pd
import altair as alt

from data_centers_next_door.data_visualizations.hp_hc_dumbnell_plots import (
    housing_costs_dumbbell,
    housing_price_dumbbell,
)

from data_centers_next_door.data_visualizations.impact_score_bar_chart import impactscore_barchart


def test_dumbbell_and_impact_charts():
    df = pd.read_csv("data/chicago_data_centers_final.csv")

    df2 = pd.read_csv("data/chicago_data_centers_impact_scores.csv")

    # Testing housing price dumbbell plot:

    housing_price_plot = housing_price_dumbbell(df)

    assert isinstance(housing_price_plot, (alt.Chart, alt.LayerChart))

    row = df[df["DataCenter_Code"] == "DC01"].iloc[0]

    before_value = row["Housing_Avg_Price_Before_Permit"]

    after_value = row["Housing_Avg_Price_After_Permit"]

    assert pd.notna(before_value)
    assert pd.notna(after_value)

    # Testing housing costs dumbbell plot:

    costs_plot = housing_costs_dumbbell(df)
    assert isinstance(costs_plot, (alt.Chart, alt.LayerChart))

    row = df[df["DataCenter_Code"] == "DC01"].iloc[0]

    before_cost = row["HC_Score_Before"]
    after_cost = row["HC_Score_After"]

    assert pd.notna(before_cost)
    assert pd.notna(after_cost)

    # Testing impact score bar chart:

    impact_barchart = impactscore_barchart()
    assert isinstance(impact_barchart, alt.Chart)

    impact_row = df2[df2["DataCenter_Code"] == "DC01"].iloc[0]
    impact_value = impact_row["impact_score"]

    assert pd.notna(impact_value)

