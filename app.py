"""
app.py — Airline delay dashboard (July 2022, U.S. flights)
Run locally from the project root:   streamlit run app.py
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).parent / "data" / "app"
BLUE, GREY = "#257de0", "#c8c8c8"

st.set_page_config(page_title="Airline Delay Intelligence", page_icon="✈️", layout="wide")


@st.cache_data
def load_tables():
    return {name: pd.read_csv(DATA_DIR / f"{name}.csv")
            for name in ["status", "hourly", "airports", "propagation"]}


t = load_tables()

# ---------- Sidebar: airline filter ----------
names = t["status"].set_index("Operating_Airline")["airline_name"]
st.sidebar.header("Filter")
chosen = st.sidebar.multiselect(
    "Operating airline", options=list(names.index),
    format_func=lambda code: f"{code} — {names[code]}",
    placeholder="All airlines",
)
selected = chosen or list(names.index)          # nothing chosen = all airlines


def pick(table):
    return table[table["Operating_Airline"].isin(selected)]


# ---------- Header + KPI tiles ----------
st.title("✈️ Airline Operational Intelligence — July 2022")
st.caption("605,705 completed U.S. domestic flights · BTS on-time data · "
           "[GitHub repo](https://github.com/stargazer0204/airline-delay-intelligence)")

s = pick(t["status"]).sum(numeric_only=True)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Flights", f"{int(s['flights']):,}", border=True)
k2.metric("Arrived 15+ min late", f"{s['arr_late'] / s['completed']:.1%}",
          help="Share of completed flights", border=True)
k3.metric("Cancelled", f"{s['cancelled'] / s['flights']:.2%}", border=True)
k4.metric("Diverted", f"{s['diverted'] / s['flights']:.2%}", border=True)

tab_when, tab_where, tab_why, tab_model = st.tabs(
    ["When: time of day", "Where: airports", "Why: delay propagation", "Model"])

# ---------- Tab 1: hourly ----------
with tab_when:
    h = pick(t["hourly"]).groupby("DepHour", as_index=False)[["flights", "arr_late"]].sum()
    h["late_pct"] = h["arr_late"] / h["flights"] * 100
    min_n = 300
    chart = alt.Chart(h).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("DepHour:O", title="Scheduled departure hour (local time)"),
        y=alt.Y("late_pct:Q", title="% arriving 15+ min late"),
        color=alt.condition(alt.datum.flights >= min_n, alt.value(BLUE), alt.value(GREY)),
        tooltip=[alt.Tooltip("DepHour:O", title="Hour"),
                 alt.Tooltip("flights:Q", title="Flights", format=","),
                 alt.Tooltip("late_pct:Q", title="Late %", format=".1f")],
    )
    st.subheader("Lateness builds through the day")
    st.altair_chart(chart, width="stretch")
    st.caption(f"Grey bars: fewer than {min_n} flights in that hour — rate unreliable. Hover a bar for details.")

# ---------- Tab 2: airports ----------
with tab_where:
    min_dep = st.slider("Minimum departures in July (filters out noisy small airports)",
                        100, 5000, 1000, step=100)
    a = (pick(t["airports"])
         .groupby("Origin", as_index=False)
         .agg(city=("city", "first"), flights=("flights", "sum"),
              dep_late=("dep_late", "sum"), taxi_out_sum=("taxi_out_sum", "sum")))
    a = a[a["flights"] >= min_dep].copy()
    a["dep_late_pct"] = a["dep_late"] / a["flights"] * 100
    a["avg_taxi_out"] = a["taxi_out_sum"] / a["flights"]
    worst = a.nlargest(15, "dep_late_pct")

    st.subheader("Worst 15 origin airports for late departures")
    if worst.empty:
        st.info("No airport meets the minimum — lower the slider.")
    else:
        chart = alt.Chart(worst).mark_bar(color=BLUE, cornerRadiusTopRight=3,
                                          cornerRadiusBottomRight=3).encode(
            x=alt.X("dep_late_pct:Q", title="% departing 15+ min late"),
            y=alt.Y("Origin:N", sort="-x", title=None),
            tooltip=[alt.Tooltip("Origin:N", title="Airport"), alt.Tooltip("city:N", title="City"),
                     alt.Tooltip("flights:Q", title="Departures", format=","),
                     alt.Tooltip("dep_late_pct:Q", title="Late %", format=".1f"),
                     alt.Tooltip("avg_taxi_out:Q", title="Avg taxi-out (min)", format=".1f")],
        )
        st.altair_chart(chart, width="stretch")
    st.caption("Finding: worst busy airports are Southwest bases; at the same airports Southwest departs "
               "late 15–26 points more often than other airlines.")

# ---------- Tab 3: propagation ----------
with tab_why:
    p = (pick(t["propagation"])
         .groupby(["bucket_order", "inbound_bucket"], as_index=False)[["flights", "dep_late"]].sum()
         .sort_values("bucket_order"))
    p["dep_late_pct"] = p["dep_late"] / p["flights"] * 100
    chart = alt.Chart(p).mark_bar(color=BLUE, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("inbound_bucket:N", sort=list(p["inbound_bucket"]),
                title="Same aircraft's previous-leg arrival delay (minutes)"),
        y=alt.Y("dep_late_pct:Q", title="% of next departures 15+ min late",
                scale=alt.Scale(domain=[0, 100])),
        tooltip=[alt.Tooltip("inbound_bucket:N", title="Inbound delay"),
                 alt.Tooltip("flights:Q", title="Flights", format=","),
                 alt.Tooltip("dep_late_pct:Q", title="Next departure late %", format=".1f")],
    )
    st.subheader("A late inbound aircraft makes the next departure late")
    st.altair_chart(chart, width="stretch")
    st.caption("All airlines: next departure late 75.5% after a late inbound vs 14.3% after an on-time one. "
               "Southwest's 45-min median turnaround (vs 60 min) passes on delays 91% vs 70% of the time.")

# ---------- Tab 4: model ----------
with tab_model:
    st.subheader("Predicting 15+ min late arrivals")
    st.dataframe(pd.DataFrame({
        "Model": ["Planning (schedule time)", "Day-of-operations (inbound leg landed)"],
        "Key extra features": ["leg of day, scheduled turnaround", "+ inbound aircraft's arrival delay"],
        "Test ROC-AUC": [0.733, 0.826],
    }), hide_index=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Flights flagged", "12.4%", border=True)
    c2.metric("Alerts correct (precision)", "89.0%", border=True)
    c3.metric("Late flights caught (recall)", "44.0%", border=True)
    st.caption("Day-of-ops model at threshold 0.8 on the held-out test week (Jul 25–31), scored once. "
               "Sized for an ops centre that can act on ~10–15% of departures. Figures are for all airlines.")