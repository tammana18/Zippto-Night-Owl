
import pandas as pd

# Load cleaned data
df = pd.read_csv("data/cleaned_orders.csv")

# Convert timestamps
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Filter delivered orders
delivered = df[df["status"] == "DELIVERED"].copy()

# Night orders: 12 AM to 4 AM
delivered["hour"] = delivered["created_at_ist"].dt.hour
delivered["period"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

print("BUSINESS METRICS")
print("----------------")

print("Total delivered orders:", len(delivered))

print("\nNight vs Day Orders:")
print(delivered["period"].value_counts())

print("\nNight vs Day GMV:")
print(delivered.groupby("period")["gmv"].sum())

print("\nNight vs Day AOV:")
print(delivered.groupby("period")["gmv"].mean())
