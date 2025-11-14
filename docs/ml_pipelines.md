# ML Pipelines Guide

This document provides a comprehensive guide to the Machine Learning pipelines implemented within the `ABS` project, specifically focusing on sales forecasting, customer segmentation, and churn diagnostic analysis. These pipelines leverage historical sales transaction data to derive actionable insights and predictive capabilities for business intelligence.

## Table of Contents

1.  [Introduction](#1-introduction)
2.  [Sales Forecasting Pipeline](#2-sales-forecasting-pipeline)
    *   [2.1 Overview](#21-overview)
    *   [2.2 Data Preparation](#22-data-preparation)
    *   [2.3 Feature Engineering](#23-feature-engineering)
    *   [2.4 Model Training and Evaluation](#24-model-training-and-evaluation)
    *   [2.5 Output and Interpretation](#25-output-and-interpretation)
3.  [Customer Segmentation Pipeline](#3-customer-segmentation-pipeline)
    *   [3.1 Overview](#31-overview)
    *   [3.2 Feature Engineering (RFM-like)](#32-feature-engineering-rfm-like)
    *   [3.3 Clustering](#33-clustering)
    *   [3.4 Cluster Labeling](#34-cluster-labeling)
    *   [3.5 Output and Interpretation](#35-output-and-interpretation)
4.  [Churn EDA Diagnostic Script](#4-churn-eda-diagnostic-script)
    *   [4.1 Purpose](#41-purpose)
    *   [4.2 Churn Definition Testing](#42-churn-definition-testing)
    *   [4.3 Comprehensive Feature Engineering](#43-comprehensive-feature-engineering)
    *   [4.4 Feature Analysis: Distributions and Correlations](#44-feature-analysis-distributions-and-correlations)
    *   [4.5 Statistical Significance Tests](#45-statistical-significance-tests)
    *   [4.6 Key Insights and Recommendations](#46-key-insights-and-recommendations)
    *   [4.7 Output Files](#47-output-files)
5.  [Troubleshooting](#5-troubleshooting)
6.  [Glossary of Terms](#6-glossary-of-terms)
7.  [References](#7-references)

---

## 1. Introduction

The `ABS` project incorporates several Machine Learning pipelines designed to extract valuable insights from sales transaction data. These pipelines, primarily located in the `modeling/` directory, provide capabilities for sales forecasting, customer segmentation, and in-depth diagnostic analysis for churn prediction. This document details the implementation, methodologies, and interpretation of results for each pipeline, serving as a technical reference for understanding and utilizing the project's analytical capabilities.

## 2. Sales Forecasting Pipeline

The sales forecasting pipeline aims to predict future daily revenue based on historical transaction data. It utilizes time series analysis and a Gradient Boosting Regressor model to achieve this.

### 2.1 Overview

The forecasting pipeline processes raw sales transactions, aggregates them into a daily time series, generates relevant time-based features, and trains a Gradient Boosting Regressor model to predict future daily revenue. The performance is evaluated using standard regression metrics.

**Pipeline Flow:**

```mermaid
graph TD
    A[Raw Sales Transactions: SALES_TRANS.csv] --> B{Data Preparation: Daily Aggregation};
    B --> C{Feature Engineering: Calendar & Lagged Features};
    C --> D[Model Training: Gradient Boosting Regressor];
    D --> E[Model Evaluation: RMSE, MAE, MAPE];
    E --> F[Output: Forecast Results CSV & Plot];
```

### 2.2 Data Preparation

The `pipeline_forecasting` function within `modeling/ml_pipelines_all.py` first loads the `SALES_TRANS.csv` dataset. It then performs the following data preparation steps:

*   **Column Cleaning:** Column names are stripped of whitespace and converted to lowercase.
*   **Data Type Conversion:** `order_datetime` is converted to datetime objects, and `revenue` is converted to numeric, handling potential errors and missing values.
*   **Daily Aggregation:** The data is grouped by `order_datetime` (date part only) to sum `revenue`, creating a daily time series.
*   **Frequency Resampling:** The time series is then resampled to ensure a daily frequency (`D`), filling any missing days with a revenue of 0.

### 2.3 Feature Engineering

A rich set of features is engineered to capture temporal patterns and dependencies:

*   **Calendar Features:**
    *   `dow`: Day of the week (0=Monday, 6=Sunday).
    *   `month`: Month of the year.
    *   `is_weekend`: Binary flag (1 if Saturday/Sunday, 0 otherwise).
    *   `is_month_start`: Binary flag (1 if day is within the first 7 days of the month).
    *   `is_month_end`: Binary flag (1 if day is within the last 7 days of the month).
*   **Lagged Features:** These capture past revenue trends.
    *   `lag_X`: Daily revenue from X days ago (e.g., `lag_1`, `lag_2`, `lag_3`, `lag_7`, `lag_14`, `lag_21`, `lag_28`).
    *   `roll_mean_X`: Rolling mean of daily revenue over the past X days (e.g., `roll_mean_7`, `roll_mean_14`, `roll_mean_28`).
    *   `roll_std_X`: Rolling standard deviation of daily revenue over the past X days (e.g., `roll_std_7`, `roll_std_14`, `roll_std_28`).
    *   `growth_7d`: Percentage growth in revenue compared to 7 days ago.
    *   `growth_28d`: Percentage growth in revenue compared to 28 days ago.

### 2.4 Model Training and Evaluation

*   **Data Splitting:** The engineered time series data is split into training, validation, and test sets. The last 90 days are reserved for validation (30 days) and testing (60 days) to simulate a real-world forecasting scenario.
*   **Model:** A `GradientBoostingRegressor` is used as the predictive model. This ensemble method builds an additive model in a forward stage-wise fashion, allowing for robust predictions.
*   **Hyperparameter Tuning:** `RandomizedSearchCV` with `TimeSeriesSplit` cross-validation is employed to find the optimal hyperparameters for the `GradientBoostingRegressor`. This ensures that the model generalizes well to unseen time periods.
*   **Evaluation Metrics:** The model's performance is assessed using:
    *   **RMSE (Root Mean Squared Error):** Measures the average magnitude of the errors.
    *   **MAE (Mean Absolute Error):** Measures the average magnitude of the absolute errors.
    *   **MAPE (Mean Absolute Percentage Error):** Measures the accuracy as a percentage of the error.

### 2.5 Output and Interpretation

The pipeline generates the following outputs:

*   **`forecast_results.csv`:** A CSV file containing the actual and predicted daily revenue for the test period, along with the calculated residuals.
*   **`forecast_plot.png`:** A visual representation of the actual versus predicted daily revenue, helping to quickly assess model fit.
*   **`forecast_model.joblib`:** The trained Gradient Boosting Regressor model is saved for future use.

**Example Output (`modeling/outputs/forecast_results.csv` snippet):**

```csv
order_datetime,daily_revenue,dow,month,is_weekend,is_month_start,is_month_end,lag_1,lag_2,lag_3,lag_7,lag_14,lag_21,lag_28,roll_mean_7,roll_std_7,roll_mean_14,roll_std_14,roll_mean_28,roll_std_28,growth_7d,growth_28d,predicted,residual
2025-08-31,1214631.13,6,8,1,0,1,1205872.03,1335555.13,1078719.87,1119738.57,1497332.49,810698.17,1283433.04,1276551.08,203727.28,1195438.61,247825.14,1215680.51,214004.77,0.0847,0.0536,1224271.78,-9640.65
2025-09-01,1149408.31,0,9,0,1,0,1214631.13,1205872.03,1335555.13,1414978.45,829774.95,1219564.29,1155024.83,1290107.16,194502.08,1175245.66,232369.86,1213223.30,213592.62,-0.1876,-0.0048,1164881.65,-15473.34
...
```

**Example Output (`modeling/outputs/forecast_plot.png`):**

*(Image representation of a line chart showing 'Actual vs Predicted Daily Revenue' for the test period. The actual revenue is typically a blue line, and predicted revenue is an orange line, with a shaded area between them representing residuals.)*

## 3. Customer Segmentation Pipeline

The customer segmentation pipeline groups customers into distinct segments based on their purchasing behavior using RFM (Recency, Frequency, Monetary) analysis and K-Means clustering.

### 3.1 Overview

This pipeline transforms raw sales data into customer-level behavioral features, scales these features, and applies K-Means to identify natural groupings. The clusters are then profiled and labeled for business interpretation.

**Pipeline Flow:**

```mermaid
graph TD  
    A[Raw Sales Transactions: SALES_TRANS.csv] --> B{Feature Engineering: Recency, Frequency, Monetary}  
    B --> C[Feature Scaling: StandardScaler]  
    C --> D[Clustering: KMeans - Optimal K via Silhouette Score]  
    D --> E[Cluster Profiling & Labeling]  
    E --> F[Output: Customer Segments CSV & Plot]  
```

### 3.2 Feature Engineering (RFM-like)

Customer-centric features are derived from the `SALES_TRANS.csv` data:

*   **`recency_days`:** Number of days since the customer's last purchase relative to the `snapshot_date` (the latest order date in the dataset).
*   **`frequency`:** Number of unique orders made by the customer.
*   **`monetary`:** Total revenue generated by the customer.
*   **`avg_profit_margin`:** Average profit margin across all customer's orders.
*   **`total_quantity`:** Total quantity of items purchased by the customer.
*   **`avg_discount`:** Average discount percentage applied to the customer's orders.
*   **`avg_order_value`:** Average revenue per order (`monetary / frequency`).
*   **`purchase_rate`:** Frequency of purchases relative to customer's recency (`frequency / (recency_days + 1)`).

### 3.3 Clustering

*   **Feature Scaling:** The engineered features are scaled using `StandardScaler`. This is crucial for K-Means as it relies on distance calculations, making it sensitive to feature magnitudes.
*   **K-Means Clustering:** The K-Means algorithm is applied to the scaled features. The optimal number of clusters (`k`) is determined by evaluating the `silhouette_score` for different `k` values (ranging from 3 to 7), selecting the `k` that yields the highest score.

### 3.4 Cluster Labeling

After clustering, each customer segment is profiled based on the average values of the RFM-like features within that cluster. Segments are then labeled heuristically for easier interpretation:

*   **High-Value:** Customers with monetary value in the top 25th percentile.
*   **Dormant:** Customers with recency in the top 25th percentile (meaning they haven't purchased recently).
*   **Frequent:** Customers with frequency in the top 25th percentile.
*   **Regular:** All other customers.

### 3.5 Output and Interpretation

The segmentation pipeline produces:

*   **`customer_segments.csv`:** A CSV file mapping each `customer_id` to its assigned `cluster` and `segment_name`, along with their calculated features.
*   **`segments_profile.csv`:** A summary CSV detailing the mean `recency`, `frequency`, `monetary`, and `avg_order_value` for each cluster, aiding in understanding segment characteristics.
*   **`segmentation_plot.png`:** A scatter plot visualizing customer segments based on `recency_days` vs. `monetary`, with points colored by segment. This provides a visual confirmation of the distinctness of the clusters.
*   **`segmentation_model.joblib`:** The trained K-Means model and the list of features used are saved.

**Example Output (`modeling/outputs/segments_profile.csv` snippet):**

```csv
cluster,num_customers,recency,frequency,monetary,avg_order_value,segment_name
0,1662,26.83,10.40,50212.44,4853.30,Regular
1,612,100.28,8.07,47422.26,5937.11,Dormant
2,446,3.22,13.82,92910.30,6736.22,Frequent
3,1527,27.12,11.17,76525.48,6961.41,Regular
4,753,28.85,11.75,213354.15,19093.70,High-Value
```

**Example Output (`modeling/outputs/segmentation_plot.png`):**

*(Image representation of a scatter plot showing 'Recency vs Monetary by Segment', with different colored clusters.)*

## 4. Churn EDA Diagnostic Script

The `modeling/churn_eda_diagnostic.py` script is a dedicated tool for performing deep-dive Exploratory Data Analysis (EDA) to diagnose *why* churn prediction models might be failing. Its primary goal is to identify features that truly differentiate churners from active customers and to assess the appropriateness of the churn definition itself.

### 4.1 Purpose

This script is designed to:

*   **Test various churn definitions** to find the most balanced and representative one.
*   **Engineer a comprehensive set of customer behavioral features** from transaction data.
*   **Analyze the distribution of these features** for churned vs. active customers.
*   **Perform statistical tests** to quantify the separation between churned and active customer groups.
*   **Provide actionable recommendations** based on the strength of predictive signals and the suitability of the churn definition.

### 4.2 Churn Definition Testing

The script evaluates multiple churn definitions, which are parameterized by:

*   **Observation Gap (`obs_gap`):** The number of days *before* the `snapshot_date` (latest transaction date) that marks the end of the observation period.
*   **Churn Window (`churn_window`):** The number of days *after* the observation end date within which a customer must make a purchase to be considered "active" (not churned).

For each definition, it calculates:

*   **Number of Customers:** Total customers considered.
*   **Churn Rate:** Percentage of customers identified as churned.

The script then selects the churn definition that results in the most balanced churn rate (closest to 50%) for deeper analysis, as this often indicates a more useful target variable for modeling.

### 4.3 Comprehensive Feature Engineering

Beyond basic RFM, the script generates a rich set of features to capture nuanced customer behavior:

*   **Basic RFM:** `frequency`, `monetary`, `avg_order_value`.
*   **Time-based:** `last_purchase`, `first_purchase`, `days_since_last`, `tenure_days`, `purchase_frequency`.
*   **Behavioral:** `avg_revenue`, `total_quantity`, `avg_quantity`, `num_returns`, `avg_discount`, `is_loyalty`.
*   **Purchase Pattern:**
    *   `avg_purchase_interval`: Average days between purchases.
    *   `std_purchase_interval`: Standard deviation of days between purchases (to capture regularity).
    *   `max_gap_between_purchases`: Longest gap between purchases.
    *   `recency_vs_avg_interval`: Ratio of `days_since_last` to `avg_purchase_interval`, indicating if the customer's current recency is longer/shorter than their usual.
    *   `purchase_acceleration`: Compares recent purchase frequency to earlier frequency, indicating if purchasing is speeding up or slowing down.
    *   `return_rate`: Proportion of returned items.

### 4.4 Feature Analysis: Distributions and Correlations

*   **Distribution Analysis:** For each numeric feature, histograms are generated showing the distribution for both "Active" and "Churned" customer groups. This visual comparison helps identify features where the two groups show distinct patterns. Outliers (1st and 99th percentiles) are trimmed for better visualization.
*   **Correlation Matrix:** Pearson correlation coefficients are calculated between each numeric feature and the `churn` label. This provides a quick quantitative measure of linear relationships.

**Example Diagram: Feature Distributions (Conceptual)**

```mermaid
graph TD
    A[Customer Feature Data] --> B{Split by Churn Status};
    B --> C1[Active Customers];
    B --> C2[Churned Customers];
    C1 --> D1[Feature X Distribution];
    C2 --> D2[Feature X Distribution];
    D1 & D2 --> E[Compare Distributions: Are they different?];
    E --> F[Generate Histogram: churn_eda_distributions.png];
```

### 4.5 Statistical Significance Tests

To quantitatively assess the separation between churned and active groups for each feature, the script performs:

*   **Mann-Whitney U Test:** A non-parametric test to determine if two independent samples (churned vs. active) come from the same distribution. A low p-value (e.g., < 0.05) indicates a statistically significant difference.
*   **Kolmogorov-Smirnov (KS) Test:** A non-parametric test to quantify the distance between the empirical distribution functions of two samples.
*   **Cohen's d (Effect Size):** A measure of the standardized difference between two means, indicating the magnitude of the difference (e.g., |0.2|=small, |0.5|=medium, |0.8|=large effect).

These results are compiled into `churn_feature_separation.csv`, ranked by the absolute Cohen's d value to highlight features with the strongest differentiating power.

### 4.6 Key Insights and Recommendations

The script concludes with an interpretation of the findings and actionable recommendations:

*   **Feature Quality:** Summarizes the number of features with strong effect sizes and statistical significance. If few or no features show strong separation, it directly explains why a churn model might perform poorly (AUC ~0.5), suggesting that churners and active customers are indistinguishable in the current data.
*   **Churn Definition:** Analyzes the chosen churn definition in the context of typical customer purchase intervals. If the churn window is too short relative to the median purchase interval, it warns that "normal purchase cycles" might be mislabeled as churn.
*   **Actionable Advice:**
    *   **Critical Issue (no predictive signals):** Recommends collecting additional data (e.g., support tickets, website behavior) or redefining churn if external factors are likely drivers. Suggests a rule-based approach over ML.
    *   **Weak Predictive Signals:** Suggests advanced feature engineering (interaction terms, time-based aggregations, behavioral change detection), redefining churn with a more appropriate window (e.g., 3x median interval), or using simpler, more interpretable models.
    *   **Strong Predictive Signals:** Advises focusing on identified strong features, trying feature combinations, using ensemble models (RF, GBM, XGBoost), and tuning classification thresholds.

### 4.7 Output Files

*   **`outputs/churn_eda_distributions.png`:** Histograms comparing feature distributions for active vs. churned customers.
*   **`outputs/churn_correlations.png`:** Bar chart showing the correlation of each feature with the churn label.
*   **`outputs/churn_feature_separation.csv`:** Detailed statistical test results for each feature, including means, percentage difference, Cohen's d, and p-values.

---

## 5. Troubleshooting

This section provides guidance on common issues encountered while working with the ML pipelines.

### 5.1 Data Loading Errors

*   **`FileNotFoundError: Input file not found: SALES_TRANS.csv`**
    *   **Cause:** The `SALES_TRANS.csv` file is not present in the expected location (usually the project root or `data/` directory).
    *   **Solution:** Ensure `sales_pipeline_scrapper.py` has been run successfully to generate `data/sales_transactions.csv`, and then verify `snowflake_connector.py` successfully uploads it to Snowflake and `csv_download.py` downloads it to `SALES_TRANS.csv`. Check the `INPUT_PATH` variable in `modeling/ml_pipelines_all.py` and `modeling/churn_eda_diagnostic.py` to ensure it points to the correct path.
*   **`KeyError: 'revenue'` or `KeyError: 'order_datetime'`**
    *   **Cause:** Essential columns are missing from `SALES_TRANS.csv` or have incorrect names.
    *   **Solution:** Review `csv_download.py` to ensure the Snowflake query `SELECT * FROM MYDATABASE.ABSSALESVISION360.SALES_TRANS` is fetching the correct table and that the table contains the expected columns. Verify the column names in `SALES_TRANS.csv` are consistent with the script's expectations (e.g., `revenue`, `order_date`, `customer_id`).

### 5.2 Snowflake Connection Errors

*   **`snowflake.connector.errors.DatabaseError: 250001: Could not connect to Snowflake backend...`**
    *   **Cause:** Incorrect Snowflake credentials or network issues.
    *   **Solution:**
        1.  **Check `.env` file:** Ensure `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, and `SNOWFLAKE_ACCOUNT` are correctly set in the `.env` file.
        2.  **Network Access:** Verify your network allows connections to Snowflake.
        3.  **`snowflake_credits_checker.py`:** Run this script to confirm your credentials and see available warehouses/databases. Update the connection parameters in `csv_download.py` if necessary.
*   **`snowflake.connector.errors.ProgrammingError: SQL access control error: Insufficient privileges to operate on schema 'ABSSALESVISION360'.`**
    *   **Cause:** The Snowflake user lacks the necessary permissions to perform operations (e.g., create table, insert data) on the specified database or schema.
    *   **Solution:** Contact your Snowflake administrator to grant the `SALES_360` role (or your user's role) the required privileges on `MYDATABASE.ABSSALESVISION360`. This typically includes `USAGE` on database and schema, `CREATE TABLE`, `INSERT`, `SELECT` on tables.

### 5.3 dbt Errors

*   **`Runtime Error: No dbt_project.yml found at expected path...`**
    *   **Cause:** dbt is being run from an incorrect directory, or the `dbt_project.yml` file is missing.
    *   **Solution:** Ensure you are running dbt commands (e.g., `dbt run`, `dbt debug`) from within the `sales_vision_360/` directory, which contains `dbt_project.yml`.
*   **`Warning: No packages were found in packages.yml`**
    *   **Cause:** The `packages.yml` file is empty or missing, or dbt is not configured to look for packages.
    *   **Solution:** For this project, this is often a benign warning as no external dbt packages are explicitly defined. If you intend to use packages, ensure `packages.yml` is correctly configured and run `dbt deps`.
*   **`WARNING: Configuration paths exist in your dbt_project.yml file which do not apply to any resources.`**
    *   **Cause:** The `dbt_project.yml` file contains configuration blocks (e.g., for `models.sales_vision_360.example`) that do not correspond to actual models in the project.
    *   **Solution:** Review `dbt_project.yml` and remove or correct any unused configuration paths, especially the default `example` configurations if no such models exist.

### 5.4 ML Pipeline Execution Errors

*   **`ValueError: cannot convert float NaN to integer` (in `churn_eda_diagnostic.py`)**
    *   **Cause:** Data type conversion issues or unexpected `NaN` values when a feature is expected to be an integer (e.g., `is_loyalty_member` or `is_returned` if not properly handled).
    *   **Solution:** Review the data cleaning and feature engineering steps in `churn_eda_diagnostic.py` to ensure all relevant columns are converted to appropriate numeric types and `NaN` values are handled (e.g., `fillna(0)`). The provided code already includes `astype(str).str.lower().isin(["true", "1", "yes"])` for boolean flags and `pd.to_numeric` with `fillna(0)` for others. Ensure the input `SALES_TRANS.csv` does not introduce new unexpected data formats.
*   **`NotImplementedError: microbatch materialization strategy not implemented for adapter...`**
    *   **Cause:** An unsupported incremental strategy (e.g., `microbatch`) is configured for a dbt model.
    *   **Solution:** Review the `dbt_project.yml` or individual model configurations (`.sql` files) in `sales_vision_360/models/` and ensure that the `incremental_strategy` is set to a value supported by your Snowflake adapter (e.g., `merge` or `append`).

---

## 6. Glossary of Terms

*   **dbt (data build tool):** A command-line tool that enables data analysts and engineers to transform data in their warehouse by writing SQL `select` statements.
*   **EDA (Exploratory Data Analysis):** An approach to analyzing data sets to summarize their main characteristics, often with visual methods.
*   **RMSE (Root Mean Squared Error):** A measure of the differences between values predicted by a model or an estimator and the values observed.
*   **MAE (Mean Absolute Error):** A measure of errors between paired observations expressing the same phenomenon.
*   **MAPE (Mean Absolute Percentage Error):** A measure of prediction accuracy of a forecasting method in statistics, for example in trend estimation.
*   **RFM (Recency, Frequency, Monetary):** A marketing analysis tool used to identify a firm's best customers by examining how recently a customer purchased (Recency), how often they purchase (Frequency), and how much they spend (Monetary).
*   **K-Means Clustering:** An unsupervised machine learning algorithm used to partition `n` observations into `k` clusters, where each observation belongs to the cluster with the nearest mean (cluster centroid).
*   **Silhouette Score:** A metric used to calculate the goodness of a clustering technique. Its value ranges from -1 to 1. A score of 1 indicates that clusters are well apart from each other and clearly distinguished. A score of 0 indicates that clusters are indifferent, or that the distance between clusters is not significant. A score of -1 indicates that clusters are assigned in the wrong way.
*   **Gradient Boosting Regressor:** A machine learning technique for regression problems, which produces a prediction model in the form of an ensemble of weak prediction models, typically decision trees.
*   **Lagged Features:** Features created by shifting a time series variable's values from previous time steps.
*   **Rolling Mean/Standard Deviation:** Statistical measures calculated over a "rolling" or "moving" window of a time series, used to smooth out short-term fluctuations and highlight longer-term trends or cycles.
*   **Cohen's d:** A measure of effect size for the difference between two means. It indicates the standardized difference between two means, allowing for comparison across studies.
*   **Mann-Whitney U Test:** A non-parametric statistical hypothesis test used for comparing two independent groups, often used as an alternative to the independent t-test when data assumptions are not met.
*   **Kolmogorov-Smirnov Test (KS Test):** A non-parametric test that compares the cumulative distributions of two data sets. It can be used to assess whether two samples are drawn from the same distribution.

---

## 7. References

*   `csv_download.py`: Python script for downloading `SALES_TRANS.csv` from Snowflake.
*   `modeling/churn_eda_diagnostic.py`: Python script for deep-dive EDA to diagnose churn prediction issues.
*   `modeling/ml_pipelines_all.py`: Python script implementing sales forecasting and customer segmentation pipelines.
*   `modeling/dashboard_app.py`: Streamlit application for visualizing ML pipeline outputs.
*   `modeling/outputs/customer_segments.csv`: Output CSV from customer segmentation.
*   `modeling/outputs/segments_profile.csv`: Output CSV summarizing customer segments.
*   `modeling/outputs/segmentation_plot.png`: Output plot for customer segmentation.
*   `modeling/outputs/forecast_results.csv`: Output CSV from sales forecasting.
*   `modeling/outputs/forecast_plot.png`: Output plot for sales forecasting.
*   `modeling/outputs/churn_eda_distributions.png`: Output plot from churn EDA showing feature distributions.
*   `modeling/outputs/churn_correlations.png`: Output plot from churn EDA showing feature correlations.
*   `modeling/outputs/churn_feature_separation.csv`: Output CSV from churn EDA with statistical test results.
*   `sales_vision_360/dbt_project.yml`: dbt project configuration file.
*   `sales_vision_360/models/sales_transactions_transform.sql`: dbt model for transforming sales transactions.
*   `sales_vision_360/models/dimensions/customer_dim.sql`: dbt model for customer dimension.
*   `sales_vision_360/models/dimensions/marketing_engagement_dim.sql`: dbt model for marketing engagement dimension.
*   `sales_vision_360/models/dimensions/metadata.sql`: dbt model for metadata dimension.
*   `sales_vision_360/models/dimensions/order_dim.sql`: dbt model for order dimension.
*   `sales_vision_360/models/dimensions/product_dim.sql`: dbt model for product dimension.
*   `sales_vision_360/models/dimensions/shipping_fulfillment_dim.sql`: dbt model for shipping fulfillment dimension.
*   `sales_vision_360/models/fact/financial_fact.sql`: dbt model for financial fact table.
*   `sales_vision_360/models/source/sources.yml`: dbt source definition for sales data.
*   `snowflake_credits_checker.py`: Python script to check Snowflake connection details.
*   `snowflake_connector.py`: Python script to upload data to Snowflake.
*   `sales_pipeline_scrapper.py`: Python script for scraping product data and generating synthetic sales transactions.
