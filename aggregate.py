"""ISM2411 Lab 15 — Aggregate and Chart. Talmer Brown."""
import calendar
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parent
charts = root / "charts"
charts.mkdir(exist_ok=True)
sales = pd.read_csv(root / "data" / "clean_sales.csv", parse_dates=["order_date"])
sales["region"] = sales["region"].fillna("Unknown")
sales["month"] = sales["order_date"].dt.month
sns.set_theme(style="whitegrid")


def save_chart(fig, name):
    fig.tight_layout()
    fig.savefig(charts / name, dpi=150, bbox_inches="tight")
    plt.close(fig)


# Q1 and Exercise 5 — Which region generated the most revenue?
regional = sales.groupby("region")["revenue"].sum().sort_values(ascending=False).reset_index()
fig, ax = plt.subplots(figsize=(8, 4))
# Seaborn accepts column names directly and provides categorical tick labels.
sns.barplot(data=regional, x="region", y="revenue", color="steelblue", ax=ax)
ax.set(title="Total sales revenue by region", xlabel="Region", ylabel="Revenue ($)")
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
save_chart(fig, "q1_revenue_by_region.png")
print(f"{regional.iloc[0].region} led with ${regional.iloc[0].revenue:,.2f} in revenue.")
# South led with $575,322.98 in revenue.
# Unknown retains the 108 orders that have no recorded region.

# Q2 — When did monthly revenue peak?
monthly = sales.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(monthly.index, monthly, marker="o", color="teal")
ax.axhline(monthly.mean(), linestyle="--", color="gray", label="Monthly average")
ax.set_xticks(monthly.index, list(calendar.month_abbr)[1:])
ax.set(title="Monthly sales revenue in 2025", xlabel="Month", ylabel="Revenue ($)")
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
ax.legend()
save_chart(fig, "q2_monthly_trend.png")
peak = monthly.idxmax()
print(f"{calendar.month_name[peak]} peaked at ${monthly.max():,.2f}, "
      f"{monthly.max() / monthly.mean() - 1:.1%} above average.")

# December generated $198,798.23, 31.2% above the monthly average.

# Q3 — How large is a typical order?
orders = sales["revenue"]
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(orders, bins=20, color="steelblue", edgecolor="white")
ax.set(title="Distribution of order values", xlabel="Revenue per order ($)", ylabel="Number of orders")
save_chart(fig, "q3_order_distribution.png")
print(f"Median: ${orders.median():,.2f}. Mean: ${orders.mean():,.2f}.")
# The long right tail pulls the mean up. The median better represents a typical order.

# Q4 — Which categories generate the largest average order value?
# A sorted horizontal bar chart compares categories on one dollar scale and fits their names.
category = sales.groupby("product_category")["revenue"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(category.index, category, color="teal")
ax.set(title="Average order value by product category", xlabel="Average revenue per order ($)",
       ylabel="Product category")
save_chart(fig, "q4_custom.png")

# Exercise 6 — Which region leads on volume and which leads on value per order?
summary = sales.groupby("region").agg(total_revenue=("revenue", "sum"),
                                      order_count=("order_id", "nunique"))
summary["average_order_value"] = summary["total_revenue"] / summary["order_count"]
print(summary.round(2))
# South has the most orders (1,457). North has the highest average order value ($423.03).

# Reflection 1 — Sorted bars and dollar labels make the regional and category rankings
# easy to see. The average line helps interpret monthly revenue; adding a median
# reference line would make the typical value easier to identify on the histogram.
# Reflection 2 — South led with about $575,323. December generated about $198,798.
# The mean order was about $389 versus a median of about $143 because of the long right tail.
# Reflection 3 — The hardest part was identifying the issues related to the chart.
