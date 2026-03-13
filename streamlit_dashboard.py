import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Tiger Foods BI Platform",
    layout="wide"
)

st.title("🐯 Tiger Foods Business Intelligence Dashboard")
st.markdown("Executive Ecommerce Analytics System")
st.markdown("---")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
# --------------------------------------------------
# LOAD DATA (DYNAMIC DATASET)
# --------------------------------------------------

uploaded_file = st.sidebar.file_uploader(
    "Upload Ecommerce Dataset",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    st.info("Please upload a dataset to start the dashboard.")
    st.stop()

df["Order Date"] = pd.to_datetime(df["Order Date"])

df["City (Billing)"] = (
    df["City (Billing)"]
    .astype(str)
    .str.strip()
    .str.title()
)

order_level = df.drop_duplicates(subset="Order Number").copy()
order_level["Order Status"] = (
    order_level["Order Status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# --------------------------------------------------
# SIDEBAR TIME FILTER
# --------------------------------------------------
st.sidebar.header("📅 Time Filter")

time_option = st.sidebar.radio(
    "Select Time Range",
    ["All Time", "Last 6 Months", "Custom Range"]
)

today = pd.to_datetime("today")

if time_option == "All Time":
    filtered_orders = order_level.copy()
    filtered_items = df.copy()

elif time_option == "Last 6 Months":
    six_months_ago = today - pd.DateOffset(months=6)
    filtered_orders = order_level[
        (order_level["Order Date"] >= six_months_ago) &
        (order_level["Order Date"] <= today)
    ]
    filtered_items = df[
        (df["Order Date"] >= six_months_ago) &
        (df["Order Date"] <= today)
    ]
else:
    start_date = st.sidebar.date_input("Start Date", df["Order Date"].min())
    end_date = st.sidebar.date_input("End Date", df["Order Date"].max())

    filtered_orders = order_level[
        (order_level["Order Date"].dt.date >= start_date) &
        (order_level["Order Date"].dt.date <= end_date)
    ]
    filtered_items = df[
        (df["Order Date"].dt.date >= start_date) &
        (df["Order Date"].dt.date <= end_date)
    ]

# --------------------------------------------------
# EXECUTIVE KPIs
# --------------------------------------------------
st.subheader("📊 Executive Overview")

total_revenue = filtered_orders["Order Total Amount"].sum()
total_orders = filtered_orders["Order Number"].nunique()
aov = filtered_orders["Order Total Amount"].mean()

completed_orders = filtered_orders[
    filtered_orders["Order Status"] == "completed"
]["Order Number"].nunique()

cancelled_orders = filtered_orders[
    filtered_orders["Order Status"] == "cancelled"
]["Order Number"].nunique()
filtered_orders["Month"] = filtered_orders["Order Date"].dt.to_period("M").astype(str)

# Create monthly dataset
monthly_data = (
    filtered_orders.groupby("Month")
    .agg(
        Revenue=("Order Total Amount", "sum"),
        Orders=("Order Number", "nunique")
    )
    .reset_index()
)

col1, col2, col3, col4 = st.columns(4)

# previous_revenue = monthly_data["Revenue"].iloc[-2] if len(monthly_data) > 1 else 0
# revenue_change = ((total_revenue - previous_revenue) / previous_revenue * 100) if previous_revenue else 0

# Sort months correctly
monthly_sorted = monthly_data.sort_values("Month")

# Remove current incomplete month (March)
complete_months = monthly_sorted[monthly_sorted["Month"] < "2026-03"]

# Safe calculation (works even if only one month exists)
if len(complete_months) >= 2:
    last_month_revenue = complete_months["Revenue"].iloc[-1]
    previous_month_revenue = complete_months["Revenue"].iloc[-2]

    revenue_change = (
        (last_month_revenue - previous_month_revenue)
        / previous_month_revenue * 100
    )
else:
    revenue_change = 0


col1.metric(
    "💰 Revenue",
    f"₹ {total_revenue:,.0f}",
    f"{revenue_change:.1f}% vs last month"
)




col2.metric("🧾 Orders", total_orders)
col3.metric("📦 AOV", f"₹ {aov:,.0f}")
col4.metric("✅ Completed", completed_orders)


# ==================================================
# 💳 CHECKOUT FUNNEL (CORRECTED VERSION)
# ==================================================
st.markdown("---")
st.header("💳 Checkout Funnel Analysis")

# Status classification
successful_orders = filtered_orders[
    filtered_orders["Order Status"] == "completed"
]["Order Number"].nunique()

in_progress_orders = filtered_orders[
    filtered_orders["Order Status"].isin(["processing", "on-hold","on hold"])
]["Order Number"].nunique()

lost_orders = filtered_orders[
    filtered_orders["Order Status"].isin(
        ["cancelled", "failed", "refunded"]
    )
]["Order Number"].nunique()

refunded_revenue = filtered_orders[
    filtered_orders["Order Status"] == "refunded"
]["Order Total Amount"].sum()



total_attempts = (
    successful_orders +
    in_progress_orders +
    lost_orders
)

# Rates
success_rate = (
    successful_orders / total_attempts * 100
    if total_attempts else 0
)

loss_rate = (
    lost_orders / total_attempts * 100
    if total_attempts else 0
)

in_progress_rate = (
    in_progress_orders / total_attempts * 100
    if total_attempts else 0
)




# leakage_pct = (
#     (cancelled_revenue + failed_revenue + refunded_revenue)
#     / total_revenue_all * 100
#     if total_revenue_all else 0
# )

# processing_pct = (
#     processing_revenue / total_revenue_all * 100
#     if total_revenue_all else 0
# )


# total_customers = customer_data.shape[0]

# repeat_rate = (
#     returning_customers / total_customers * 100
#     if total_customers else 0
# )


# if not monthly_data.empty:
#     mom_growth = monthly_data["MoM_Growth_%"].iloc[-1]
# else:
#     mom_growth = 0

completed_revenue = filtered_orders[
    filtered_orders["Order Status"] == "completed"
]["Order Total Amount"].sum()

cancelled_revenue = filtered_orders[
    filtered_orders["Order Status"] == "cancelled"
]["Order Total Amount"].sum()

failed_revenue = filtered_orders[
    filtered_orders["Order Status"] == "failed"
]["Order Total Amount"].sum()

processing_revenue = filtered_orders[
    filtered_orders["Order Status"].isin(["processing","on-hold","on hold"])
]["Order Total Amount"].sum()

total_revenue_all = (
    completed_revenue + cancelled_revenue + failed_revenue + processing_revenue + refunded_revenue
)

leakage_pct = (
    (cancelled_revenue + failed_revenue)
    / total_revenue_all * 100
    if total_revenue_all else 0
)

processing_pct = (
    processing_revenue / total_revenue_all * 100
    if total_revenue_all else 0
)

# ==================================================
# 📈 REVENUE GROWTH ANALYTICS
# ==================================================



# Create Month column


# Sort months correctly
monthly_data = monthly_data.sort_values("Month")

# Calculate Month‑over‑Month Growth
monthly_data["MoM_Growth_%"] = monthly_data["Revenue"].pct_change() * 100

# Replace NaN with 0
monthly_data["MoM_Growth_%"] = monthly_data["MoM_Growth_%"].fillna(0)

# Round values
monthly_data["MoM_Growth_%"] = monthly_data["MoM_Growth_%"].round(2)

# ==================================================
# 👥 CUSTOMER INTELLIGENCE
# ==================================================



# Create customer dataset from orders
customer_data = (
    filtered_orders.groupby(["Email (Billing)"])
    .agg(
        Orders=("Order Number", "nunique"),
        Revenue=("Order Total Amount", "sum"),
        First_Order=("Order Date", "min")
    )
    .reset_index()
)
# Total customers
total_customers = customer_data.shape[0]

# Returning customers
returning_customers = customer_data[
    customer_data["Orders"] > 1
].shape[0]

# Repeat rate
repeat_rate = (
    returning_customers / total_customers * 100
    if total_customers else 0
)



# Metrics display
col1, col2, col3, col4 = st.columns(4)

col1.metric("🛒 Checkout Attempts", total_attempts)
col2.metric("✅ Successful", successful_orders)
col3.metric("🟡 In Progress", in_progress_orders)
col4.metric("❌ Lost Orders", lost_orders)

st.markdown("### 📊 Funnel Rates")
col5, col6, col7 = st.columns(3)

col5.metric("📈 Success Rate", f"{success_rate:.1f}%")
col6.metric("⏳ In Progress %", f"{in_progress_rate:.1f}%")
col7.metric("📉 Loss Rate", f"{loss_rate:.1f}%")

# Funnel Visualization
fig = go.Figure(go.Funnel(
    y=["Checkout Attempts", "Successful", "In Progress", "Lost"],
    x=[total_attempts, successful_orders,
       in_progress_orders, lost_orders]
))

fig.update_layout(template="plotly_dark")
st.plotly_chart(fig, use_container_width=True)

# ==================================================
# 💡 BUSINESS INSIGHTS
# ==================================================

st.markdown("---")
st.header("💡 Business Insights")

# ---------------- FUNNEL INSIGHTS ----------------
st.markdown("### 🔍 Funnel Insights")

if loss_rate > 25:
    st.error(f"❌ High order loss rate detected ({loss_rate:.1f}%). Investigate cancellations & failed payments.")
elif loss_rate > 15:
    st.warning(f"⚠ Moderate order loss ({loss_rate:.1f}%). Optimization recommended.")
else:
    st.success(f"✅ Order loss under control ({loss_rate:.1f}%).")

if in_progress_rate > 10:
    st.info(f"⏳ High in-progress orders ({in_progress_rate:.1f}%). Possible fulfillment delay.")

if success_rate < 60:
    st.error(f"🚨 Success rate low ({success_rate:.1f}%). Checkout optimization required.")

# ---------------- REVENUE INSIGHTS ----------------
st.markdown("### 💰 Revenue Health Insights")

if leakage_pct > 20:
    st.error(f"🚨 Revenue leakage is high ({leakage_pct:.1f}%). Immediate operational action required.")
elif leakage_pct > 10:
    st.warning(f"⚠ Revenue leakage is moderate ({leakage_pct:.1f}%). Monitor cancellations closely.")
else:
    st.success(f"✅ Revenue efficiency is healthy ({leakage_pct:.1f}% leakage).")

if processing_pct > 5:
    st.info(f"⏳ {processing_pct:.1f}% revenue is still in processing stage. Monitor fulfillment speed.")

# ---------------- CUSTOMER INSIGHTS ----------------
st.markdown("### 👥 Customer Insights")

if repeat_rate < 20:
    st.warning(f"⚠ Low repeat rate ({repeat_rate:.1f}%). Focus on retention campaigns.")
elif repeat_rate < 35:
    st.info(f"📊 Moderate retention ({repeat_rate:.1f}%). Opportunity to improve repeat behavior.")
else:
    st.success(f"🔥 Strong customer loyalty ({repeat_rate:.1f}%).")


# ---------------- GROWTH INSIGHTS ----------------
st.markdown("### 📈 Growth Insights")

# Sort months
monthly_sorted = monthly_data.sort_values("Month")

# Remove current incomplete month (March)
complete_months = monthly_sorted[monthly_sorted["Month"] < "2026-03"]

# Get growth of last completed month
if not complete_months.empty:
    latest_growth = complete_months["MoM_Growth_%"].iloc[-1]

    # Handle "-" case
    if latest_growth == "-" or pd.isna(latest_growth):
        latest_growth = 0
else:
    latest_growth = 0


# Insight logic
if latest_growth < 0:
    st.error(f"📉 Negative MoM growth ({latest_growth:.1f}%). Investigate revenue decline.")
elif latest_growth < 5:
    st.warning(f"⚠ Slow growth ({latest_growth:.1f}%). Consider marketing push.")
else:
    st.success(f"🚀 Healthy revenue growth ({latest_growth:.1f}%).")

# --------------------------------------------------
# GEOGRAPHIC ANALYSIS (SIMPLIFIED)
# --------------------------------------------------
st.subheader("🌍 City Performance Overview")

# Aggregate city data
city_data = (
    filtered_orders.groupby("City (Billing)")
    .agg(
        Revenue=("Order Total Amount", "sum"),
        Orders=("Order Number", "nunique")
    )
    .reset_index()
)

city_data = city_data.sort_values("Revenue", ascending=False)


# ----------- TOP 10 PIE CHARTS -----------
top_10_cities = city_data.head(10)

col1, col2 = st.columns(2)

# Revenue Pie
fig_revenue_pie = px.pie(
    top_10_cities,
    names="City (Billing)",
    values="Revenue",
    title="Top 10 Cities - Revenue Distribution",
    template="plotly_dark"
)

col1.plotly_chart(fig_revenue_pie, use_container_width=True)

# Orders Pie
fig_orders_pie = px.pie(
    top_10_cities,
    names="City (Billing)",
    values="Orders",
    title="Top 10 Cities - Order Distribution",
    template="plotly_dark"
)

col2.plotly_chart(fig_orders_pie, use_container_width=True)

st.markdown("---")

# ----------- INTERACTIVE CITY LIST -----------
st.subheader("📋 City Revenue Explorer")

# Sort option
sort_option = st.selectbox(
    "Sort Revenue Order",
    ["Descending (Highest First)", "Ascending (Lowest First)"]
)

if sort_option == "Ascending (Lowest First)":
    city_sorted = city_data.sort_values("Revenue", ascending=True)
else:
    city_sorted = city_data.sort_values("Revenue", ascending=False)

# Add None + All options
city_options = ["None", "All"] + list(city_sorted["City (Billing)"].unique())

selected_city = st.selectbox(
    "Select a City to View Details",
    city_options,
    index=0  # Default = None
)

# ---------------- LOGIC ----------------

if selected_city == "None":
    # Show nothing
    st.info("Please select a city or choose 'All' to view data.")

elif selected_city == "All":

    st.markdown("### 🌍 All Cities Overview")

    for i, row in city_sorted.iterrows():
        st.markdown(
            f"**{row['City (Billing)']}** — "
            f"₹ {row['Revenue']:,.0f} "
            f"({row['Orders']} orders)"
        )

else:
    city_detail = city_sorted[
        city_sorted["City (Billing)"] == selected_city
    ]

    if not city_detail.empty:
        revenue = city_detail["Revenue"].values[0]
        orders = city_detail["Orders"].values[0]
        aov = revenue / orders if orders != 0 else 0

        st.markdown("### 📍 Selected City Details")

        col1, col2, col3 = st.columns(3)
        col1.metric("💰 Revenue", f"₹ {revenue:,.0f}")
        col2.metric("📦 Orders", orders)
        col3.metric("📊 AOV", f"₹ {aov:,.0f}")

# ==================================================
# 📦 PRODUCT INTELLIGENCE (BAR CHART VERSION)
# ==================================================
st.markdown("---")
st.header("📦 Product Intelligence")

product_data = (
    filtered_items.groupby("Item Name")
    .agg(
        Revenue=("Order Total Amount", "sum"),
        Quantity=("Quantity (- Refund)", "sum"),
        Orders=("Order Number", "nunique")
    )
    .reset_index()
)

product_data["AOV"] = product_data["Revenue"] / product_data["Orders"]
total_product_revenue = product_data["Revenue"].sum()
product_data["Contribution_%"] = (
    product_data["Revenue"] / total_product_revenue * 100
)

# ---------------- TOP 10 BY REVENUE ----------------
top_revenue = product_data.sort_values("Revenue", ascending=False).head(10)

# ---------------- TOP 10 BY QUANTITY ----------------
top_quantity = product_data.sort_values("Quantity", ascending=False).head(10)

col1, col2 = st.columns(2)

# Revenue Bar Chart
fig_revenue_bar = px.bar(
    top_revenue.sort_values("Revenue"),
    x="Revenue",
    y="Item Name",
    orientation="h",
    title="Top 10 Products by Revenue",
    text="Revenue",
    template="plotly_dark"
)

col1.plotly_chart(fig_revenue_bar, use_container_width=True)

# Quantity Bar Chart
fig_quantity_bar = px.bar(
    top_quantity.sort_values("Quantity"),
    x="Quantity",
    y="Item Name",
    orientation="h",
    title="Top 10 Products by Quantity",
    text="Quantity",
    template="plotly_dark"
)

col2.plotly_chart(fig_quantity_bar, use_container_width=True)

# ==================================================
# 👥 CUSTOMER INTELLIGENCE (UPDATED CLEAN VERSION)
# ==================================================
st.markdown("---")
st.header("👥 Customer Intelligence")

# Create customer dataset from orders
customer_data = (
    filtered_orders.groupby(["Email (Billing)"])
    .agg(
        Orders=("Order Number", "nunique"),
        Revenue=("Order Total Amount", "sum"),
        First_Order=("Order Date", "min")
    )
    .reset_index()
)

# ADD THIS LINE HERE
customer_data["Customer"] = (
    filtered_orders.groupby("Email (Billing)")["First Name (Billing)"]
    .first()
    .values
)

#  Total customers
total_customers = customer_data.shape[0]





# New vs Returning
new_customers = customer_data[
    customer_data["Orders"] == 1
].shape[0]

# Returning customers
returning_customers = customer_data[
    customer_data["Orders"] > 1
].shape[0]

# Repeat rate
repeat_rate = (
    returning_customers / total_customers * 100
    if total_customers else 0
)

col1, col2, col3 = st.columns(3)

col1.metric("🆕 New Customers", new_customers)
col2.metric("🔁 Returning Customers", returning_customers)
col3.metric("📊 Repeat Rate", f"{repeat_rate:.1f}%")

# -------- TOP 10 CUSTOMERS (CLEANED) --------

top_customers = (
    customer_data
    .sort_values("Revenue", ascending=False)
    .head(10)
    .reset_index(drop=True)
)

# Add proper ranking (1–10)
top_customers.index += 1

# Reorder columns: First Name, Revenue, Orders, First Order, Email


top_customers = top_customers[
[
"Customer",
"Email (Billing)",
"Revenue",
"Orders",
"First_Order"
]
]
# top_customers = top_customers[
#     [
#         "First Name (Billing)",
#         "Revenue",
#         "Orders",
#         "First_Order",
#         "Email (Billing)"
#     ]
# ]

st.subheader("🏆 Top 10 Customers by Revenue")
st.dataframe(top_customers, use_container_width=True)





# ==================================================
# 🔁 CUSTOMER COHORT ANALYSIS
# ==================================================

st.markdown("---")
st.header("🔁 Customer Retention Cohort")

# Create order month
filtered_orders["Order_Month"] = filtered_orders["Order Date"].dt.to_period("M")

# First purchase month per customer
cohort_data = (
    filtered_orders.groupby("Email (Billing)")["Order_Month"]
    .min()
    .reset_index()
)

cohort_data.columns = ["Email (Billing)", "Cohort_Month"]

# Merge with original data
cohort_df = filtered_orders.merge(cohort_data, on="Email (Billing)")

# Cohort index (months since first purchase)
cohort_df["Cohort_Index"] = (
    cohort_df["Order_Month"].astype(int) - cohort_df["Cohort_Month"].astype(int)
)

# Count customers
cohort_counts = (
    cohort_df.groupby(["Cohort_Month", "Cohort_Index"])["Email (Billing)"]
    .nunique()
    .reset_index()
)

# Pivot table
cohort_pivot = cohort_counts.pivot(
    index="Cohort_Month",
    columns="Cohort_Index",
    values="Email (Billing)"
)

# Retention calculation
cohort_size = cohort_pivot.iloc[:, 0]
retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100

# Clean values
retention_matrix = retention_matrix.fillna(0)

# Convert index to string for Plotly
retention_matrix.index = retention_matrix.index.astype(str)

# Plot heatmap
fig = px.imshow(
    retention_matrix,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="Blues",
    labels=dict(
        x="Months Since First Purchase",
        y="Customer Cohort",
        color="Retention %"
    )
)

st.plotly_chart(fig, use_container_width=True)



# ==================================================
# 📈 REVENUE GROWTH ANALYTICS (CLEAN VERSION)
# ==================================================
st.markdown("---")
st.header("📈 Revenue Growth Analytics")

# Create Month column
filtered_orders["Month"] = (
    filtered_orders["Order Date"]
    .dt.to_period("M")
    .astype(str)
)

# Aggregate monthly data
monthly_data = (
    filtered_orders.groupby("Month")
    .agg(
        Revenue=("Order Total Amount", "sum"),
        Orders=("Order Number", "nunique")
    )
    .reset_index()
)

# Sort month properly
monthly_data = monthly_data.sort_values("Month")

# Calculate MoM Growth %
monthly_data["MoM_Growth_%"] = (
    monthly_data["Revenue"].pct_change() * 100
)

# Replace NaN (first row) with "-"
monthly_data["MoM_Growth_%"] = monthly_data["MoM_Growth_%"].round(2)
monthly_data["MoM_Growth_%"] = monthly_data["MoM_Growth_%"].fillna("-")

# Reset index cleanly and start from 1
monthly_data = monthly_data.reset_index(drop=True)
monthly_data.index += 1

# ------------------ REVENUE TREND CHART ------------------
fig_rev = px.line(
    monthly_data,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    template="plotly_dark"
)

st.plotly_chart(fig_rev, use_container_width=True)

# ------------------ ORDERS TREND CHART ------------------
fig_orders = px.line(
    monthly_data,
    x="Month",
    y="Orders",
    markers=True,
    title="Monthly Orders Trend",
    template="plotly_dark"
)

st.plotly_chart(fig_orders, use_container_width=True)

# ------------------ MOM TABLE ------------------
st.subheader("📊 Month-on-Month Growth %")
st.dataframe(monthly_data, use_container_width=True)


# ==================================================
# 🎟 COUPON PERFORMANCE (CLEAN VERSION)
# ==================================================
st.markdown("---")
st.header("🎟 Coupon Performance")

# Clean Coupon Code (Fix case issue like new10, NEW10, New10)
filtered_items["Coupon Code"] = (
    filtered_items["Coupon Code"]
    .astype(str)
    .str.strip()
    .str.upper()
)

coupon_data = (
    filtered_items[filtered_items["Coupon Code"] != "NAN"]
    .groupby("Coupon Code")
    .agg(
        Revenue=("Order Total Amount", "sum"),
        Discount=("Discount Amount", "sum"),
        Orders=("Order Number", "nunique")
    )
    .reset_index()
)

# Calculate Discount %
coupon_data["Discount_%"] = (
    coupon_data["Discount"] / coupon_data["Revenue"] * 100
)

# Sort by Revenue
coupon_data = (
    coupon_data
    .sort_values("Revenue", ascending=False)
    .reset_index(drop=True)
)

# Add Proper Ranking
coupon_data.index += 1

st.subheader("🏆 Top Performing Coupons")
st.dataframe(coupon_data, use_container_width=True)

# ==================================================
# 💰 REVENUE QUALITY METRICS (UPDATED WITH PROCESSING)
# ==================================================
st.markdown("---")
st.header("💰 Revenue Quality Metrics")

# Revenue by Status
completed_revenue = (
    filtered_orders[filtered_orders["Order Status"] == "completed"]
    .assign(
        Net_Revenue=lambda x: x["Order Total Amount"] - x["Order Refund Amount"]
    )["Net_Revenue"]
    .sum()
)


cancelled_revenue = filtered_orders[
    filtered_orders["Order Status"].str.lower() == "cancelled"
]["Order Total Amount"].sum()

failed_revenue = filtered_orders[
    filtered_orders["Order Status"] == "failed"
]["Order Total Amount"].sum()

processing_revenue = filtered_orders[
    filtered_orders["Order Status"].isin(["processing","on-hold","on hold"])
]["Order Total Amount"].sum()

total_revenue_all = (
    completed_revenue +
    cancelled_revenue +
    failed_revenue +
    processing_revenue
)

# Percentages
operational_efficiency = (
    completed_revenue / total_revenue_all * 100
    if total_revenue_all else 0
)

leakage_pct = (
    (cancelled_revenue + failed_revenue)
    / total_revenue_all * 100
    if total_revenue_all else 0
)

processing_pct = (
    processing_revenue / total_revenue_all * 100
    if total_revenue_all else 0
)

# Display Metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("✅ Completed Revenue", f"₹ {completed_revenue:,.0f}")
col2.metric("❌ Cancelled Revenue", f"₹ {cancelled_revenue:,.0f}")
col3.metric("⚠ Failed Revenue", f"₹ {failed_revenue:,.0f}")
col4.metric("🟡 Processing Revenue", f"₹ {processing_revenue:,.0f}")

st.markdown("### 📊 Revenue Distribution")

col5, col6, col7 = st.columns(3)
col5.metric("📈 Operational Efficiency", f"{operational_efficiency:.1f}%")
col6.metric("💸 Revenue Leakage %", f"{leakage_pct:.1f}%")
col7.metric("⏳ Processing %", f"{processing_pct:.1f}%")




# ==================================================
# 👑 CUSTOMER SEGMENTATION (RFM)
# ==================================================

st.markdown("---")
st.header("👑 Customer Segmentation (RFM)")

# Reference date for recency
today = filtered_orders["Order Date"].max()

rfm = (
    filtered_orders.groupby("Email (Billing)")
    .agg(
        Recency=("Order Date", lambda x: (today - x.max()).days),
        Frequency=("Order Number", "nunique"),
        Monetary=("Order Total Amount", "sum")
    )
    .reset_index()
)

# Create RFM scores (1–5 scale)

rfm["R_score"] = pd.qcut(rfm["Recency"], 5, labels=[5,4,3,2,1])
rfm["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1,2,3,4,5])
rfm["M_score"] = pd.qcut(rfm["Monetary"], 5, labels=[1,2,3,4,5])

rfm["R_score"] = rfm["R_score"].astype(int)
rfm["F_score"] = rfm["F_score"].astype(int)
rfm["M_score"] = rfm["M_score"].astype(int)

rfm["RFM_Score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]


def segment_customer(score):

    if score >= 13:
        return "🏆 Champions"

    elif score >= 10:
        return "💰 Loyal Customers"

    elif score >= 7:
        return "🙂 Potential Loyalists"

    elif score >= 5:
        return "⚠ At Risk"

    else:
        return "😴 Lost Customers"


rfm["Segment"] = rfm["RFM_Score"].apply(segment_customer)

segment_counts = rfm["Segment"].value_counts().reset_index()
segment_counts.columns = ["Segment","Customers"]

fig = px.pie(
    segment_counts,
    names="Segment",
    values="Customers",
    title="Customer Segment Distribution",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("📊 Customer Segment Summary")

segment_summary = (
    rfm.groupby("Segment")
    .agg(
        Customers=("Email (Billing)", "count"),
        Avg_Spend=("Monetary", "mean"),
        Avg_Orders=("Frequency", "mean")
    )
    .reset_index()
)

# Format values
segment_summary["Avg_Spend"] = segment_summary["Avg_Spend"].apply(lambda x: f"₹ {x:,.2f}")
segment_summary["Avg_Orders"] = segment_summary["Avg_Orders"].round(2)

segment_summary = segment_summary.reset_index(drop=True)
segment_summary.index += 1


st.dataframe(segment_summary, use_container_width=True)

champions = segment_summary.loc[
    segment_summary["Segment"] == "🏆 Champions", "Customers"
].values

if len(champions) > 0 and champions[0] < 10:
    st.warning("⚠ Very few champion customers. Opportunity to build loyalty programs.")
else:
    st.success("🔥 Strong base of high‑value champion customers.")




# ==================================================

# 💎 CUSTOMER LIFETIME VALUE (CLV)

# ==================================================

st.markdown("---")

st.header("💎 Customer Lifetime Value")

clv_data = (

    filtered_orders.groupby("Email (Billing)")

    .agg(

        Total_Revenue=("Order Total Amount", "sum"),

        Total_Orders=("Order Number", "nunique")

    )

    .reset_index()

)

clv_data["CLV"] = clv_data["Total_Revenue"]





avg_clv = clv_data["CLV"].mean()

st.metric(

    "Average Customer Lifetime Value",

    f"₹ {avg_clv:,.2f}"

)


fig = px.histogram(
    clv_data,
    x="CLV",
    nbins=30,
    title="Customer Lifetime Value Distribution",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)


top_clv = clv_data.sort_values("CLV", ascending=False).head(10)

# Reset index so numbering starts from 1
top_clv = top_clv.reset_index(drop=True)
top_clv.index += 1

# Format CLV
top_clv["CLV"] = top_clv["CLV"].apply(lambda x: f"₹ {x:,.2f}")

# Remove ₹ symbol and commas
top_clv["CLV"] = (
    top_clv["CLV"]
    .astype(str)
    .str.replace("₹", "", regex=False)
    .str.replace(",", "", regex=False)
)

# Convert to numeric
top_clv["CLV"] = pd.to_numeric(top_clv["CLV"], errors="coerce")

# Format again as rupees
top_clv["CLV"] = top_clv["CLV"].apply(lambda x: f"₹ {x:,.2f}")

st.subheader("🏆 Top Customers by Lifetime Value")
st.dataframe(top_clv, use_container_width=True)


# ==================================================
# 📊 REVENUE OPPORTUNITY ANALYSIS
# ==================================================

st.markdown("---")
st.header("📊 Revenue Opportunity Analysis")

# 1️⃣ Recoverable revenue from lost orders
recoverable_revenue = (cancelled_revenue + failed_revenue) * 0.5

col1, col2, col3 = st.columns(3)

col1.metric(
    "💡 Potential Recoverable Revenue",
    f"₹ {recoverable_revenue:,.0f}"
)

# 2️⃣ Revenue opportunity from improving repeat customers
target_repeat_rate = 25
repeat_gap = max(0, target_repeat_rate - repeat_rate)

retention_opportunity = total_revenue * (repeat_gap / 100)

col2.metric(
    "📈 Revenue Opportunity from Retention",
    f"₹ {retention_opportunity:,.0f}"
)

# 3️⃣ Revenue stuck in processing orders
processing_opportunity = processing_revenue

col3.metric(
    "⏳ Revenue Pending in Processing",
    f"₹ {processing_opportunity:,.0f}"
)

st.info(
"""
Business Opportunity Insights:

• Reducing cancelled and failed orders could recover additional revenue.

• Increasing repeat customers to 25% could significantly boost revenue.

• Faster order fulfillment can convert processing revenue into completed revenue sooner.
"""
)


# ==================================================
# 🔮 REVENUE FORECAST (MARCH → JUNE)
# ==================================================

st.markdown("---")
st.header("🔮 Revenue Forecast (March → June)")

# Remove incomplete March data
history_df = monthly_data[monthly_data["Month"] < "2026-03"].copy()
history_df["Type"] = "Actual"

# Calculate growth rates
avg_growth = history_df["Revenue"].pct_change().mean()
avg_order_growth = history_df["Orders"].pct_change().mean()
avg_order_growth = 0 if pd.isna(avg_order_growth) else avg_order_growth

# Last known values
last_revenue = history_df["Revenue"].iloc[-1]
last_orders = history_df["Orders"].iloc[-1] if not history_df["Orders"].empty else 0

# Forecast months
future_months = ["2026-03", "2026-04", "2026-05", "2026-06"]

future_revenue = []
future_orders = []
future_growth = []

for i, month in enumerate(future_months):

    # Predict revenue
    last_revenue = last_revenue * (1 + avg_growth)
    future_revenue.append(last_revenue)

    # Predict orders
    last_orders = last_orders * (1 + avg_order_growth)
    future_orders.append(round(last_orders))

    # Calculate MoM growth
    if i == 0:
        growth = (
            (future_revenue[i] - history_df["Revenue"].iloc[-1])
            / history_df["Revenue"].iloc[-1]
        ) * 100
    else:
        growth = (
            (future_revenue[i] - future_revenue[i-1])
            / future_revenue[i-1]
        ) * 100

    future_growth.append(round(growth,2))


# Forecast dataframe
forecast_df = pd.DataFrame({
    "Month": future_months,
    "Revenue": future_revenue,
    "Orders": future_orders,
    "MoM_Growth_%": future_growth,
    "Type": "Forecast"
})

# Combine historical + forecast
combined_df = pd.concat([
    history_df[["Month","Revenue","Type"]],
    forecast_df[["Month","Revenue","Type"]]
])

# Forecast chart
fig = px.line(
    combined_df,
    x="Month",
    y="Revenue",
    color="Type",
    markers=True,
    title="Revenue Forecast (March → June)",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# TABLE (Past 3 months + Forecast)
# --------------------------------------------------

past_months = history_df.tail(3)

table_df = pd.concat([past_months, forecast_df])

# Format revenue
table_df["Revenue"] = table_df["Revenue"].apply(lambda x: f"₹ {x:,.0f}")

# Reset numbering
table_df = table_df.reset_index(drop=True)
table_df.index += 1

st.subheader("📊 Revenue Trend (Past + Predicted)")
st.dataframe(table_df, use_container_width=True)


st.markdown("---")
st.caption("Tiger Foods BI Dashboard | Built with Python, Streamlit, Plotly")
st.caption("Data Source: Ecommerce order dataset")
st.caption("Version 1.0 | Analytics + Predictive Revenue Forecasting")