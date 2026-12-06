"""
ISM2411 Capstone — [Shipments] Analysis
Author: [Jackson Crowder]
Date:   [12/6/2026]

Business Questions:
  1. [Which month had the highest shipment volume, and how higher is that specific peak month compared to the monthly average?]
  2. [Which warehouse had the highest late and on-time delivery rates for each month?]
  3. [How are freight costs distributed for shipments, and should the mean or median be used to represent the shipment?]

AI Disclosure: [With the help of the provided skeleton, I utilized ChatGPT to help me understand the specific calculations for my business questions to make sure
the syntax for my coding on the graphs was correct and help me understand and fix any errors. More specifically, For business question 2
I was unsure if a multi-bar graph was more efficient than another line graph, so I used ChatGPT to aid me in the changes in code I needed to make
as I only knew how to make a singular bar graph for one specifc warehouse not multiple.]
"""


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────

df = pd.read_csv("data/capstone_shipments.csv")
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# ── 2. CLEAN ──────────────────────────────────────────────────

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential information
# Shipments need a date or ID to be valid.
df = df.dropna(subset=["shipment_id", "ship_date"])

# Convert shipment dates to datetime for easy filtering/analysis.
df["ship_date"] = pd.to_datetime(df["ship_date"], errors="coerce")

df = df.dropna(subset=["ship_date"])

# Remove currency symbols from order value
df["order_value"] = df["order_value"].str.replace("$", "", regex=False)
df["order_value"] = df["order_value"].str.replace(",", "", regex=False)
df["order_value"] = df["order_value"].astype(float)

# Remove currency symbols from freight cost
df["freight_cost"] = df["freight_cost"].str.replace("$", "", regex=False)
df["freight_cost"] = df["freight_cost"].str.replace(",", "", regex=False)
df["freight_cost"] = df["freight_cost"].astype(float)

# Exclude negative costs for shipments and orders.
df = df[df["freight_cost"] >= 0]
df = df[df["order_value"] > 0]

print(df.describe())

# Remove placeholders and zero-unit shipments
df = df[df["units"] != 9999]
df = df[df["units"] > 0]

# Label missing warehouses to retain usable shipments
df["warehouse"] = df["warehouse"].fillna("Unknown")

# Standardize carrier names
df["carrier"] = df["carrier"].str.strip().str.title()
df["carrier"] = df["carrier"].str.replace("  ", " ", regex=False)

# Correct carrier spelling errors
df["carrier"] = df["carrier"].replace({"Costal Express": "Coastal Express"})

# Standardize product categories
df["product_category"] = df["product_category"].str.strip().str.title()

# Remove duplicate shipments
df = df.drop_duplicates()

print("Clean shape:", df.shape)
print(df.isnull().sum())

# ── 3. DERIVED COLUMNS ────────────────────────────────────────

df["freight_pct"] = (df["freight_cost"] / df["order_value"] * 100).round(2)

df["delay_days"] = df["actual_days"] - df["promised_days"]

df["month"] = df["ship_date"].dt.month

df["quarter"] = df["ship_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nOrder value by warehouse:")

print(df.groupby("warehouse")["order_value"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────

# Which month had the highest shipment volume, and how higher is that specific peak month compared to the monthly average?

monthly = df.groupby("month")["shipment_id"].count().reset_index()

print(monthly)

peak = monthly["shipment_id"].max()
average = monthly["shipment_id"].mean()

percent_above = ((peak - average) / average) * 100

print("Peak shipments:", peak)
print("Monthly average:", round(average, 2))
print("Percent above average:", round(percent_above, 2))

plt.figure(figsize=(10, 5))
plt.plot(monthly["month"], monthly["shipment_id"], marker="o", color="#0096C7")
plt.title("Monthly Shipment Volume")
plt.xlabel("Month")
plt.ylabel("Number of Shipments")
plt.xticks(range(1, 13))
plt.tight_layout()
plt.savefig("charts/q1_monthly_shipments.png", dpi=150)
plt.show()

# Finding= December had the highest shipment volume
# with 551 shipments, and the monthly average is 378.08 which was 45.74% above average.


# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────

# Which warehouse had the highest late and on-time delivery rates for each month?

delivery = df[df["warehouse"] != "Unknown"]
delivery = delivery.dropna(subset=["actual_days", "promised_days"])

# Identified late and on time shipments.  -->  1 = late, 0 = on time/early. As well as late delivery rate calculation for graph.
delivery["late"] = (delivery["actual_days"] > delivery["promised_days"]).astype(int)

performance = delivery.groupby(["month", "warehouse"])["late"].mean().reset_index()
performance["late_rate"] = performance["late"] * 100
performance["on_time_rate"] = 100 - performance["late_rate"]

print(performance.sort_values(["month", "late_rate"], ascending=[True, False]).round(2))

tampa = performance[performance["warehouse"] == "Tampa"]
atlanta = performance[performance["warehouse"] == "Atlanta"]
dallas = performance[performance["warehouse"] == "Dallas"]
charlotte = performance[performance["warehouse"] == "Charlotte"]

plt.figure(figsize=(14, 6))

plt.bar(tampa["month"] - 0.3, tampa["late_rate"], width=0.2, label="Tampa")
plt.bar(atlanta["month"] - 0.1, atlanta["late_rate"], width=0.2, label="Atlanta")
plt.bar(dallas["month"] + 0.1, dallas["late_rate"], width=0.2, label="Dallas")
plt.bar(charlotte["month"] + 0.3, charlotte["late_rate"], width=0.2, label="Charlotte")

plt.title("Monthly Late Delivery Rate by Warehouse")
plt.xlabel("Month")
plt.ylabel("Late Delivery Rate (%)")
plt.xticks(range(1, 13))
plt.legend()
plt.tight_layout()
plt.savefig("charts/q2_warehouse_delivery.png", dpi=150)
plt.show()

# Findings= Dallas has the highest late delivery rate shwoing the worst performance. While
# Atlanta and Tampa on average have the best performance with the lowest late delivery rates.
# Also, in October all warehouses demonstrtaes overall strong perfomance as they were relatively on time for that month.
# Whilst in November and December the delivery times skyrocketed to their worst.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────

# How are freight costs distributed for shipments, and should the mean or median be used to represent the shipment?

mean = df["freight_cost"].mean()
median = df["freight_cost"].median()

print("Mean freight cost:", round(mean, 2))
print("Median freight cost:", round(median, 2))

percent_difference = ((mean - median) / median) * 100

print("Percent difference:", round(percent_difference, 2))

# Used seaborn***

plt.figure(figsize=(10, 5))
sns.histplot(data=df, x="freight_cost", bins=20, color="#34d399")
plt.title("Distribution of Freight Costs")
plt.xlabel("Freight Cost ($)")
plt.ylabel("Number of Shipments")
plt.tight_layout()
plt.savefig("charts/q3_freight_distribution.png", dpi=150)
plt.show()

# Finding= Freight costs are right-skewed when distrubuted.
# The median is $55.02 and the mean is $66.23, which means that the median is a better representation
# because it is less affected by the higher freight costs.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────

df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")