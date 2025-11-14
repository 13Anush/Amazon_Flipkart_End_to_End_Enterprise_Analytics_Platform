# Dashboard and Visualization Guide

This document provides a comprehensive guide to the dashboards and visualization tools used within the Sales Vision 360 project. It details the interactive Streamlit application for immediate insights from machine learning pipelines and the Power BI dashboard for comprehensive business intelligence.

## Table of Contents

1.  [Introduction](#1-introduction)
2.  [Streamlit Sales Vision 360 Dashboard](#2-streamlit-sales-vision-360-dashboard)
    *   [2.1. Overview](#21-overview)
    *   [2.2. How to Run the Dashboard](#22-how-to-run-the-dashboard)
    *   [2.3. Dashboard Sections](#23-dashboard-sections)
        *   [2.3.1. Overview](#231-overview)
        *   [2.3.2. Sales Forecasting](#232-sales-forecasting)
        *   [2.3.3. Customer Segmentation](#233-customer-segmentation)
        *   [2.3.4. Insights & Reports](#234-insights--reports)
3.  [Power BI Sales Vision 360 Dashboard](#3-power-bi-sales-vision-360-dashboard)
    *   [3.1. Role of the Power BI Dashboard](#31-role-of-the-power-bi-dashboard)
    *   [3.2. How to Open and Interact](#32-how-to-open-and-interact)
4.  [Troubleshooting](#4-troubleshooting)
5.  [Glossary of Terms](#5-glossary-of-terms)
6.  [References](#6-references)

---

## 1. Introduction

The Sales Vision 360 project leverages advanced analytics and machine learning to provide actionable insights into sales forecasting and customer behavior. To make these insights accessible and understandable, the project utilizes interactive dashboards. This guide will walk you through the setup and interaction with two primary visualization tools: an interactive Streamlit web application and a comprehensive Power BI dashboard. These tools enable users to explore data, validate model performance, and derive business value from the analytical outputs.

## 2. Streamlit Sales Vision 360 Dashboard

### 2.1. Overview

The Streamlit Sales Vision 360 Dashboard, powered by `modeling/dashboard_app.py`, is an interactive web application designed to visualize the results of the project's machine learning pipelines. It provides real-time access to sales forecasting and customer segmentation outputs, offering an intuitive interface for data exploration.

### 2.2. How to Run the Dashboard

To run the Streamlit dashboard, ensure you have the necessary environment set up and the machine learning pipelines have been executed to generate output files.

**Prerequisites:**

*   Python 3.8+ installed.
*   `streamlit`, `pandas`, `numpy`, `plotly`, `scikit-learn`, and `joblib` Python packages installed. These can typically be installed via `pip install -r requirements.txt` (assuming a `requirements.txt` file exists with these dependencies).
*   The machine learning pipelines (`modeling/ml_pipelines_all.py`) must have been run successfully to generate the output CSVs and PNGs in the `modeling/outputs/` directory.

**Instructions:**

1.  **Navigate to the project root directory** in your terminal or command prompt. This is the directory containing the `modeling` folder.
    ```bash
    cd /path/to/your/ABS/project
    ```
2.  **Execute the Streamlit application** using the following command:
    ```bash
    streamlit run modeling/dashboard_app.py
    ```
3.  A new tab in your web browser will automatically open, displaying the Streamlit dashboard. If it does not open automatically, check your terminal for a local URL (e.g., `http://localhost:8501`) and navigate to it manually.

### 2.3. Dashboard Sections

The Streamlit dashboard is organized into several sections, accessible via the sidebar navigation, each focusing on a different aspect of the sales analytics.

#### 2.3.1. Overview

This section provides a high-level summary of the project's overall performance metrics.

*   **Purpose:** To give users a quick glance at the key performance indicators from both the forecasting and segmentation pipelines.
*   **Content:**
    *   Displays a success message if the performance summary is loaded.
    *   Presents a table containing metrics such as:
        *   `Forecast MAPE (Test)`: Mean Absolute Percentage Error for sales forecasting on the test set.
        *   `Forecast RMSE`: Root Mean Squared Error for sales forecasting.
        *   `Clusters Formed`: The optimal number of customer segments identified.
        *   `Silhouette Score`: A measure of how similar an object is to its own cluster compared to other clusters, indicating the quality of the segmentation.
*   **Reference File:** `modeling/outputs/performance_summary.csv`
*   **Source Code:** `modeling/dashboard_app.py` (lines 35-47)

#### 2.3.2. Sales Forecasting

This section visualizes the sales forecasting results, comparing actual revenue with predicted values.

*   **Purpose:** To assess the accuracy of the sales forecast model and understand its prediction errors.
*   **Content:**
    *   **Revenue Forecast Visualization:** A line plot showing the actual daily revenue against the predicted daily revenue over time. This helps in visually identifying trends and forecast accuracy.
    *   **Residual Distribution:** A histogram illustrating the distribution of residuals (actual revenue minus predicted revenue). A distribution centered around zero with a normal shape indicates a good model fit.
*   **Interaction:** A "Download Forecast Results CSV" button allows users to download the underlying data.
*   **Reference Files:** `modeling/outputs/forecast_results.csv`, `modeling/outputs/forecast_plot.png`
*   **Source Code:** `modeling/dashboard_app.py` (lines 50-77)

#### 2.3.3. Customer Segmentation

This section presents the results of customer segmentation, categorizing customers into distinct groups based on their purchasing behavior.

*   **Purpose:** To understand different customer segments and their characteristics, aiding in targeted marketing and customer relationship management.
*   **Content:**
    *   **Cluster Summary:** A table profiling each customer segment, including metrics like mean recency, frequency, monetary value, and average order value.
    *   **Cluster Size Distribution:** A bar chart showing the number of customers in each segment.
    *   **Customer Composition by Segment:** A pie chart visualizing the percentage of customers belonging to each segment.
    *   **Recency vs Monetary (colored by Segment):** A scatter plot displaying customers based on their recency (days since last purchase) and monetary value, with points colored according to their assigned segment. This helps in visually distinguishing segments.
*   **Interaction:** A "Download Segmentation CSV" button allows users to download the segmented customer data.
*   **Reference Files:** `modeling/outputs/customer_segments.csv`, `modeling/outputs/segments_profile.csv`, `modeling/outputs/segmentation_plot.png`
*   **Source Code:** `modeling/dashboard_app.py` (lines 80-112)

#### 2.3.4. Insights & Reports

This section summarizes key business insights derived from the analytical processes and displays static reports.

*   **Purpose:** To provide high-level takeaways and static visual summaries for stakeholders.
*   **Content:**
    *   Textual summaries of key findings, such as MAPE for forecasting, number of clusters formed, and Silhouette Score for segmentation.
    *   Strategic implications and ideal use-cases for the insights (e.g., demand planning, customer retention).
    *   Embedded static image plots (`forecast_plot.png`, `segmentation_plot.png`) for quick review.
*   **Reference Files:** `modeling/outputs/forecast_plot.png`, `modeling/outputs/segmentation_plot.png`
*   **Source Code:** `modeling/dashboard_app.py` (lines 115-135)

## 3. Power BI Sales Vision 360 Dashboard

### 3.1. Role of the Power BI Dashboard

The `Sales vision 360 dashboard.pbix` file represents the primary business intelligence and interactive reporting tool for the project. It is designed for deeper data exploration, trend analysis, and performance monitoring by business users. This dashboard integrates data from various sources, including the transformed data from the dbt project and potentially aggregated insights from the machine learning pipelines, to provide a holistic view of sales performance.

### 3.2. How to Open and Interact

To access and interact with the Power BI dashboard, you will need Microsoft Power BI Desktop.

**Prerequisites:**

*   Microsoft Power BI Desktop installed on your machine.

**Instructions:**

1.  **Locate the file:** Navigate to the project directory and locate the file named `Sales vision 360 dashboard.pbix`.
2.  **Open the dashboard:** Double-click on the `Sales vision 360 dashboard.pbix` file. This will automatically open it in Power BI Desktop.
3.  **Refresh Data (if prompted/needed):** If the data sources are live connections (e.g., Snowflake) or if the underlying CSV files (`SALES_TRANS.csv` or ML outputs) have been updated, Power BI may prompt you to refresh the data. Click "Refresh" to load the latest data into the dashboard.
4.  **Navigate and Interact:**
    *   **Pages:** Use the page tabs at the bottom of the Power BI window to navigate between different report pages (e.g., Sales Overview, Customer Analysis, Forecast Trends).
    *   **Filters and Slicers:** Interact with filters, slicers, and dropdowns available on each page to narrow down data by date range, region, product category, customer segment, etc.
    *   **Visualizations:** Click on different elements within charts and tables to cross-filter other visuals on the page, enabling dynamic data exploration.
    *   **Tooltips:** Hover your mouse over data points in charts to view detailed information via tooltips.

## 4. Troubleshooting

**Streamlit Dashboard Issues:**

*   **`ModuleNotFoundError`:**
    *   **Cause:** Required Python packages (e.g., `streamlit`, `pandas`, `plotly`) are not installed.
    *   **Solution:** Ensure all dependencies are installed using `pip install -r requirements.txt` or `pip install streamlit pandas numpy plotly scikit-learn joblib`.
*   **`FileNotFoundError` (for `forecast_results.csv`, `customer_segments.csv`, etc.):**
    *   **Cause:** The machine learning pipelines (`modeling/ml_pipelines_all.py`) have not been run, or the output files are not in the expected `modeling/outputs/` directory.
    *   **Solution:** Run `python modeling/ml_pipelines_all.py` from the project root. Verify that `modeling/outputs/` contains the necessary CSV and PNG files.
*   **`Port already in use` when running `streamlit run`:**
    *   **Cause:** Another application is already using port 8501 (the default for Streamlit).
    *   **Solution:** Close the application using the port or specify a different port for Streamlit: `streamlit run modeling/dashboard_app.py --server.port 8502`.

**Power BI Dashboard Issues:**

*   **Data Refresh Failures:**
    *   **Cause:** Power BI cannot connect to the underlying data sources (e.g., Snowflake, local CSV files). This could be due to incorrect credentials, network issues, or missing local files.
    *   **Solution:**
        1.  **Check Snowflake Connection:** Verify your Snowflake credentials in Power BI's Data Source Settings. Ensure your Snowflake account, warehouse, database, and schema are correctly configured and accessible.
        2.  **Verify Local CSVs:** If the Power BI dashboard imports local CSV files (e.g., `modeling/outputs/*.csv`), ensure these files exist at the paths expected by Power BI. You may need to update the data source paths in Power BI if the project location changes.
        3.  **Run ML Pipelines:** If Power BI relies on outputs from the ML pipelines, ensure `modeling/ml_pipelines_all.py` has been run and generated the latest data.
*   **Visualizations not loading/showing data:**
    *   **Cause:** Data refresh failed, or there are issues with the data model or DAX measures within Power BI.
    *   **Solution:** Perform a manual data refresh in Power BI Desktop. Check for any error messages in the "Refresh" window. Review the Power Query Editor for data transformation issues or the model view for relationship problems.

## 5. Glossary of Terms

*   **Streamlit:** An open-source Python library used to create custom web applications for machine learning and data science.
*   **Power BI:** A business intelligence tool by Microsoft that provides interactive visualizations and business intelligence capabilities with an interface simple enough for end-users to create their own reports and dashboards.
*   **dbt (data build tool):** A data transformation tool that enables data analysts and engineers to transform data in their warehouse by writing SQL `select` statements.
*   **Snowflake:** A cloud data platform that provides data warehousing, data lakes, data engineering, data science, and secure data sharing.
*   **MAPE (Mean Absolute Percentage Error):** A measure of the accuracy of a forecast in statistics, e.g., in trend estimation. It expresses accuracy as a percentage.
*   **RMSE (Root Mean Squared Error):** A measure of the differences between values predicted by a model or an estimator and the values observed.
*   **Silhouette Score:** A metric used to calculate the goodness of a clustering technique. Its value ranges from -1 to 1. A score of 1 means clusters are well-separated, 0 means clusters are indifferent, and -1 means clusters are assigned incorrectly.
*   **Customer Segmentation:** The process of dividing customers into groups based on common characteristics relevant to marketing, such as age, gender, interests, and spending habits.
*   **Sales Forecasting:** The process of estimating future sales performance.
*   **Recency:** A metric in RFM (Recency, Frequency, Monetary) analysis, indicating how recently a customer has made a purchase.
*   **Frequency:** A metric in RFM analysis, indicating how often a customer makes purchases.
*   **Monetary:** A metric in RFM analysis, indicating how much money a customer spends.

## 6. References

*   `modeling/dashboard_app.py`: The Streamlit application code.
*   `Sales vision 360 dashboard.pbix`: The Power BI dashboard file.
*   `modeling/ml_pipelines_all.py`: The Python script that generates the data used by the Streamlit dashboard.
*   `modeling/outputs/performance_summary.csv`: Summary of ML model performance.
*   `modeling/outputs/forecast_results.csv`: Detailed sales forecasting results.
*   `modeling/outputs/customer_segments.csv`: Detailed customer segmentation results.
*   `modeling/outputs/segments_profile.csv`: Profile of each customer segment.
*   `modeling/outputs/forecast_plot.png`: Static plot of sales forecast.
*   `modeling/outputs/segmentation_plot.png`: Static plot of customer segmentation.