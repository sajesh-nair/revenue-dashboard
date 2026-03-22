import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(layout="wide")
st.title("📊 Revenue Intelligence Dashboard")

# -------------------------------
# Sample Data with GTM Revenue Weights
# -------------------------------
np.random.seed(42)

gtm_list = [
    "Strategic", "Regional", "B2C", "Manufacturing",
    "International", "Higher Education", "Vocational Education"
]

# Revenue weights (sum = 1)
gtm_weights = [0.58, 0.18, 0.02, 0.07, 0.06, 0.05, 0.04]

zone_list = ["East", "West", "North 1", "North 2", "South"]
product_list = ["Assessment", "Learning", "Marking", "Manufacturing", "Campus"]
customer_list = [
    "ABC Corp", "XYZ Ltd", "Global Edu", "Tech Solutions",
    "Bright Future", "Skill Hub", "EduWorld"
]

dates = pd.date_range(start="2021-01-01", end="2025-12-31", freq="D")

data = pd.DataFrame({
    "Date": np.random.choice(dates, 500),
    "GTM": np.random.choice(gtm_list, 500, p=gtm_weights),  # Weighted GTM
    "Zone": np.random.choice(zone_list, 500),
    "Product": np.random.choice(product_list, 500),
    "Customer": np.random.choice(customer_list, 500),
    "Revenue": np.random.randint(5000, 100000, 500)
})

# -------------------------------
# Year
# -------------------------------
data["Year"] = data["Date"].dt.year

# -------------------------------
# Sidebar Filters
# -------------------------------
st.sidebar.header("🔎 Filters")

zone_filter = st.sidebar.selectbox("Zone", ["All"] + sorted(data["Zone"].unique()))
gtm_filter = st.sidebar.selectbox("GTM", ["All"] + sorted(data["GTM"].unique()))
product_filter = st.sidebar.selectbox("Product", ["All"] + sorted(data["Product"].unique()))
year_filter = st.sidebar.selectbox("Year", ["All", 2021, 2022, 2023, 2024, 2025])

# -------------------------------
# Apply Filters
# -------------------------------
filtered_df = data.copy()

if zone_filter != "All":
    filtered_df = filtered_df[filtered_df["Zone"] == zone_filter]

if gtm_filter != "All":
    filtered_df = filtered_df[filtered_df["GTM"] == gtm_filter]

if product_filter != "All":
    filtered_df = filtered_df[filtered_df["Product"] == product_filter]

if year_filter != "All":
    filtered_df = filtered_df[filtered_df["Year"] == year_filter]

# -------------------------------
# GTM-wise Revenue
# -------------------------------
st.write("### GTM-wise Revenue")

if len(filtered_df) > 0:
    gtm_year_pivot = pd.pivot_table(
        filtered_df,
        index="GTM",
        columns="Year",
        values="Revenue",
        aggfunc="sum",
        fill_value=0
    )

    gtm_year_flat = gtm_year_pivot.reset_index()
    gtm_year_flat["Total"] = gtm_year_flat.iloc[:, 1:].sum(axis=1)  # Total row
    gtm_year_flat = gtm_year_flat.sort_values(by="Total", ascending=False)

    # Add total row (column totals)
    total_row = pd.DataFrame(gtm_year_flat.iloc[:, 1:].sum()).T
    total_row.insert(0, "GTM", "Total")
    gtm_year_display = pd.concat([gtm_year_flat, total_row], ignore_index=True)

    st.write(gtm_year_display)

# -------------------------------
# Zone-wise Revenue (only for Regional GTM)
# -------------------------------
st.write("### Zone-wise Revenue for Regional GTM")

regional_df = filtered_df[filtered_df["GTM"] == "Regional"]

if len(regional_df) > 0:
    zone_year_pivot = pd.pivot_table(
        regional_df,
        index="Zone",
        columns="Year",
        values="Revenue",
        aggfunc="sum",
        fill_value=0
    )

    zone_year_flat = zone_year_pivot.reset_index()
    zone_year_flat["Total"] = zone_year_flat.iloc[:, 1:].sum(axis=1)  # Total per row

    # Total row (sum per year + grand total)
    total_zone_row = pd.DataFrame(zone_year_flat.iloc[:, 1:].sum()).T
    total_zone_row.insert(0, "Zone", "Total")
    zone_year_display = pd.concat([zone_year_flat, total_zone_row], ignore_index=True)

    st.write(zone_year_display)
else:
    st.info("No Zone data available for the selected filters.")

# -------------------------------
# Customer-wise Revenue (2021-2025)
# -------------------------------
st.write("### Customer Revenue per Year")

if len(filtered_df) > 0:
    customer_year_pivot = pd.pivot_table(
        filtered_df,
        index="Customer",
        columns="Year",
        values="Revenue",
        aggfunc="sum",
        fill_value=0
    )

    customer_year_flat = customer_year_pivot.reset_index()
    customer_year_flat["Total"] = customer_year_flat.iloc[:, 1:].sum(axis=1)  # Row total

    # Total row (column totals)
    total_customer_row = pd.DataFrame(customer_year_flat.iloc[:, 1:].sum()).T
    total_customer_row.insert(0, "Customer", "Total")
    customer_year_display = pd.concat([customer_year_flat, total_customer_row], ignore_index=True)

    st.write(customer_year_display)
else:
    st.warning("No data available for selected filters")
