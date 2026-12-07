import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="AI Risk Dashboard", layout="wide")

df = pd.read_csv("AI_risk_actor_data.csv")
BLUE, ORANGE = "#257de0", "#f47230"

# ---------- remember where the viewer is ----------
if "level" not in st.session_state:
    st.session_state.level = 1
    st.session_state.actor = None
    st.session_state.risk = None


def go(level, actor=None, risk=None):
    st.session_state.level = level
    st.session_state.actor = actor
    st.session_state.risk = risk


# ---------- one chart function used on every page ----------
def grouped_bars(data, label_col, order, x_title, height=None):
    long = data.melt(
        id_vars=label_col,
        value_vars=["responsibility", "vulnerability"],
        var_name="measure",
        value_name="rating",
    ).dropna(subset=["rating"])
    chart = (
        alt.Chart(long)
        .mark_bar()
        .encode(
            y=alt.Y(f"{label_col}:N", sort=order, title=None),
            x=alt.X("rating:Q", scale=alt.Scale(domain=[0, 5]), title=x_title),
            yOffset="measure:N",
            color=alt.Color(
                "measure:N",
                scale=alt.Scale(domain=["responsibility", "vulnerability"],
                                range=[BLUE, ORANGE]),
                title=None,
            ),
            tooltip=[label_col, "measure", alt.Tooltip("rating:Q", format=".2f")],
        )
    )
    if height:
        chart = chart.properties(height=height)
    return chart


# One "what to notice" sentence per actor (checked against the data)
NOTICE = {
    "AI Developer (General-purpose)": "Notice that its responsibility rating is 4 or 5 on every risk and its gap is never negative, so it is never rated more vulnerable than responsible.",
    "AI Developer (Specialised)": "Notice that it is never rated more vulnerable than responsible, with responsibility higher on 14 risks and the two ratings level on the other 10.",
    "AI Deployer": "Notice that its two ratings stay close together, with responsibility at 4 or 5 and vulnerability at 3 or 4 on every risk, so the gap is never more than +1.",
    "AI Infrastructure Provider": "Notice that it has the lowest average vulnerability of any group (2.79) and a low average responsibility (2.96), with the gap within 1 point either way on every risk.",
    "AI Governance Actor": "Notice that its average responsibility (4.17) is above its average vulnerability (3.67), and that its widest gap is inequality and unemployment (responsibility 5, vulnerability 3).",
    "AI User": "Notice that responsibility is lower than vulnerability on all 24 risks, with a gap of -3 on 10 of them.",
    "Affected Stakeholder": "Notice that responsibility is lower than vulnerability on all 23 rated risks, and the widest gap is toxic content (responsibility 1, vulnerability 5).",
}
GAP_NOTE = "Gap = responsibility minus vulnerability. A negative gap means the group is rated more vulnerable than responsible."

st.title("Who Is Responsible, Who Is Vulnerable?")

# =====================================================
# LEVEL 1: all actors
# =====================================================
if st.session_state.level == 1:
    st.header("Level 1: All actors")
    st.write("This page shows each group of AI actors' average responsibility (blue) and vulnerability (orange) across 24 AI risks, using expert ratings on a 1 to 5 scale. Notice that general-purpose AI developers rate highest on responsibility (4.75) but only moderate on vulnerability (3.40), while AI users (4.88) and affected stakeholders (4.87) are the most vulnerable but are rated far less responsible (2.54 and 2.15).")

    summary = df.groupby("actor")[["responsibility", "vulnerability", "gap"]].mean().reset_index()
    order = summary.sort_values("responsibility", ascending=False)["actor"].tolist()

    st.altair_chart(
        grouped_bars(summary, "actor", order, "Average rating (1 to 5)")
    )
    st.dataframe(summary.round(2))
    st.caption("The averages on this page were calculated for this dashboard as simple means of the expert median ratings. The article does not report them. Affected stakeholders are averaged over 23 risks, because their rating for competitive dynamics is missing in the source data and was not counted as zero.")

    st.subheader("Drill down")
    pick = st.selectbox("Pick an actor to see its risks", order)
    st.button("See this actor's 24 risks", on_click=go, args=(2, pick))

# =====================================================
# LEVEL 2: one actor, all risks
# =====================================================
elif st.session_state.level == 2:
    actor = st.session_state.actor
    sub = df[df["actor"] == actor].copy()
    rated = sub.dropna(subset=["gap"])

    st.button("Back to all actors", on_click=go, args=(1,))
    st.header(f"Level 2: {actor}")
    st.write(f'This page shows how the group "{actor}" is rated on each AI risk, with responsibility in blue and vulnerability in orange (expert ratings, 1 to 5). {NOTICE[actor]}')
    st.caption(GAP_NOTE)

    if len(rated) < len(sub):
        missing = ", ".join(sub[sub["gap"].isna()]["risk"])
        st.warning(f"Not rated in the source data: {missing}. It is left out of the chart and is not counted as zero.")

    order = rated.sort_values("gap", ascending=False)["risk"].tolist()
    st.altair_chart(
        grouped_bars(sub, "risk", order, "Rating (1 to 5)", height=len(order) * 34)
    )
    st.dataframe(sub[["risk", "responsibility", "vulnerability", "gap"]].sort_values("gap", ascending=False),
                 hide_index=True)

    st.subheader("Drill down")
    pick = st.selectbox("Pick a risk to compare all seven actor groups", sorted(sub["risk"]))
    st.button("See this risk across all actors", on_click=go, args=(3, actor, pick))

# =====================================================
# LEVEL 3: one risk, all actors
# =====================================================
else:
    actor = st.session_state.actor
    risk = st.session_state.risk
    sub = df[df["risk"] == risk].copy()
    rated = sub.dropna(subset=["gap"])

    c1, c2 = st.columns(2)
    c1.button("Back to all actors", on_click=go, args=(1,))
    c2.button(f"Back to {actor}", on_click=go, args=(2, actor))

    st.header(f"Level 3: {risk}")

    max_r = rated["responsibility"].max()
    max_v = rated["vulnerability"].max()
    top_r = " and ".join(rated[rated["responsibility"] == max_r]["actor"])
    top_v = " and ".join(rated[rated["vulnerability"] == max_v]["actor"])
    st.write(f"This page shows how all seven actor groups are rated on {risk}, with responsibility in blue and vulnerability in orange (expert ratings, 1 to 5). The highest responsibility rating ({max_r:g}) goes to {top_r}, and the highest vulnerability rating ({max_v:g}) goes to {top_v}.")
    st.caption(GAP_NOTE)

    if len(rated) < len(sub):
        missing = ", ".join(sub[sub["gap"].isna()]["actor"])
        st.warning(f"Not rated in the source data: {missing}. It is left out of the chart and is not counted as zero.")
    if risk == "AI welfare":
        st.warning("The article leaves AI welfare out of its own figures, because experts found it hard to apply the actor framing to AI systems. These ratings are shown as provided, so read them with caution.")

    order = rated.sort_values("gap", ascending=False)["actor"].tolist()
    st.altair_chart(
        grouped_bars(sub, "actor", order, "Rating (1 to 5)")
    )
    st.dataframe(sub[["actor", "responsibility", "vulnerability", "gap"]].sort_values("gap", ascending=False),
                 hide_index=True)
