import pandas as pd

orders = pd.read_csv("data/orders.csv")

print("SOURCE SYSTEM COUNTS")
print(orders["source_system"].value_counts())

print("\nTIMESTAMP SAMPLES BY SOURCE")

for source in orders["source_system"].unique():
    print(f"\n{source}:")
    print(
        orders.loc[
            orders["source_system"] == source,
            "created_at"
        ].head(5).to_string(index=False)
    )

print("\nTIMESTAMP RANGE")
print("Earliest:", orders["created_at"].min())
print("Latest:", orders["created_at"].max())