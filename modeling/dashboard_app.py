"""
dashboard_app.py
Streamlit dashboard for Sales Vision 360
Visualizes forecasting & segmentation outputs
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Sales Vision 360 Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Vision 360 Dashboard")
st.markdown("""
This interactive dashboard visualizes your **Sales Forecasting** and **Customer Segmentation** results  
generated from the machine learning pipelines.
---
""")

OUT_DIR = "outputs"

# Utility
def load_csv(path):
    return pd.read_csv(path) if os.path.exists(path) else None

# =====================================================
# SIDEBAR NAVIGATION
# =====================================================
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to section:", [
    "🏠 Overview",
    "📈 Sales Forecasting",
    "👥 Customer Segmentation",
    "💡 Insights & Reports"
])

# =====================================================
# 1️⃣ OVERVIEW PAGE
# =====================================================
if page == "🏠 Overview":
    st.header("Project Summary")

    perf_path = os.path.join(OUT_DIR, "performance_summary.csv")
    perf_df = load_csv(perf_path)

    if perf_df is not None:
        st.success("✅ Performance Summary Loaded Successfully")
        st.dataframe(perf_df)

        st.subheader("📌 Key Metrics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Forecast MAPE (Test)", f"{perf_df['test_MAPE'].iloc[0]:.2f}%")
        with col2:
            st.metric("Forecast RMSE", f"{perf_df['test_RMSE'].iloc[0]:,.0f}")
        with col3:
            st.metric("Clusters Formed", int(perf_df['clusters'].dropna().iloc[-1]))
        with col4:
            st.metric("Silhouette Score", f"{perf_df['silhouette'].dropna().iloc[-1]:.3f}")
    else:
        st.error("Performance summary not found. Run your pipelines first.")

# =====================================================
# 2️⃣ SALES FORECASTING PAGE
# =====================================================
elif page == "📈 Sales Forecasting":
    st.header("📈 Sales Forecasting Results")
    path = os.path.join(OUT_DIR, "forecast_results.csv")
    forecast = load_csv(path)

    if forecast is not None:
        forecast["Date"] = pd.to_datetime(forecast.index, errors="coerce")
        forecast.reset_index(drop=True, inplace=True)

        st.subheader("Revenue Forecast Visualization")
        fig = px.line(
            forecast,
            x=forecast.index,
            y=["daily_revenue", "predicted"],
            labels={"value": "Revenue", "index": "Date"},
            title="Actual vs Predicted Daily Revenue",
            color_discrete_map={"daily_revenue": "steelblue", "predicted": "orange"}
        )
        st.plotly_chart(fig, use_container_width=True)

        # Residuals
        st.subheader("Residual Distribution")
        fig2 = px.histogram(
            forecast,
            x="residual",
            nbins=30,
            title="Residual (Actual - Predicted) Distribution",
            color_discrete_sequence=["#636EFA"]
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.download_button(
            "⬇️ Download Forecast Results CSV",
            forecast.to_csv(index=False).encode("utf-8"),
            "forecast_results.csv",
            "text/csv"
        )
    else:
        st.warning("No forecast results found. Run the forecasting pipeline first.")

# =====================================================
# 3️⃣ CUSTOMER SEGMENTATION PAGE
# =====================================================
elif page == "👥 Customer Segmentation":
    st.header("👥 Customer Segmentation Results")

    cust_path = os.path.join(OUT_DIR, "customer_segments.csv")
    prof_path = os.path.join(OUT_DIR, "segments_profile.csv")
    cust = load_csv(cust_path)
    prof = load_csv(prof_path)

    if cust is not None and prof is not None:
        st.subheader("Cluster Summary")
        st.dataframe(prof)

        # Cluster count bar chart
        st.subheader("Cluster Size Distribution")
        cluster_counts = cust["segment_name"].value_counts().reset_index()
        cluster_counts.columns = ["Segment", "Count"]
        fig = px.bar(cluster_counts, x="Segment", y="Count", color="Segment",
                     title="Number of Customers per Segment")
        st.plotly_chart(fig, use_container_width=True)

        # Pie chart
        st.subheader("Customer Composition by Segment")
        fig2 = px.pie(cluster_counts, names="Segment", values="Count",
                      title="Customer Percentage by Segment")
        st.plotly_chart(fig2, use_container_width=True)

        # Scatter plot
        st.subheader("Recency vs Monetary (colored by Segment)")
        fig3 = px.scatter(
            cust, x="recency_days", y="monetary",
            color="segment_name", hover_data=["frequency", "avg_order_value"],
            title="Recency vs Monetary by Segment"
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.download_button(
            "⬇️ Download Segmentation CSV",
            cust.to_csv(index=False).encode("utf-8"),
            "customer_segments.csv",
            "text/csv"
        )
    else:
        st.warning("Segmentation files not found. Run the segmentation pipeline first.")

# =====================================================
# 4️⃣ INSIGHTS & REPORTS PAGE
# =====================================================
elif page == "💡 Insights & Reports":
    st.header("💡 Business Insights & Reports")

    st.markdown("""
    **Key Insights:**
    - 🧮 Forecasting MAPE below 4% → Model predicts revenue with near-precision.
    - 👥 Segmentation formed 5 clusters → “High-Value”, “Frequent”, “Regular”, “Dormant”.
    - 🪜 Silhouette Score ~0.18 → Moderate but realistic separation (common in behavioral data).
    - 💼 Ideal use-cases:
        - Demand planning
        - Customer retention prioritization
        - Personalized campaign targeting
    """)

    col1, col2 = st.columns(2)
    with col1:
        if os.path.exists(os.path.join(OUT_DIR, "forecast_plot.png")):
            st.image(os.path.join(OUT_DIR, "forecast_plot.png"), caption="Forecast Plot")
    with col2:
        if os.path.exists(os.path.join(OUT_DIR, "segmentation_plot.png")):
            st.image(os.path.join(OUT_DIR, "segmentation_plot.png"), caption="Segmentation Scatter Plot")

    st.markdown("---")
    st.info("Export full reports and visuals from the outputs folder for stakeholder presentations.")

