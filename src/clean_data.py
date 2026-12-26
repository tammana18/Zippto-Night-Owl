
import pandas as pd
from pathlib import Path

# 1. Load raw data
df = pd.read_csv("data/orders.csv")
raw_rows = len(df)

# 2. Standardize city names FIRST
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city"] = (
    df["city"].str.strip().str.lower().map(city_mapping)
)

# 3. Remove duplicates AFTER city standardization
df = df.drop_duplicates().copy()
duplicates_removed = raw_rows - len(df)

# 4. Remove test orders
test_orders_removed = int(df["is_test"].sum())
df = df[df["is_test"] == False].copy()

# 5. Convert timestamps to UTC
app_mask = df["source_system"] == "app"
legacy_mask = df["source_system"] == "legacy_pos"

app_utc = (
    pd.to_datetime(df.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

legacy_utc = pd.to_datetime(
    df.loc[legacy_mask, "created_at"],
    utc=True,
    errors="coerce"
)

df["created_at_utc"] = pd.Series(
    pd.NaT, index=df.index, dtype="datetime64[ns, UTC]"
)

df.loc[app_mask, "created_at_utc"] = app_utc
df.loc[legacy_mask, "created_at_utc"] = legacy_utc

# 6. Convert UTC to IST
df["created_at_ist"] = (
    df["created_at_utc"].dt.tz_convert("Asia/Kolkata")
)

# 7. Save cleaned data
output_file = Path("data/cleaned_orders.csv")
df.to_csv(output_file, index=False)

# 8. Summary
print("DATA CLEANING COMPLETED")
print("-----------------------")
print("Raw rows:", raw_rows)
print("Duplicates removed:", duplicates_removed)
print("Test orders removed:", test_orders_removed)
print("Cleaned rows:", len(df))
print("Remaining duplicate rows:", df.duplicated().sum())
print("Missing IST timestamps:", df["created_at_ist"].isna().sum())

print("\nCity counts:")
print(df["city"].value_counts(dropna=False))

print("\nStatus counts:")
print(df["status"].value_counts())

print("\nSaved:", output_file)
