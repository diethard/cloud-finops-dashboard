import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Cloud FinOps Dashboard",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ Cloud FinOps Dashboard")
st.caption("AWS cloud cost monitoring using sample billing data")

df = pd.read_csv("data/aws_costs.csv")
df["month"] = pd.to_datetime(df["month"])

st.sidebar.header("Dashboard Settings")

budget = st.sidebar.number_input(
    "Monthly budget ($)",
    min_value=100,
    value=500,
    step=50
)

months = sorted(df["month"].dt.strftime("%Y-%m").unique())
selected_month = st.sidebar.selectbox("Select month", months)

filtered = df[
    df["month"].dt.strftime("%Y-%m") == selected_month
]

total_cost = filtered["cost"].sum()
previous_cost = (
    df[df["month"].dt.strftime("%Y-%m") == months[-2]]["cost"].sum()
    if selected_month == months[-1] and len(months) > 1
    else 0
)

ec2_cost = filtered.loc[filtered["service"] == "EC2", "cost"].sum()
budget_usage = (total_cost / budget) * 100 if budget else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Monthly Cost", f"${total_cost:,.2f}")
col2.metric("Monthly Budget", f"${budget:,.2f}")
col3.metric("EC2 Cost", f"${ec2_cost:,.2f}")
col4.metric("Budget Used", f"{budget_usage:.1f}%")

st.subheader("Monthly Budget Usage")
st.progress(min(budget_usage / 100, 1.0))

if total_cost > budget:
    st.error("Your cloud spending is above the monthly budget!")
else:
    st.success("Your cloud spending is within the monthly budget.")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Monthly Cost Trend")
    monthly = df.groupby("month", as_index=False)["cost"].sum()
    fig = px.line(
        monthly,
        x="month",
        y="cost",
        markers=True,
        title="Cloud spending over time"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Cost by AWS Service")
    service_cost = filtered.groupby("service", as_index=False)["cost"].sum()
    fig = px.pie(
        service_cost,
        names="service",
        values="cost",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Service Cost Breakdown")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.subheader("Cost Optimization Recommendations")

if ec2_cost > total_cost * 0.5:
    st.warning("EC2 is a major cost contributor. Review instance sizing and utilization.")

if filtered.loc[filtered["service"] == "S3", "cost"].sum() > 30:
    st.info("Review S3 storage usage and consider lifecycle policies.")

if total_cost > budget * 0.8:
    st.warning("Cloud spending is approaching the monthly budget.")

st.caption("Demo project — values are sample data, not live AWS billing information.")
