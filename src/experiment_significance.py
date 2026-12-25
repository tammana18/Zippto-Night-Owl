
import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/cleaned_orders.csv")
assignment = pd.read_csv("data/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

assignment = assignment[
    assignment["assigned_at"] >= launch.tz_localize(None)
].drop_duplicates(subset="customer_id")

night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= launch) &
    (orders["created_at_ist"].dt.hour.between(0, 3))
]

counts = night.groupby("customer_id").size().rename("night_orders")

result = assignment.merge(
    counts, on="customer_id", how="left"
)

result["night_orders"] = result["night_orders"].fillna(0)

control = result[
    result["experiment_group"] == "control"
]

treatment = result[
    result["experiment_group"] == "free_delivery"
]

# 1. Welch's t-test: orders per assigned user
c = control["night_orders"].to_numpy()
t = treatment["night_orders"].to_numpy()

test = stats.ttest_ind(t, c, equal_var=False)

mean_diff = t.mean() - c.mean()

se = np.sqrt(
    t.var(ddof=1) / len(t) +
    c.var(ddof=1) / len(c)
)

df_num = (
    t.var(ddof=1) / len(t) +
    c.var(ddof=1) / len(c)
) ** 2

df_den = (
    (t.var(ddof=1) / len(t)) ** 2 / (len(t) - 1) +
    (c.var(ddof=1) / len(c)) ** 2 / (len(c) - 1)
)

degrees_freedom = df_num / df_den
critical = stats.t.ppf(0.975, degrees_freedom)

ci_low = mean_diff - critical * se
ci_high = mean_diff + critical * se

# 2. Conversion rate comparison
c_success = (c > 0).sum()
t_success = (t > 0).sum()

c_n = len(c)
t_n = len(t)

p_c = c_success / c_n
p_t = t_success / t_n

pooled = (c_success + t_success) / (c_n + t_n)

se_pool = np.sqrt(
    pooled * (1 - pooled) * (1 / c_n + 1 / t_n)
)

z_score = (p_t - p_c) / se_pool
p_value_conversion = 2 * stats.norm.sf(abs(z_score))

se_diff = np.sqrt(
    p_t * (1 - p_t) / t_n +
    p_c * (1 - p_c) / c_n
)

conversion_low = (p_t - p_c) - 1.96 * se_diff
conversion_high = (p_t - p_c) + 1.96 * se_diff

print("\nEXPERIMENT SIGNIFICANCE TEST")
print("----------------------------")

print("\nNIGHT ORDERS PER ASSIGNED USER")
print("Mean difference:", round(mean_diff, 4))
print("95% CI:", round(ci_low, 4), "to", round(ci_high, 4))
print("Welch t-test p-value:", f"{test.pvalue:.6f}")

print("\nNIGHT ORDER CONVERSION")
print("Control:", round(p_c * 100, 2), "%")
print("Free delivery:", round(p_t * 100, 2), "%")
print("Difference:", round((p_t - p_c) * 100, 3), "percentage points")
print(
    "95% CI:",
    round(conversion_low * 100, 3),
    "to",
    round(conversion_high * 100, 3),
    "percentage points"
)
print("Conversion p-value:", f"{p_value_conversion:.6f}")

print("\nINTERPRETATION")
if test.pvalue < 0.05:
    print("Order frequency difference is statistically significant.")
else:
    print("Order frequency difference is NOT statistically significant.")

if p_value_conversion < 0.05:
    print("Conversion difference is statistically significant.")
else:
    print("Conversion difference is NOT statistically significant.")
