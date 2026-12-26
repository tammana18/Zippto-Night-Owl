
import pandas as pd
import json

orders = pd.read_csv("data/cleaned_orders.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")

with open("data/cost_sheet.json", "r") as f:
    costs = json.load(f)

# Convert timestamps to IST
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Delivered orders since launch
orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= launch_date)
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["is_night"] = orders["hour"].between(0, 3)

# Revenue
orders["net_revenue"] = (
    (orders["gmv"] - orders["discount"])
    * costs["gross_margin_on_goods"]
    + orders["delivery_fee"]
)

# Rider and packaging costs
orders = orders.merge(
    rider_costs,
    on="hour",
    how="left",
    validate="many_to_one"
)

orders["variable_cost"] = (
    orders["rider_cost_per_order"]
    + costs["packaging_cost_per_order"]
)

orders["cm_before_store_cost"] = (
    orders["net_revenue"] - orders["variable_cost"]
)

# Calendar nights from launch through last data date
last_date = orders["created_at_ist"].max().normalize()
number_of_nights = (
    (last_date.date() - launch_date.date()).days + 1
)

night_stores = stores[stores["night_enabled"] == True]
store_cost = costs["night_store_cost_per_store_per_night_inr"]

total_fixed_cost = len(night_stores) * number_of_nights * store_cost

night = orders[orders["is_night"]]
day = orders[~orders["is_night"]]

night_cm = (
    night["cm_before_store_cost"].sum() - total_fixed_cost
) / len(night) if len(night) else 0

day_cm = (
    day["cm_before_store_cost"].mean()
    if len(day) else 0
)

print("\nCONTRIBUTION MARGIN")
print("-------------------")
print("Launch date:", launch_date.date())
print("Last data date:", last_date.date())
print("Calendar nights:", number_of_nights)
print("Night-enabled stores:", len(night_stores))
print("Total night store cost: ₹", round(total_fixed_cost, 2))
print("Night orders:", len(night))
print("Day orders:", len(day))
print("Night CM per order: ₹", round(night_cm, 2))
print("Day CM per order: ₹", round(day_cm, 2))

# City-wise night CM
results = []

for city, group in night.groupby("city"):
    city_stores = night_stores[night_stores["city"] == city]
    fixed_cost = len(city_stores) * number_of_nights * store_cost

    cm = (
        group["cm_before_store_cost"].sum() - fixed_cost
    ) / len(group)

    results.append({
        "city": city,
        "night_orders": len(group),
        "night_cm_per_order": round(cm, 2)
    })

city_results = pd.DataFrame(results).sort_values(
    "night_cm_per_order"
)

print("\nCITY-WISE NIGHT CM")
print(city_results.to_string(index=False))

if not city_results.empty:
    print("\nMOST NEGATIVE CITY:")
    print(city_results.iloc[0]["city"])