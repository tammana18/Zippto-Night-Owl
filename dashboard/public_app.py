import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Zippto Night Owl | Public Executive Snapshot",
    page_icon="🌙",
    layout="wide"
)

NAVY = "#101827"
PANEL = "#19263A"
TEAL = "#20C9B0"
ORANGE = "#FF9F43"
BLUE = "#55A6FF"

st.markdown("""
<style>
.stApp { background: #101827; color: #F4F7FB; }
[data-testid="stSidebar"] { background: #172337; }
h1, h2, h3 { color: #F4F7FB !important; }
[data-testid="stMetric"] {
    background: #19263A; border: 1px solid #2B3C55;
    padding: 16px; border-radius: 12px;
}
[data-testid="stMetricLabel"] { color: #A7B5C9; }
[data-testid="stMetricValue"] { color: #FFFFFF; }
</style>
""", unsafe_allow_html=True)

# Aggregate-only figures already disclosed in the project report.
# No customer-, order-, rider-, or store-level records are included.
city_gmv = pd.DataFrame({
    "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    "Net GMV (₹)": [32262302.55, 29298460.94, 17103867.97, 16889936.70]
})

city_night_cm = pd.DataFrame({
    "City": ["Hyderabad", "Gurugram", "Mumbai", "Bengaluru"],
    "Night CM / Order (₹)": [-51.74, -49.95, -9.17, -1.58]
})

period = pd.DataFrame({
    "Period": ["Day", "Night"],
    "AOV (₹)": [575.38, 475.08],
    "Refund rate (%)": [1.81, 2.71],
    "Contribution margin / order (₹)": [97.19, -21.20]
})

st.title("🌙 ZIPTTO NIGHT OWL")
st.caption("PUBLIC EXECUTIVE ANALYTICS SNAPSHOT | Aggregate metrics only")
st.info(
    "This public version displays aggregate project findings only. "
    "It does not contain raw orders or customer, rider, or store identifiers."
)

st.header("Executive summary")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered orders", "318,436", help="Cleaned delivered orders across the 16-week dataset.")
c2.metric("Night order share", "16.89%", help="Since launch on 28 September 2026.")
c3.metric("Night AOV", "₹475.08")
c4.metric("Night CM / order", "−₹21.20")

st.caption("Night = 00:00–03:59 IST. Launch-period metrics start 28 September 2026.")

st.divider()
st.header("01 | Day vs Night")
st.dataframe(period, use_container_width=True, hide_index=True)

left, right = st.columns(2)
with left:
    fig = px.bar(
        period, x="Period", y="AOV (₹)", color="Period",
        color_discrete_map={"Day": BLUE, "Night": ORANGE},
        title="Average order value"
    )
    fig.update_layout(paper_bgcolor=PANEL, plot_bgcolor=PANEL,
                      font_color="white", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
with right:
    fig = px.bar(
        period, x="Period", y="Contribution margin / order (₹)",
        color="Period", color_discrete_map={"Day": TEAL, "Night": ORANGE},
        title="Contribution margin per order"
    )
    fig.add_hline(y=0, line_dash="dash", line_color="white")
    fig.update_layout(paper_bgcolor=PANEL, plot_bgcolor=PANEL,
                      font_color="white", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.header("02 | City-wise net GMV since launch")
fig = px.bar(
    city_gmv.sort_values("Net GMV (₹)"),
    x="Net GMV (₹)", y="City", orientation="h",
    title="Net GMV by city",
    text_auto=",.0f"
)
fig.update_layout(paper_bgcolor=PANEL, plot_bgcolor=PANEL, font_color="white")
st.plotly_chart(fig, use_container_width=True)
st.dataframe(city_gmv, use_container_width=True, hide_index=True)

st.divider()
st.header("03 | City-wise night profitability")
fig = px.bar(
    city_night_cm.sort_values("Night CM / Order (₹)"),
    x="Night CM / Order (₹)", y="City", orientation="h",
    color="Night CM / Order (₹)", color_continuous_scale="RdYlGn",
    title="Night contribution margin per order by city"
)
fig.add_vline(x=0, line_dash="dash", line_color="white")
fig.update_layout(paper_bgcolor=PANEL, plot_bgcolor=PANEL, font_color="white")
st.plotly_chart(fig, use_container_width=True)
st.dataframe(city_night_cm, use_container_width=True, hide_index=True)

st.divider()
st.header("04 | Customer and refund indicators")
a, b, c = st.columns(3)
a.metric("Night repeat rate", "85.72%", help="7,687 repeat customers out of 8,968 customers with at least one night order.")
b.metric("Night refund rate", "2.71%")
c.metric("Day refund rate", "1.81%")

st.divider()
st.header("05 | Free-delivery experiment")
experiment = pd.DataFrame({
    "Group": ["Control", "Free delivery"],
    "Night orders per assigned user": [0.6530, 0.750261],
    "Night-order conversion (%)": [21.18, 21.53]
})
st.dataframe(experiment, use_container_width=True, hide_index=True)
lift = (0.750261 / 0.6530 - 1) * 100
x, y = st.columns(2)
x.metric("Night-order frequency lift", f"+{lift:.2f}%")
y.metric("Conversion difference", "+0.353 percentage points")
st.warning(
    "Statistical interpretation: night-order frequency increased significantly "
    "(95% CI 0.0675 to 0.127; Welch p < 0.000001). Conversion difference was "
    "not statistically significant (p = 0.377279)."
)

st.divider()
st.header("06 | Executive recommendation")
st.markdown("""
- Do not expand night operations uniformly while average night contribution margin remains negative.
- Prioritize cost and utilization improvements in Hyderabad and Gurugram.
- Treat free delivery as a controlled pilot: order frequency improved, but conversion did not show a statistically significant increase.
- Reassess expansion only after night contribution margin becomes positive and remains stable.
""")

st.caption(
    "Source: Zippto Night Owl project analysis and final report. "
    "This is an aggregate-only public snapshot, not a live connection to raw operational data."
)
