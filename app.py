import streamlit as st
import pandas as pd

st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("📊 Sales Dashboard")

# Load data and clean it
df = pd.read_csv("SalesData.csv")
df.columns = df.columns.str.lower().str.strip()
df['date'] = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')
df['region'] = df['region'].str.strip().str.title()  # This fixes East, East duplicates
df['category'] = df['category'].str.strip().str.title()

# Sidebar Filters
st.sidebar.header("🔍 Filters")
category = st.sidebar.multiselect("Select Category", options=sorted(df["category"].unique()), default=sorted(df["category"].unique()))
region = st.sidebar.multiselect("Select Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique()))

df_filtered = df[df["category"].isin(category) & df["region"].isin(region)]

# KPI Metrics
st.subheader("Key Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"Rs {df_filtered['revenue'].sum():,.0f}")
col2.metric("Total Units Sold", f"{df_filtered['units_sold'].sum():,.0f}")
col3.metric("Total Orders", f"{df_filtered['order_id'].nunique():,.0f}")
col4.metric("Avg Order Value", f"Rs {df_filtered['revenue'].mean():,.0f}")

# Charts
col1, col2 = st.columns(2)
with col1:
    st.subheader("Revenue by Category")
    st.bar_chart(df_filtered.groupby("category")["revenue"].sum())

with col2:
    st.subheader("Revenue by Region")
    st.bar_chart(df_filtered.groupby("region")["revenue"].sum())

# Top 5 Products
st.subheader("🏆 Top 5 Products by Revenue")
top_products = df_filtered.groupby("product")["revenue"].sum().nlargest(5)
st.bar_chart(top_products)

# Sales Trend
st.subheader("Revenue Trend Over Time")
time_rev = df_filtered.groupby(df_filtered['date'].dt.to_period('M'))['revenue'].sum()
st.line_chart(time_rev)

# Export Button Section
st.subheader("📥 Export Data")

col1, col2 = st.columns(2)

with col1:
    # Export filtered data as CSV
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name=f"sales_report_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

with col2:
    # Export summary KPIs
    summary_data = {
        "Metric": ["Total Revenue", "Total Units Sold", "Total Orders", "Avg Order Value"],
        "Value": [
            df_filtered['revenue'].sum(),
            df_filtered['units_sold'].sum(), 
            df_filtered['order_id'].nunique(),
            df_filtered['revenue'].mean()
        ]
    }
    summary_df = pd.DataFrame(summary_data)
    summary_csv = summary_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Summary as CSV",
        data=summary_csv,
        file_name=f"sales_summary_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
# Data Table
with st.expander("See Raw Data"):
    st.dataframe(df_filtered)