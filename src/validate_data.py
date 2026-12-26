
import pandas as pd

df = pd.read_csv("data/cleaned_orders.csv")

print("CLEANED DATA VALIDATION")
print("-----------------------")

print("Total rows:", len(df))

print(
    "Duplicate rows:",
    df.duplicated().sum()
)

print(
    "Test orders remaining:",
    df["is_test"].sum()
)

print(
    "Missing timestamps:",
    df["created_at_ist"].isna().sum()
)

print(
    "Negative GMV refund rows:",
    (df["gmv"] < 0).sum()
)

print("\nCity names:")
print(df["city"].value_counts())

print("\nStatus counts:")
print(df["status"].value_counts())

print("\nTimestamp samples:")
print(df[["created_at", "created_at_ist"]].head())

print("\nValidation completed!")
