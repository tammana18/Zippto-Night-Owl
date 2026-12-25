
import pandas as pd

orders = pd.read_csv("data/cleaned_orders.csv")
assignment = pd.read_csv("data/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

assignment = assignment[
    assignment["assigned_at"] >= launch.tz_localize(None)
].drop_duplicates(subset="customer_id")

night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= launch) &
    (orders["created_at_ist"].dt.hour.between(0, 3))
]

counts = night.groupby("customer_id").size().rename("night_orders")

result = assignment.merge(
    counts, on="customer_id", how="left"
)

result["night_orders"] = result["night_orders"].fillna(0)

summary = result.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    users_with_night_orders=("night_orders", lambda x: (x > 0).sum()),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean")
).reset_index()

summary["night_order_conversion_pct"] = (
    summary["users_with_night_orders"] /
    summary["assigned_users"] * 100
)

print("\nEXPERIMENT ANALYSIS")
print("-------------------")
print(summary.to_string(index=False))

values = summary.set_index("experiment_group")[
    "avg_night_orders_per_user"
]

if "free_delivery" in values.index and "control" in values.index:
    control = values["control"]
    treatment = values["free_delivery"]

    lift = (treatment / control - 1) * 100 if control else float("nan")

    print("\nFREE DELIVERY LIFT")
    print("Control:", round(control, 4))
    print("Free delivery:", round(treatment, 4))
    print("Lift:", round(lift, 2), "%")
