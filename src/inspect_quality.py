
import pandas as pd

df = pd.read_csv("data/orders.csv")

# Exact duplicate rows
print("Exact duplicate rows:", df.duplicated().sum())

# Test orders
print("Test orders:", df["is_test"].sum())

# Duplicate rows that are also test orders
print(
    "Exact duplicates among test orders:",
    df[df["is_test"]].duplicated().sum()
)

# Refund linkage
refunds = df[df["status"] == "REFUNDED"].copy()
refunds["original_order_id"] = refunds["order_id"].str.replace(
    "-R", "", regex=False
)

order_ids = set(df.loc[df["status"] != "REFUNDED", "order_id"])

print(
    "Refunds linked to existing orders:",
    refunds["original_order_id"].isin(order_ids).sum()
)

print(
    "Refunds without matching orders:",
    (~refunds["original_order_id"].isin(order_ids)).sum()
)

# Source system counts
print("\nSource system counts:")
print(df["source_system"].value_counts())
