import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="AI Risk Dashboard", layout="wide")

df = pd.read_csv("AI_risk_actor_data.csv")

st.title("Who Is Responsible, Who Is Vulnerable?")
st.header("Level 1: All actors")
st.write("This page shows each group of AI actors' average responsibility (blue) and vulnerability (orange) across 24 AI risks, using expert ratings on a 1 to 5 scale. General-purpose AI developers rate highest on responsibility (4.75) but only moderate on vulnerability (3.40), while AI users (4.88) and affected stakeholders (4.87) are the most vulnerable but are rated far less responsible (2.54 and 2.15).")

# One average per actor across the 24 risks
summary = df.groupby("actor")[["responsibility", "vulnerability", "gap"]].mean().reset_index()

# Reshape so the chart can color by "measure"
long = summary.melt(
    id_vars="actor",
    value_vars=["responsibility", "vulnerability"],
    var_name="measure",
    value_name="average",
)

order = summary.sort_values("responsibility", ascending=False)["actor"].tolist()

chart = (
    alt.Chart(long)
    .mark_bar()
    .encode(
        y=alt.Y("actor:N", sort=order, title=None),
        x=alt.X("average:Q", scale=alt.Scale(domain=[0, 5]), title="Average rating (1 to 5)"),
        yOffset="measure:N",
        color=alt.Color(
            "measure:N",
            scale=alt.Scale(domain=["responsibility", "vulnerability"],
                            range=["#257de0", "#f47230"]),
        ),
        tooltip=["actor", "measure", alt.Tooltip("average:Q", format=".2f")],
    )
)
st.altair_chart(chart, use_container_width=True)

st.dataframe(summary.round(2))
st.caption("The averages on this page were calculated for this dashboard as simple means of the expert median ratings. The article does not report them. Affected stakeholders are averaged over 23 risks, because their rating for competitive dynamics is missing in the source data and was not counted as zero.")
