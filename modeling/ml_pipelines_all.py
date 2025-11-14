"""
ml_pipelines_refined.py
Optimized version — Sales Forecasting + Customer Segmentation
Churn prediction removed (data non-predictive)
Focus: stability, interpretability, no leakage
"""

import os
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta, datetime

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import (
    mean_squared_error, mean_absolute_error,
    silhouette_score
)
from sklearn.model_selection import TimeSeriesSplit, RandomizedSearchCV
from sklearn.ensemble import GradientBoostingRegressor
import joblib
import random, math

# ======================================
# CONFIG
# ======================================
np.random.seed(42)
random.seed(42)

INPUT_PATH = "SALES_TRANS.csv"
OUT_DIR = "outputs"
MODELS_DIR = os.path.join(OUT_DIR, "models")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# ======================================
# UTILS
# ======================================
def safe_read_csv(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")
    return pd.read_csv(path)

def save_fig(fig, path):
    fig.savefig(path, bbox_inches="tight", dpi=150)
    plt.close(fig)

def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

perf_rows = []

# ======================================
# LOAD DATA
# ======================================
print("="*60)
print("SALES PIPELINES: FORECAST + SEGMENTATION (REFINED)")
print("="*60)

df = safe_read_csv(INPUT_PATH)
df.columns = [c.strip().lower() for c in df.columns]
df["order_datetime"] = pd.to_datetime(df["order_date"], errors="coerce")
df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
df["profit_margin"] = pd.to_numeric(df.get("profit_margin", 0), errors="coerce").fillna(0)
df = df.dropna(subset=["order_datetime", "order_id", "customer_id"])

print(f"Loaded {len(df):,} rows, {df['customer_id'].nunique():,} customers")

# ======================================
# PIPELINE 1 — SALES FORECASTING (OPTIMIZED)
# ======================================
def pipeline_forecasting(df):
    print("\n=== PIPELINE: SALES FORECASTING (OPTIMIZED) ===")

    ts = df.groupby(df["order_datetime"].dt.date).agg(
        daily_revenue=("revenue", "sum")
    )
    ts.index = pd.to_datetime(ts.index).sort_values()
    ts = ts.asfreq("D", fill_value=0)

    # Calendar features
    ts["dow"] = ts.index.dayofweek
    ts["month"] = ts.index.month
    ts["is_weekend"] = ts["dow"].isin([5, 6]).astype(int)
    ts["is_month_start"] = (ts.index.day <= 7).astype(int)
    ts["is_month_end"] = (ts.index.day >= 24).astype(int)

    # Lagged features
    def make_features(df_ts, lags=[1, 2, 3, 7, 14, 21, 28], windows=[7, 14, 28]):
        dd = df_ts.copy()
        for lag in lags:
            dd[f"lag_{lag}"] = dd["daily_revenue"].shift(lag)
        for w in windows:
            dd[f"roll_mean_{w}"] = dd["daily_revenue"].shift(1).rolling(w).mean()
            dd[f"roll_std_{w}"] = dd["daily_revenue"].shift(1).rolling(w).std().fillna(0)
        dd["growth_7d"] = dd["daily_revenue"] / dd["daily_revenue"].shift(7).replace(0, 1) - 1
        dd["growth_28d"] = dd["daily_revenue"] / dd["daily_revenue"].shift(28).replace(0, 1) - 1
        return dd.dropna()

    df_feat = make_features(ts)
    print("Feature-ready time series:", df_feat.shape)

    # Train/Val/Test Split (last 90 days total)
    test_days, val_days = 60, 30
    train, val, test = (
        df_feat.iloc[:-(val_days + test_days)],
        df_feat.iloc[-(val_days + test_days):-test_days],
        df_feat.iloc[-test_days:]
    )

    X_train, y_train = train.drop("daily_revenue", axis=1), train["daily_revenue"]
    X_val, y_val = val.drop("daily_revenue", axis=1), val["daily_revenue"]
    X_test, y_test = test.drop("daily_revenue", axis=1), test["daily_revenue"]

    model = GradientBoostingRegressor(random_state=42)
    param_dist = {
        "n_estimators": [80, 100, 150],
        "learning_rate": [0.02, 0.05, 0.1],
        "max_depth": [3, 4, 5],
        "min_samples_leaf": [5, 10, 20],
        "subsample": [0.8, 0.9, 1.0]
    }
    rs = RandomizedSearchCV(
        model, param_dist, n_iter=12, cv=TimeSeriesSplit(n_splits=3),
        scoring="neg_mean_absolute_error", n_jobs=-1, random_state=42
    )
    rs.fit(X_train, y_train)
    best = rs.best_estimator_

    print("Best Params:", rs.best_params_)

    def eval_model(model, X, y):
        pred = model.predict(X)
        rmse = math.sqrt(mean_squared_error(y, pred))
        mae = mean_absolute_error(y, pred)
        mape = (np.abs((y - pred) / np.where(y == 0, 1, y))).mean() * 100
        return rmse, mae, mape, pred

    val_rmse, val_mae, val_mape, _ = eval_model(best, X_val, y_val)
    rmse, mae, mape, y_pred = eval_model(best, X_test, y_test)

    print(f"Validation → RMSE: {val_rmse:.2f}, MAE: {val_mae:.2f}, MAPE: {val_mape:.2f}%")
    print(f"Test → RMSE: {rmse:.2f}, MAE: {mae:.2f}, MAPE: {mape:.2f}%")

    # Save predictions
    df_out = test.copy()
    df_out["predicted"] = y_pred
    df_out["residual"] = df_out["daily_revenue"] - df_out["predicted"]
    df_out.to_csv(os.path.join(OUT_DIR, "forecast_results.csv"), index=True)

    # Plot
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df_out.index, df_out["daily_revenue"], label="Actual", color="steelblue", linewidth=2)
    ax.plot(df_out.index, df_out["predicted"], label="Predicted", color="darkorange", linewidth=2)
    ax.fill_between(df_out.index, df_out["daily_revenue"], df_out["predicted"], color="gray", alpha=0.2)
    ax.set_title("Daily Revenue Forecast — Actual vs Predicted")
    ax.legend()
    ax.grid(alpha=0.3)
    save_fig(fig, os.path.join(OUT_DIR, "forecast_plot.png"))

    joblib.dump(best, os.path.join(MODELS_DIR, "forecast_model.joblib"))

    perf_rows.append({
        "pipeline": "forecasting",
        "val_RMSE": val_rmse, "val_MAE": val_mae, "val_MAPE": val_mape,
        "test_RMSE": rmse, "test_MAE": mae, "test_MAPE": mape
    })

    print("✅ Forecasting complete and saved.")
    return {"model": best, "test_mape": mape}


