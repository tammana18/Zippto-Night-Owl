
import pandas as pd

df = pd.read_csv("data/cleaned_orders.csv")

# Convert timestamp to IST
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Only delivered orders
df = df[df["status"] == "DELIVERED"].copy()

# Classify Night and Day
hour = df["created_at_ist"].dt.hour
df["period"] = hour.apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# Calculate on-time deliveries
df["on_time"] = (
    df["delivered_minutes"] <= df["promised_minutes"]
)

# Calculate on-time percentage
result = df.groupby("period").agg(
    total_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
)

result["on_time_percentage"] = (
    result["on_time_orders"] / result["total_orders"] * 100
)

print("DELIVERY PERFORMANCE")
print("--------------------")
print(result.round(2))
