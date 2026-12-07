import streamlit as st
import pandas as pd

st.set_page_config(page_title="AI Risk Dashboard", layout="wide")

df = pd.read_csv("AI_risk_actor_data.csv")

st.title("Who Is Responsible, Who Is Vulnerable?")
st.write("Test: the data loaded.")
st.dataframe(df)
