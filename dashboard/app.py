
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl | Executive Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#101827"
PANEL = "#19263A"
TEAL = "#20C9B0"
ORANGE = "#FF9F43"
RED = "#FF6B6B"
BLUE = "#55A6FF"
MUTED = "#A7B5C9"

st.markdown("""
<style>
.stApp {
    background: #101827;
    color: #F4F7FB;
}
[data-testid="stSidebar"] {
    background: #172337;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #F4F7FB !important;
}
[data-testid="stMetric"] {
    background: #19263A;
    border: 1px solid #2B3C55;
    padding: 18px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {
    color: #A7B5C9;
}
[data-testid="stMetricValue"] {
    color: #FFFFFF;
}
.insight {
    background: #19263A;
    border-left: 4px solid #20C9B0;
    padding: 16px;
    border-radius: 9px;
    margin: 8px 0 16px 0;
}
.warning-insight {
    background: #19263A;
    border-left: 4px solid #FF9F43;
    padding: 16px;
    border-radius: 9px;
    margin: 8px 0 16px 0;
}
.small-note {
    color: #A7B5C9;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

@st.cache_data
def load_csv(filename):
    return pd.read_csv(ROOT / "data" / filename)

@st.cache_data
def load_costs():
    with open(ROOT / "data" / "cost_sheet.json", encoding="utf-8") as f:
        return json.load(f)

@st.cache_data
def load_rider_costs():
    return pd.read_csv(ROOT / "data" / "cost_rider_by_hour.csv")


try:
    orders = load_csv("cleaned_orders.csv")
    stores = load_csv("stores.csv")
    assignment = load_csv("experiment_assignment.csv")
    costs = load_costs()
    rider_costs = load_rider_costs()

except Exception as e:
    st.error(f"Data loading error: {e}")
    st.stop()


orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders["is_night"] = orders["created_at_ist"].dt.hour.between(0, 3)
orders["period"] = np.where(
    orders["is_night"], "Night", "Day"
)

# --------------------------------------------------
# COST CONFIGURATION
# --------------------------------------------------

goods_margin = float(costs["gross_margin_on_goods"])
packaging_cost = float(costs["packaging_cost_per_order"])
night_store_cost = float(
    costs["night_store_cost_per_store_per_night_inr"]
)

# Find hour and rider cost columns automatically
hour_col = next(
    (c for c in rider_costs.columns
     if c.lower() in ["hour", "order_hour", "hour_of_day"]),
    rider_costs.columns[0]
)

cost_candidates = [
    c for c in rider_costs.columns
    if c != hour_col and pd.api.types.is_numeric_dtype(rider_costs[c])
]

if not cost_candidates:
    st.error("Could not identify the rider cost column.")
    st.stop()

rider_col = cost_candidates[0]

rider_map = dict(zip(
    rider_costs[hour_col].astype(int),
    rider_costs[rider_col].astype(float)
))


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.markdown("# 🌙 ZIPTTO")
st.sidebar.caption("NIGHT OWL ANALYTICS")

st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

analysis_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= launch)
].copy()

# Attach experiment assignment to each customer's delivered orders.
# Keep unassigned customers visible so the filter does not silently drop orders.
assignment_for_filter = assignment.copy()
assignment_for_filter["assigned_at"] = pd.to_datetime(
    assignment_for_filter["assigned_at"], errors="coerce"
)
assignment_for_filter = assignment_for_filter[
    assignment_for_filter["assigned_at"] >= launch.tz_localize(None)
].drop_duplicates(subset="customer_id", keep="first")

analysis_orders = analysis_orders.merge(
    assignment_for_filter[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left"
)
analysis_orders["experiment_group"] = (
    analysis_orders["experiment_group"].fillna("Unassigned")
)

# Reusable time dimensions for dashboard filters.
analysis_orders["week"] = (
    analysis_orders["created_at_ist"].dt.strftime("%G-W%V")
)
analysis_orders["hour_band"] = np.where(
    analysis_orders["is_night"],
    "Night (00:00-03:59)",
    "Day (04:00-23:59)"
)

min_date = analysis_orders["created_at_ist"].min().date()
max_date = analysis_orders["created_at_ist"].max().date()

date_range = st.sidebar.date_input(
    "Analysis period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

cities = ["All Cities"] + sorted(
    analysis_orders["city"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "Select city",
    cities
)

weeks = ["All Weeks"] + sorted(
    analysis_orders["week"].dropna().unique().tolist()
)
selected_week = st.sidebar.selectbox("Select week", weeks)

hour_bands = [
    "All Hours",
    "Night (00:00-03:59)",
    "Day (04:00-23:59)"
]
selected_hour_band = st.sidebar.selectbox(
    "Select hour band",
    hour_bands
)

experiment_groups = ["All Groups"] + sorted(
    analysis_orders["experiment_group"].dropna().unique().tolist()
)
selected_experiment_group = st.sidebar.selectbox(
    "Select experiment group",
    experiment_groups
)

filtered = analysis_orders[
    (analysis_orders["created_at_ist"].dt.date >= start_date) &
    (analysis_orders["created_at_ist"].dt.date <= end_date)
].copy()

if selected_city != "All Cities":
    filtered = filtered[filtered["city"] == selected_city]

if selected_week != "All Weeks":
    filtered = filtered[filtered["week"] == selected_week]

if selected_hour_band != "All Hours":
    filtered = filtered[filtered["hour_band"] == selected_hour_band]

if selected_experiment_group != "All Groups":
    filtered = filtered[
        filtered["experiment_group"] == selected_experiment_group
    ]

night = filtered[filtered["is_night"]].copy()
day = filtered[~filtered["is_night"]].copy()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    "<h1>🌙 ZIPTTO NIGHT OWL</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='color:#A7B5C9;'>"
    "EXECUTIVE COMMAND CENTER | NIGHT OPERATIONS & PROFITABILITY"
    "</p>",
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

total_orders = len(filtered)
night_orders = len(night)
night_share = (
    night_orders / total_orders * 100
    if total_orders else 0
)

night_aov = night["gmv"].mean() if night_orders else 0
night_gmv = night["gmv"].sum()

k1, k2, k3, k4 = st.columns(4)

k1.metric("DELIVERED ORDERS", f"{total_orders:,}")
k2.metric("NIGHT ORDERS", f"{night_orders:,}")
k3.metric("NIGHT ORDER SHARE", f"{night_share:.2f}%")
k4.metric("NIGHT AOV", f"₹{night_aov:,.2f}")

st.markdown(
    "<p class='small-note'>"
    "Night = 12:00 AM to 3:59 AM IST | "
    "Delivered orders only | Launch period starts 28 Sep 2026"
    "</p>",
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# DAY VS NIGHT
# --------------------------------------------------

st.header("01 | Day vs Night Performance")

comparison = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Orders": [len(day), len(night)],
    "GMV": [day["gmv"].sum(), night["gmv"].sum()],
    "AOV": [
        day["gmv"].mean() if len(day) else 0,
        night["gmv"].mean() if len(night) else 0
    ]
})

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        comparison,
        x="Period",
        y="Orders",
        color="Period",
        color_discrete_map={"Day": BLUE, "Night": ORANGE},
        title="Delivered Orders"
    )
    fig.update_layout(
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font_color="white",
        showlegend=False
    )
    st.plotly_chart(fig, width="stretch")

with c2:
    fig = px.bar(
        comparison,
        x="Period",
        y="AOV",
        color="Period",
        color_discrete_map={"Day": BLUE, "Night": ORANGE},
        title="Average Order Value"
    )
    fig.update_layout(
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font_color="white",
        showlegend=False,
        yaxis_title="AOV (₹)"
    )
    st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# CONTRIBUTION MARGIN
# --------------------------------------------------

st.divider()
st.header("02 | Contribution Margin & Profitability")

filtered["order_hour"] = filtered["created_at_ist"].dt.hour
filtered["rider_cost"] = filtered["order_hour"].map(rider_map)

if filtered["rider_cost"].isna().any():
    st.error("Rider cost missing for one or more order hours.")
    st.stop()

filtered["net_revenue"] = (
    (filtered["gmv"] - filtered["discount"]) * goods_margin
    + filtered["delivery_fee"]
)

filtered["variable_cm"] = (
    filtered["net_revenue"]
    - filtered["rider_cost"]
    - packaging_cost
)

# Allocate fixed store-night cost across night orders.
# Count all calendar nights in the full analysis period.
all_dates = orders[
    (orders["created_at_ist"] >= launch) &
    (orders["status"] == "DELIVERED")
]["created_at_ist"].dt.date

last_data_date = max(all_dates) if len(all_dates) else end_date

calendar_nights = (
    pd.Timestamp(last_data_date) -
    pd.Timestamp(launch.date())
).days + 1

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
]

store_city_counts = (
    night_stores.groupby("city")["store_id"].nunique()
)

if selected_city == "All Cities":
    total_night_stores = night_stores["store_id"].nunique()
else:
    total_night_stores = int(
        store_city_counts.get(selected_city, 0)
    )

fixed_night_cost = (
    total_night_stores *
    calendar_nights *
    night_store_cost
)

total_night_orders_all = len(
    analysis_orders[analysis_orders["is_night"]]
)

if selected_city == "All Cities":
    total_night_orders_for_allocation = total_night_orders_all
else:
    total_night_orders_for_allocation = len(
        analysis_orders[
            (analysis_orders["is_night"]) &
            (analysis_orders["city"] == selected_city)
        ]
    )

fixed_cost_per_night_order = (
    fixed_night_cost / total_night_orders_for_allocation
    if total_night_orders_for_allocation else 0
)

filtered["fixed_store_cost"] = np.where(
    filtered["is_night"],
    fixed_cost_per_night_order,
    0
)

filtered["contribution_margin"] = (
    filtered["variable_cm"] -
    filtered["fixed_store_cost"]
)

night_cm = (
    filtered.loc[filtered["is_night"], "contribution_margin"].mean()
    if night_orders else 0
)

day_cm = (
    filtered.loc[~filtered["is_night"], "contribution_margin"].mean()
    if len(day) else 0
)

m1, m2, m3 = st.columns(3)

m1.metric("NIGHT CM / ORDER", f"₹{night_cm:,.2f}")
m2.metric("DAY CM / ORDER", f"₹{day_cm:,.2f}")
m3.metric("NIGHT STORE COST", f"₹{fixed_night_cost:,.0f}")

cm_comparison = pd.DataFrame({
    "Period": ["Day", "Night"],
    "CM per Order": [day_cm, night_cm]
})

fig = px.bar(
    cm_comparison,
    x="Period",
    y="CM per Order",
    color="Period",
    color_discrete_map={"Day": TEAL, "Night": ORANGE},
    title="Contribution Margin per Order"
)

fig.add_hline(y=0, line_dash="dash", line_color="white")
fig.update_layout(
    paper_bgcolor=PANEL,
    plot_bgcolor=PANEL,
    font_color="white",
    showlegend=False,
    yaxis_title="Contribution Margin (₹)"
)

st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# CITY-WISE PROFITABILITY
# --------------------------------------------------

st.divider()
st.header("03 | City-wise Night Performance")

city_rows = []

for city, group in filtered.groupby("city"):

    city_night = group[group["is_night"]].copy()

    city_stores = int(store_city_counts.get(city, 0))

    city_fixed_cost = (
        city_stores * calendar_nights * night_store_cost
    )

    city_night_count = len(city_night)

    if city_night_count:
        city_night["rider_cost"] = (
            city_night["created_at_ist"].dt.hour.map(rider_map)
        )

        variable = (
            (city_night["gmv"] - city_night["discount"])
            * goods_margin
            + city_night["delivery_fee"]
            - city_night["rider_cost"]
            - packaging_cost
        )

        city_cm = (
            variable.sum() - city_fixed_cost
        ) / city_night_count

    else:
        city_cm = 0

    city_rows.append({
        "City": city,
        "Night Orders": city_night_count,
        "Night GMV": city_night["gmv"].sum(),
        "Fixed Store Cost": city_fixed_cost,
        "CM per Night Order": city_cm
    })

city_data = pd.DataFrame(
    city_rows,
    columns=[
        "City", "Night Orders", "Night GMV",
        "Fixed Store Cost", "CM per Night Order"
    ]
)

if selected_city != "All Cities":
    city_data = city_data[
        city_data["City"] == selected_city
    ]

left, right = st.columns(2)

with left:
    fig = px.bar(
        city_data.sort_values("Night Orders"),
        x="Night Orders",
        y="City",
        orientation="h",
        color="Night Orders",
        title="Night Orders by City",
        color_continuous_scale="Teal"
    )
    fig.update_layout(
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font_color="white"
    )
    st.plotly_chart(fig, width="stretch")

with right:
    fig = px.bar(
        city_data.sort_values("CM per Night Order"),
        x="CM per Night Order",
        y="City",
        orientation="h",
        color="CM per Night Order",
        color_continuous_scale="RdYlGn",
        title="Night Contribution Margin by City"
    )
    fig.add_vline(x=0, line_dash="dash", line_color="white")
    fig.update_layout(
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font_color="white"
    )
    st.plotly_chart(fig, width="stretch")

st.dataframe(
    city_data.round(2),
    width="stretch",
    hide_index=True
)


# --------------------------------------------------
# DELIVERY PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("04 | Delivery Performance")

def on_time_rate(data):
    valid = data.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )
    if len(valid) == 0:
        return 0
    return (
        valid["delivered_minutes"] <=
        valid["promised_minutes"]
    ).mean() * 100

delivery_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "On-time Delivery": [
        on_time_rate(day),
        on_time_rate(night)
    ]
})

fig = px.bar(
    delivery_data,
    x="Period",
    y="On-time Delivery",
    color="Period",
    color_discrete_map={"Day": BLUE, "Night": TEAL},
    title="On-time Delivery Rate",
    range_y=[0, 100],
    text_auto=".2f"
)

fig.update_layout(
    paper_bgcolor=PANEL,
    plot_bgcolor=PANEL,
    font_color="white",
    showlegend=False,
    yaxis_title="On-time (%)"
)

st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# REFUND ANALYSIS
# --------------------------------------------------

st.divider()
st.header("05 | Refund Analysis")

all_refunds = orders[
    (orders["status"] == "REFUNDED") &
    (orders["created_at_ist"] >= launch)
].copy()

original_map = (
    filtered.groupby("order_id")["is_night"].first()
)

all_refunds["original_order_id"] = (
    all_refunds["order_id"].str.replace("-R", "", regex=False)
)

all_refunds["original_is_night"] = (
    all_refunds["original_order_id"].map(original_map)
)

refund_rows = all_refunds.dropna(
    subset=["original_is_night"]
)

refund_rows["period"] = np.where(
    refund_rows["original_is_night"],
    "Night",
    "Day"
)

refund_summary = []

for label, base in [
    ("Day", filtered[~filtered["is_night"]]),
    ("Night", filtered[filtered["is_night"]])
]:
    refunds = refund_rows[refund_rows["period"] == label]

    gmv = base["gmv"].sum()
    refund_gmv = abs(refunds["gmv"].sum())

    refund_summary.append({
        "Period": label,
        "GMV": gmv,
        "Refunded GMV": refund_gmv,
        "Refund Rate": refund_gmv / gmv * 100 if gmv else 0
    })

refund_data = pd.DataFrame(refund_summary)

fig = px.bar(
    refund_data,
    x="Period",
    y="Refund Rate",
    color="Period",
    color_discrete_map={"Day": BLUE, "Night": ORANGE},
    title="Refunded GMV as % of GMV",
    text_auto=".2f"
)

fig.update_layout(
    paper_bgcolor=PANEL,
    plot_bgcolor=PANEL,
    font_color="white",
    showlegend=False,
    yaxis_title="Refund Rate (%)"
)

st.plotly_chart(fig, width="stretch")
st.dataframe(
    refund_data.round(2),
    width="stretch",
    hide_index=True
)


# --------------------------------------------------
# EXPERIMENT ANALYSIS
# --------------------------------------------------

st.divider()
st.header("06 | Free Delivery Experiment")
st.caption(
    "Experiment comparison uses the full eligible randomized cohort; "
    "the sidebar experiment-group filter applies to the main dashboard metrics."
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

eligible_assignment = assignment[
    assignment["assigned_at"] >= launch.tz_localize(None)
].drop_duplicates(subset="customer_id")

experiment_night = analysis_orders[
    analysis_orders["is_night"]
]

experiment_counts = (
    experiment_night.groupby("customer_id")
    .size()
    .rename("night_orders")
)

experiment = eligible_assignment.merge(
    experiment_counts,
    on="customer_id",
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_summary = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    users_with_night_orders=(
        "night_orders", lambda x: (x > 0).sum()
    ),
    total_night_orders=("night_orders", "sum"),
    avg_orders_per_user=("night_orders", "mean")
).reset_index()

experiment_summary["conversion_pct"] = (
    experiment_summary["users_with_night_orders"] /
    experiment_summary["assigned_users"] * 100
)

st.dataframe(
    experiment_summary.round(4),
    width="stretch",
    hide_index=True
)

if {"control", "free_delivery"}.issubset(
    set(experiment_summary["experiment_group"])
):
    control = experiment[
        experiment["experiment_group"] == "control"
    ]["night_orders"].to_numpy()

    treatment = experiment[
        experiment["experiment_group"] == "free_delivery"
    ]["night_orders"].to_numpy()

    control_mean = control.mean()
    treatment_mean = treatment.mean()

    lift = (
        (treatment_mean / control_mean - 1) * 100
        if control_mean else 0
    )

    test = stats.ttest_ind(
        treatment, control, equal_var=False
    )

    e1, e2, e3 = st.columns(3)

    e1.metric("ORDER FREQUENCY LIFT", f"+{lift:.2f}%")
    e2.metric("CONTROL ORDERS / USER", f"{control_mean:.4f}")
    e3.metric("EXPERIMENT P-VALUE", f"{test.pvalue:.6f}")

    if test.pvalue < 0.05:
        st.success(
            "Order frequency difference is statistically significant."
        )
    else:
        st.warning(
            "Order frequency difference is not statistically significant."
        )

    st.markdown(
        "<div class='insight'>"
        "<b>Experiment interpretation</b><br>"
        "Free delivery increased night-order frequency in the experiment. "
        "Evaluate the additional delivery and promotion costs before "
        "making a profitability recommendation."
        "</div>",
        unsafe_allow_html=True
    )


# --------------------------------------------------
# EXECUTIVE INSIGHTS
# --------------------------------------------------

st.divider()
st.header("07 | Executive Business Insights")

if not city_data.empty:
    worst_city_name = city_data.sort_values(
        "CM per Night Order"
    ).iloc[0]["City"]
else:
    worst_city_name = "No matching city for the selected filters"

st.markdown(
    f"""
    <div class="warning-insight">
    <b>Profitability alert</b><br>
    Night contribution margin per order: ₹{night_cm:,.2f}.
    Review night operating costs and store utilization.
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    f"""
    <div class="insight">
    <b>City to investigate</b><br>
    {worst_city_name} has the lowest city-level night
    contribution margin per order in the displayed city results.
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    f"""
    <div class="insight">
    <b>Refund observation</b><br>
    Night refund rate is {refund_data.loc[
        refund_data["Period"] == "Night", "Refund Rate"
    ].iloc[0]:.2f}% compared with {
        refund_data.loc[
            refund_data["Period"] == "Day", "Refund Rate"
        ].iloc[0]:.2f}% during the day.
    </div>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# DOWNLOAD REPORT DATA
# --------------------------------------------------

st.divider()
st.header("08 | Export Analysis")

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇ Download filtered order analysis",
    data=csv,
    file_name="zippto_night_owl_analysis.csv",
    mime="text/csv"
)

st.caption(
    "Zippto Night Owl | Executive Analytics Dashboard | "
    "Data: cleaned dataset | All times in IST"
)