# ======================================
# PIPELINE 2 — CUSTOMER SEGMENTATION (REFINED)
# ======================================
def pipeline_segmentation(df):
    print("\n=== PIPELINE: CUSTOMER SEGMENTATION (REFINED) ===")

    snapshot_date = df["order_datetime"].max() + timedelta(days=1)

    cust = df.groupby("customer_id").agg(
        recency_days=("order_datetime", lambda x: (snapshot_date - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("revenue", "sum"),
        avg_profit_margin=("profit_margin", "mean"),
        total_quantity=("quantity", "sum"),
        avg_discount=("discount_percentage", "mean")
    ).reset_index()

    cust["avg_order_value"] = cust["monetary"] / cust["frequency"].replace(0, 1)
    cust["purchase_rate"] = cust["frequency"] / (cust["recency_days"] + 1)
    cust = cust.fillna(0)
    cust = cust[cust["frequency"] > 0]

    features = ["recency_days", "frequency", "monetary", "avg_order_value",
                "avg_profit_margin", "avg_discount", "purchase_rate"]

    X = cust[features]
    X_scaled = StandardScaler().fit_transform(X)

    best_k, best_score = 0, -1
    for k in range(3, 7):
        km = KMeans(n_clusters=k, n_init=20, random_state=42)
        score = silhouette_score(X_scaled, km.fit_predict(X_scaled))
        if score > best_score:
            best_k, best_score = k, score

    print(f"Optimal K: {best_k}, Silhouette Score: {best_score:.3f}")

    km_final = KMeans(n_clusters=best_k, n_init=30, random_state=42)
    cust["cluster"] = km_final.fit_predict(X_scaled)

    # Label clusters
    prof = cust.groupby("cluster").agg(
        num_customers=("customer_id", "count"),
        recency=("recency_days", "mean"),
        frequency=("frequency", "mean"),
        monetary=("monetary", "mean"),
        avg_order_value=("avg_order_value", "mean")
    ).reset_index()

    def label_cluster(row):
        if row["monetary"] > prof["monetary"].quantile(0.75):
            return "High-Value"
        elif row["recency"] > prof["recency"].quantile(0.75):
            return "Dormant"
        elif row["frequency"] > prof["frequency"].quantile(0.75):
            return "Frequent"
        else:
            return "Regular"

    prof["segment_name"] = prof.apply(label_cluster, axis=1)
    cust = cust.merge(prof[["cluster", "segment_name"]], on="cluster", how="left")

    # Save
    cust.to_csv(os.path.join(OUT_DIR, "customer_segments.csv"), index=False)
    prof.to_csv(os.path.join(OUT_DIR, "segments_profile.csv"), index=False)
    joblib.dump({"kmeans": km_final, "features": features}, os.path.join(MODELS_DIR, "segmentation_model.joblib"))

    # Visualization
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=cust, x="recency_days", y="monetary",
                    hue="segment_name", palette="tab10", alpha=0.7, ax=ax)
    ax.set_title("Customer Segmentation: Recency vs Monetary")
    ax.grid(alpha=0.3)
    save_fig(fig, os.path.join(OUT_DIR, "segmentation_plot.png"))

    perf_rows.append({
        "pipeline": "segmentation",
        "clusters": best_k,
        "silhouette": best_score,
        "num_customers": len(cust)
    })

    print("✅ Segmentation complete and saved.")
    return {"num_clusters": best_k, "silhouette": best_score}


# ======================================
# RUN BOTH PIPELINES
# ======================================
results = {}
results["forecasting"] = pipeline_forecasting(df)
results["segmentation"] = pipeline_segmentation(df)

# ======================================
# PERFORMANCE REPORT
# ======================================
perf_df = pd.DataFrame(perf_rows)
perf_path = os.path.join(OUT_DIR, "performance_summary.csv")
perf_df.to_csv(perf_path, index=False)

print("\n" + "="*60)
print("PERFORMANCE SUMMARY")
print("="*60)
print(perf_df.to_string(index=False))
print(f"\nSaved: {perf_path}")
print("\nAll outputs in:", OUT_DIR)
