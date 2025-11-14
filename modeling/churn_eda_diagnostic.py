"""
churn_eda_diagnostic.py
Deep dive EDA to diagnose WHY churn prediction is failing
Goal: Find features that ACTUALLY differentiate churners from active customers
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta
import warnings
import os
os.makedirs("outputs", exist_ok=True)

warnings.filterwarnings("ignore")

# Set plot style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

# ============================================================
# LOAD DATA
# ============================================================
print("="*60)
print("CHURN PREDICTION DIAGNOSTIC EDA")
print("="*60)

df = pd.read_csv("SALES_TRANS.csv")
df.columns = [c.strip().lower() for c in df.columns]
print(f"\nRaw data: {df.shape[0]:,} rows, {df.shape[1]} columns")

# Parse dates
df["order_datetime"] = pd.to_datetime(df["order_date"], errors="coerce")
df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0.0)
df = df.dropna(subset=["order_datetime", "customer_id"])
print(f"After cleaning: {df.shape[0]:,} rows")

# Make sure boolean flags are True/False properly
bool_cols = [c for c in df.columns if c.startswith("is_")]
for c in bool_cols:
    df[c] = df[c].astype(str).str.lower().isin(["true", "1", "yes"])
df["discount_percentage"] = pd.to_numeric(df.get("discount_percentage", 0), errors="coerce").fillna(0)
df["quantity"] = pd.to_numeric(df.get("quantity", 0), errors="coerce").fillna(0)

# ============================================================
# DATASET OVERVIEW
# ============================================================
print("\n" + "="*60)
print("DATASET OVERVIEW")
print("="*60)

snapshot_date = df["order_datetime"].max()
date_range = (df["order_datetime"].min(), df["order_datetime"].max())
days_span = (date_range[1] - date_range[0]).days

print(f"\nDate Range: {date_range[0].date()} to {date_range[1].date()}")
print(f"Span: {days_span} days ({days_span/365:.1f} years)")
print(f"Unique Customers: {df['customer_id'].nunique():,}")
print(f"Unique Orders: {df['order_id'].nunique():,}")
print(f"Total Revenue: ${df['revenue'].sum():,.2f}")

# Transactions per customer distribution
txn_per_cust = df.groupby("customer_id").size()
print(f"\nTransactions per customer:")
print(f"  Mean: {txn_per_cust.mean():.1f}")
print(f"  Median: {txn_per_cust.median():.1f}")
print(f"  Min: {txn_per_cust.min()}, Max: {txn_per_cust.max()}")
print(f"  25%ile: {txn_per_cust.quantile(0.25):.0f}")
print(f"  75%ile: {txn_per_cust.quantile(0.75):.0f}")

# ============================================================
# TEST MULTIPLE CHURN DEFINITIONS
# ============================================================
print("\n" + "="*60)
print("TESTING DIFFERENT CHURN DEFINITIONS")
print("="*60)

def test_churn_definition(df, obs_gap, churn_window, name):
    """Test a churn definition and return stats"""
    observation_end = snapshot_date - timedelta(days=obs_gap)
    df_obs = df[df["order_datetime"] <= observation_end].copy()
    df_future = df[df["order_datetime"] > observation_end].copy()
    
    # Build customer features from observation period
    cust = df_obs.groupby("customer_id").agg(
        last_purchase=("order_datetime", "max"),
        first_purchase=("order_datetime", "min"),
        frequency=("order_id", "nunique"),
        monetary=("revenue", "sum")
    ).reset_index()
    
    cust["days_since_last"] = (observation_end - cust["last_purchase"]).dt.days
    cust["tenure_days"] = (cust["last_purchase"] - cust["first_purchase"]).dt.days
    
    # Label churn based on future activity
    future_active = df_future[
        df_future["order_datetime"] <= (observation_end + timedelta(days=churn_window))
    ]["customer_id"].unique()
    
    cust["churn"] = (~cust["customer_id"].isin(future_active)).astype(int)
    
    # Filter to customers with at least 2 purchases
    cust = cust[cust["frequency"] >= 2]
    
    churn_rate = cust["churn"].mean()
    n_customers = len(cust)
    
    print(f"\n{name}:")
    print(f"  Observation gap: {obs_gap} days")
    print(f"  Churn window: {churn_window} days")
    print(f"  Customers: {n_customers:,}")
    print(f"  Churned: {cust['churn'].sum():,} ({churn_rate:.1%})")
    print(f"  Active: {(~cust['churn']).sum():,} ({(1-churn_rate):.1%})")
    
    return cust, churn_rate

# Test multiple definitions
definitions = [
    (30, 90, "Current (30d gap, 90d window)"),
    (0, 60, "No gap, 60d window"),
    (0, 90, "No gap, 90d window"),
    (60, 60, "60d gap, 60d window"),
    (30, 60, "30d gap, 60d window"),
]

results = {}
for obs_gap, churn_window, name in definitions:
    cust, rate = test_churn_definition(df, obs_gap, churn_window, name)
    results[name] = {"data": cust, "rate": rate, "obs_gap": obs_gap, "window": churn_window}

# Pick the most balanced definition for deep analysis
best_def = min(results.items(), key=lambda x: abs(x[1]["rate"] - 0.5))
print(f"\n>>> Using '{best_def[0]}' for deep analysis (most balanced)")
cust_df = best_def[1]["data"]

# ============================================================
# FEATURE ENGINEERING
# ============================================================
print("\n" + "="*60)
print("BUILDING COMPREHENSIVE FEATURES")
print("="*60)

observation_end = snapshot_date - timedelta(days=best_def[1]["obs_gap"])
df_obs = df[df["order_datetime"] <= observation_end].copy()

# Rebuild with more features
cust_full = df_obs.groupby("customer_id").agg(
    last_purchase=("order_datetime", "max"),
    first_purchase=("order_datetime", "min"),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum"),
    avg_revenue=("revenue", "mean"),
    total_quantity=("quantity", "sum"),
    avg_quantity=("quantity", "mean"),
    num_returns=("is_returned", lambda x: x.sum() if "is_returned" in df_obs.columns else 0),
    avg_discount=("discount_percentage", "mean"),
    is_loyalty=("is_loyalty_member", lambda x: x.max() if "is_loyalty_member" in df_obs.columns else 0),
).reset_index()

# Time-based features
cust_full["days_since_last"] = (observation_end - cust_full["last_purchase"]).dt.days
cust_full["tenure_days"] = (cust_full["last_purchase"] - cust_full["first_purchase"]).dt.days
cust_full["avg_order_value"] = cust_full["monetary"] / cust_full["frequency"]
cust_full["purchase_frequency"] = cust_full["frequency"] / cust_full["tenure_days"].replace(0, 1)
cust_full["return_rate"] = cust_full["num_returns"] / cust_full["frequency"]

# Purchase pattern features
for idx, row in cust_full.iterrows():
    cid = row["customer_id"]
    cust_txns = df_obs[df_obs["customer_id"] == cid]["order_datetime"].sort_values()
    
    if len(cust_txns) >= 3:
        # Purchase intervals
        intervals = cust_txns.diff().dt.days.dropna()
        cust_full.loc[idx, "avg_purchase_interval"] = intervals.mean()
        cust_full.loc[idx, "std_purchase_interval"] = intervals.std()
        cust_full.loc[idx, "max_gap_between_purchases"] = intervals.max()
        
        # Recency trend (last interval vs average)
        last_interval = (observation_end - cust_txns.iloc[-1]).days
        cust_full.loc[idx, "recency_vs_avg_interval"] = last_interval / max(intervals.mean(), 1)
        
        # Acceleration (recent purchases vs early purchases)
        mid_point = len(cust_txns) // 2
        recent_freq = len(cust_txns[mid_point:])
        early_freq = len(cust_txns[:mid_point])
        cust_full.loc[idx, "purchase_acceleration"] = (recent_freq - early_freq) / max(early_freq, 1)
    else:
        cust_full.loc[idx, "avg_purchase_interval"] = cust_full.loc[idx, "tenure_days"]
        cust_full.loc[idx, "std_purchase_interval"] = 0
        cust_full.loc[idx, "max_gap_between_purchases"] = cust_full.loc[idx, "tenure_days"]
        cust_full.loc[idx, "recency_vs_avg_interval"] = 1
        cust_full.loc[idx, "purchase_acceleration"] = 0

cust_full = cust_full.fillna(0)

# Add churn labels
cust_full = cust_full.merge(cust_df[["customer_id", "churn"]], on="customer_id", how="inner")

# Filter to customers with 2+ purchases
cust_full = cust_full[cust_full["frequency"] >= 2]

print(f"\nFinal dataset: {len(cust_full):,} customers")
print(f"Features: {cust_full.shape[1]} columns")
print(f"Churn rate: {cust_full['churn'].mean():.1%}")

# ============================================================
# DISTRIBUTION ANALYSIS: CHURNERS VS ACTIVE
# ============================================================
print("\n" + "="*60)
print("FEATURE DISTRIBUTIONS: CHURNERS VS ACTIVE")
print("="*60)

numeric_features = [
    "frequency", "monetary", "avg_order_value", "tenure_days",
    "days_since_last", "purchase_frequency", "avg_purchase_interval",
    "std_purchase_interval", "max_gap_between_purchases", 
    "recency_vs_avg_interval", "purchase_acceleration",
    "return_rate", "avg_discount", "is_loyalty"
]

# Remove features not in dataset
numeric_features = [f for f in numeric_features if f in cust_full.columns]

fig, axes = plt.subplots(5, 3, figsize=(18, 20))
axes = axes.flatten()
# Convert boolean to integer and ensure numeric types
for f in numeric_features:
    if f in cust_full.columns:
        if cust_full[f].dtype == bool:
            cust_full[f] = cust_full[f].astype(int)
        cust_full[f] = pd.to_numeric(cust_full[f], errors="coerce")

for idx, feature in enumerate(numeric_features):
    if idx >= len(axes):
        break
    
    ax = axes[idx]
    
    # Plot distributions
    churned = cust_full[cust_full["churn"] == 1][feature]
    active = cust_full[cust_full["churn"] == 0][feature]
    
    # Skip non-numeric or constant columns
    if cust_full[feature].nunique() <= 1 or not np.issubdtype(cust_full[feature].dtype, np.number):
        continue
    q_low, q_high = cust_full[feature].quantile([0.01, 0.99])
    churned_plot = churned[(churned >= q_low) & (churned <= q_high)]
    active_plot = active[(active >= q_low) & (active <= q_high)]
    
    ax.hist([active_plot, churned_plot], bins=30, alpha=0.6, label=["Active", "Churned"])
    ax.set_title(f"{feature}", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

# Remove empty subplots
for idx in range(len(numeric_features), len(axes)):
    fig.delaxes(axes[idx])

plt.tight_layout()
plt.savefig("outputs/churn_eda_distributions.png", dpi=150, bbox_inches="tight")
print("\nSaved: outputs/churn_eda_distributions.png")
plt.close()

# ============================================================
# STATISTICAL TESTS: FEATURE SEPARATION
# ============================================================
print("\n" + "="*60)
print("STATISTICAL SIGNIFICANCE TESTS")
print("="*60)

from scipy.stats import mannwhitneyu, ks_2samp

separation_scores = []

for feature in numeric_features:
    churned = cust_full[cust_full["churn"] == 1][feature].dropna()
    active = cust_full[cust_full["churn"] == 0][feature].dropna()
    
    # Mann-Whitney U test (non-parametric)
    stat, p_value = mannwhitneyu(churned, active, alternative="two-sided")
    
    # Kolmogorov-Smirnov test (distribution difference)
    ks_stat, ks_p = ks_2samp(churned, active)
    
    # Effect size (Cohen's d)
    mean_diff = churned.mean() - active.mean()
    pooled_std = np.sqrt((churned.std()**2 + active.std()**2) / 2)
    cohens_d = mean_diff / pooled_std if pooled_std > 0 else 0
    
    # Mean difference percentage
    pct_diff = (churned.mean() - active.mean()) / active.mean() * 100 if active.mean() != 0 else 0
    
    separation_scores.append({
        "feature": feature,
        "churned_mean": churned.mean(),
        "active_mean": active.mean(),
        "pct_diff": pct_diff,
        "cohens_d": cohens_d,
        "mann_whitney_p": p_value,
        "ks_statistic": ks_stat,
        "ks_p_value": ks_p,
        "significant": "YES" if p_value < 0.05 else "NO"
    })

sep_df = pd.DataFrame(separation_scores).sort_values("cohens_d", ascending=False, key=abs)
sep_df.to_csv("outputs/churn_feature_separation.csv", index=False)

print("\nTop 10 features by effect size (Cohen's d):")
print(sep_df.head(10).to_string(index=False))

print("\n\nInterpretation:")
print("  - Cohen's d: |0.2|=small, |0.5|=medium, |0.8|=large effect")
print("  - p < 0.05: Statistically significant difference")
print("  - pct_diff: % difference in means between churned and active")

# ============================================================
# CORRELATION MATRIX
# ============================================================
print("\n" + "="*60)
print("FEATURE CORRELATIONS WITH CHURN")
print("="*60)

# Calculate correlations with churn
correlations = []
for feature in numeric_features:
    corr = cust_full[[feature, "churn"]].corr().iloc[0, 1]
    correlations.append({"feature": feature, "correlation": corr})

corr_df = pd.DataFrame(correlations).sort_values("correlation", ascending=False, key=abs)
print("\nFeature correlations with churn:")
print(corr_df.to_string(index=False))

# Plot correlation bar chart
fig, ax = plt.subplots(figsize=(10, 8))
colors = ["red" if x < 0 else "green" for x in corr_df["correlation"]]
ax.barh(range(len(corr_df)), corr_df["correlation"], color=colors, alpha=0.6)
ax.set_yticks(range(len(corr_df)))
ax.set_yticklabels(corr_df["feature"])
ax.set_xlabel("Correlation with Churn")
ax.set_title("Feature Correlations with Churn")
ax.axvline(x=0, color="black", linestyle="--", linewidth=0.8)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("outputs/churn_correlations.png", dpi=150, bbox_inches="tight")
print("\nSaved: outputs/churn_correlations.png")
plt.close()

# ============================================================
# KEY INSIGHTS & DIAGNOSTICS
# ============================================================
print("\n" + "="*60)
print("KEY DIAGNOSTIC INSIGHTS")
print("="*60)

# Find strongest predictors
strong_features = sep_df[abs(sep_df["cohens_d"]) > 0.3]
significant_features = sep_df[sep_df["mann_whitney_p"] < 0.05]

print(f"\n1. FEATURE QUALITY:")
print(f"   - Features with large effect size (|d| > 0.3): {len(strong_features)}")
print(f"   - Statistically significant features (p < 0.05): {len(significant_features)}")

if len(strong_features) == 0:
    print("\n   ⚠️  WARNING: NO features have strong separation!")
    print("   → This explains why your model gets AUC ~0.5")
    print("   → Churners and active customers look IDENTICAL in your data")

print(f"\n2. CHURN DEFINITION:")
print(f"   - Current definition: {best_def[1]['obs_gap']}d gap, {best_def[1]['window']}d window")
print(f"   - Churn rate: {best_def[1]['rate']:.1%}")

avg_purchase_gap = cust_full["avg_purchase_interval"].median()
print(f"   - Median purchase interval: {avg_purchase_gap:.0f} days")

if best_def[1]["window"] < avg_purchase_gap * 2:
    print(f"\n   ⚠️  WARNING: Churn window ({best_def[1]['window']}d) is too short!")
    print(f"   → Should be at least 2x median purchase interval ({avg_purchase_gap*2:.0f}d)")
    print(f"   → You're labeling normal purchase cycles as 'churn'")

# ============================================================
# RECOMMENDATIONS
# ============================================================
print("\n" + "="*60)
print("RECOMMENDATIONS")
print("="*60)

max_cohens = sep_df["cohens_d"].abs().max()
max_corr = corr_df["correlation"].abs().max()

if max_cohens < 0.2 and max_corr < 0.1:
    print("\n❌ CRITICAL: Your data CANNOT predict churn")
    print("\nReasons:")
    print("  1. No behavioral difference between churners and active customers")
    print("  2. Churn might be driven by external factors not in this data:")
    print("     - Competitor offers")
    print("     - Life events (moved, changed job)")
    print("     - Product quality issues")
    print("     - Customer service experiences")
    print("\nWhat you MUST do:")
    print("  → Collect additional data: support tickets, emails, website behavior")
    print("  → Or redefine churn as a business metric you CAN predict")
    print("  → Consider rule-based approach instead of ML")

elif max_cohens < 0.5:
    print("\n⚠️  WARNING: Weak predictive signals")
    print("\nYour model will struggle but might achieve AUC 0.55-0.65")
    print("\nWhat to try:")
    print("  1. Feature engineering:")
    print("     - Interaction terms (e.g., recency * frequency)")
    print("     - Time-based aggregations (last 30d vs last 90d)")
    print("     - Behavioral change detection")
    print("  2. Redefine churn:")
    recommend_window = int(avg_purchase_gap * 3)
    print(f"     - Use {recommend_window}d window (3x median interval)")
    print("  3. Use simpler model (Logistic Regression) for interpretability")

else:
    print("\n✅ You have predictive signals!")
    print(f"\nStrongest features (|Cohen's d| > 0.3):")
    for _, row in strong_features.head(5).iterrows():
        print(f"  - {row['feature']}: d={row['cohens_d']:.2f}, p={row['mann_whitney_p']:.4f}")
    
    print("\nWhat to do:")
    print("  1. Focus on these features in your model")
    print("  2. Try feature combinations and interactions")
    print("  3. Use ensemble methods (RF, GBM, XGBoost)")
    print("  4. Tune classification threshold (try 0.3-0.4 instead of 0.5)")

top_features = sep_df.query("significant == 'YES'").head(5)
print("\nTop statistically significant features:")
for _, row in top_features.iterrows():
    print(f"  • {row['feature']} → Cohen’s d={row['cohens_d']:.2f}, p={row['mann_whitney_p']:.4f}")

print("\n" + "="*60)
print("DIAGNOSTIC COMPLETE")
print("="*60)
print("\nGenerated files:")
print("  - outputs/churn_eda_distributions.png")
print("  - outputs/churn_correlations.png")
print("  - outputs/churn_feature_separation.csv")
print("\nReview these files to understand WHY churn prediction is failing!")