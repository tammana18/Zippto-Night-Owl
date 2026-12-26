
import pandas as pd

raw = pd.read_csv("data/orders.csv")

sample_ids = [
    "O0284371",
    "O0032111",
    "O0162446-R"
]

for order_id in sample_ids:
    print("\n" + "=" * 60)
    print("ORDER ID:", order_id)
    print("=" * 60)

    records = raw[raw["order_id"] == order_id]

    if records.empty:
        print("No matching raw records")
    else:
        print(records.to_string(index=False))

print("\nRAW DATA DUPLICATE SUMMARY")
print("--------------------------")
print("Exact duplicate rows:", raw.duplicated().sum())
print("Total raw rows:", len(raw))
