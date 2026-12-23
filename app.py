from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "donations.csv"
FOODS = ["Biryani", "Rice", "Curry", "Bread", "Produce"]

st.set_page_config(page_title="FoodRescue Analytics", page_icon="🍲", layout="wide")
st.markdown("""
<style>
.stApp {background: linear-gradient(135deg,#0f2027 0%,#14452f 50%,#1f1c2c 100%); background-attachment: fixed;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {background: linear-gradient(180deg,#134e3a,#0b1f1a);}
[data-testid="stMetric"] {background: rgba(255,255,255,.08); border-left: 5px solid #ffb703;
  border-radius: 12px; padding: 16px 20px;}
</style>
""", unsafe_allow_html=True)


def rescue_chance(qty, hours, km):
    """Simple estimate: more time and shorter distance raise the chance."""
    score = 60 + min(hours, 12) * 4 - km * 4 - max(qty - 30, 0) * 0.5
    return int(max(5, min(score, 95)))


df = pd.read_csv(DATA)

with st.sidebar.form("donation"):
    st.subheader("➕ Log new surplus food")
    name = st.text_input("Restaurant / donor name")
    food = st.selectbox("Food type", FOODS)
    qty = st.number_input("Quantity (kg)", 1, 500, 6)
    hours = st.number_input("Hours until expiry", 1, 72, 6)
    km = st.number_input("Distance to nearest NGO (km)", 0, 50, 2)
    submitted = st.form_submit_button("Predict and submit donation", type="primary")

if submitted:
    if not name.strip():
        st.sidebar.error("Enter the donor name.")
    else:
        chance = rescue_chance(qty, hours, km)
        status = "Rescued" if chance >= 50 else "Missed"
        df.loc[len(df)] = [name.strip(), food, qty, hours, km, status]
        df.to_csv(DATA, index=False)
        show = st.sidebar.success if chance >= 50 else st.sidebar.warning
        show(f"Saved. Rescue chance: {chance}% (marked {status})")

st.title("🍲 Hyderabad FoodRescue")
st.caption("Real-time food waste and donation analytics")

total = df.Quantity_kg.sum()
saved = df.loc[df.Status == "Rescued", "Quantity_kg"].sum()
a, b, c = st.columns(3)
a.metric("Total food logged", f"{total} kg")
b.metric("Total food rescued", f"{saved} kg")
c.metric("Rescue success rate", f"{saved / total:.1%}" if total else "0%")

st.subheader("📊 Food quantity by category")
grouped = df.groupby("Food_Type", as_index=False).Quantity_kg.sum()
chart = alt.Chart(grouped).mark_bar(color="#ffb703", cornerRadiusEnd=6).encode(
    x=alt.X("Food_Type:N", title=None, sort="-y", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Quantity_kg:Q", title="Quantity (kg)"),
    tooltip=["Food_Type", "Quantity_kg"],
).properties(height=320, background="transparent")
st.altair_chart(chart)

st.subheader("📋 Live donation feed")
picked = st.multiselect("Filter by food type", FOODS)
view = df[df.Food_Type.isin(picked)] if picked else df


def urgent(row):
    style = "background-color: rgba(230,57,70,.35)" if row.Hours_Until_Expiry <= 3 else ""
    return [style] * len(row)


st.dataframe(view.iloc[::-1].style.apply(urgent, axis=1), hide_index=True)
st.caption("Red rows expire within 3 hours.")
