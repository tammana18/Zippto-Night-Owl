
import pandas as pd

# Load raw orders
df = pd.read_csv("data/orders.csv")

print("STATUS SUMMARY")
print(df["status"].value_counts())

print("\nREFUND RECORDS")
refunds = df[df["status"] == "REFUNDED"]

print("Total refund rows:", len(refunds))
print("Refund GMV total:", refunds["gmv"].sum())

print("\nSAMPLE REFUND RECORDS")
print(refunds[
    ["order_id", "customer_id", "gmv", "discount", "delivery_fee", "status"]
].head(10).to_string(index=False))

print("\nDUPLICATE ORDER IDs")
print("Repeated order IDs:", df["order_id"].duplicated().sum())

print("\nNEGATIVE GMV RECORDS")
print("Negative GMV rows:", (df["gmv"] < 0).sum())
