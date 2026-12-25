
import pandas as pd

df = pd.read_csv("data/cleaned_orders.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

df = df[df["created_at_ist"] >= launch].copy()

# Delivered original orders
delivered = df[df["status"] == "DELIVERED"].copy()

delivered["is_night"] = (
    delivered["created_at_ist"].dt.hour.between(0, 3)
)

# One night/day classification per original order ID
original_map = (
    delivered.groupby("order_id")["is_night"].first()
)

# Refund records
refunds = df[df["status"] == "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    "-R", "", regex=False
)

refunds["original_is_night"] = refunds["original_order_id"].map(
    original_map
)

refunds = refunds.dropna(subset=["original_is_night"])

print("\nREFUND RATE ANALYSIS")
print("--------------------")

for label, flag in [("Night", True), ("Day", False)]:

    base = delivered[delivered["is_night"] == flag]
    refund = refunds[refunds["original_is_night"] == flag]

    gmv = base["gmv"].sum()
    refunded_gmv = abs(refund["gmv"].sum())

    refund_rate = (
        refunded_gmv / gmv * 100 if gmv else 0
    )

    print("\n", label)
    print("Delivered orders:", len(base))
    print("GMV: ₹", round(gmv, 2))
    print("Refunded GMV: ₹", round(refunded_gmv, 2))
    print("Refund rate:", round(refund_rate, 2), "%")
