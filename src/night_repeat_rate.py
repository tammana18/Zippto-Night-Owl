
import pandas as pd

orders = pd.read_csv("data/cleaned_orders.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Delivered orders since launch
orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= launch_date)
].copy()

# Night orders: 00:00 to 03:59
night_orders = orders[
    orders["created_at_ist"].dt.hour.between(0, 3)
]

# Count night orders per customer
customer_orders = night_orders.groupby(
    "customer_id"
)["order_id"].nunique()

total_night_customers = len(customer_orders)

repeat_customers = (customer_orders >= 2).sum()

repeat_rate = (
    repeat_customers / total_night_customers * 100
    if total_night_customers else 0
)

print("\nNIGHT CUSTOMER REPEAT ANALYSIS")
print("--------------------------------")
print("Customers with at least one night order:", total_night_customers)
print("Customers with 2 or more night orders:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")
