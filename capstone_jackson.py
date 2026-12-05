"""
ISM2411 Capstone — [Shipments] Analysis
Author: [Jackson Crowder]
Date:   [12/6/2026]

Business Questions:
  1. [Your question 1]
  2. [Your question 2]
  3. [Your question 3]

AI Disclosure: [What, if anything, you used AI for]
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




# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────




# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
