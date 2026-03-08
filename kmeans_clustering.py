"""
K-Means Clustering - Customer Segmentation
Dataset: Customer Personality Analysis (Marketing Campaign)
Features: Income, Recency, All spending categories, Purchase channels

This script:
1. Loads and preprocesses the dataset
2. Runs Elbow Method to find optimal K
3. Computes Silhouette Scores for K=2..10
4. Trains K-Means with optimal K
5. Generates cluster scatter plot, elbow chart, silhouette chart
6. Profiles each cluster (mean Income, Spend, etc.)
7. Outputs results as JSON for the website
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os

# ===================== 1. LOAD DATA =====================
print("=" * 60)
print("K-MEANS CLUSTERING — Customer Segmentation")
print("=" * 60)

df = pd.read_csv(os.path.join(os.path.dirname(__file__), 'marketing_campaign.csv'))
print(f"\nDataset shape: {df.shape}")

# ===================== 2. FEATURE SELECTION =====================
# Use spending and behavioral features for clustering
feature_cols = [
    'Income', 'Recency', 'MntWines', 'MntFruits', 'MntMeatProducts',
    'MntFishProducts', 'MntSweetProducts', 'MntGoldProds',
    'NumDealsPurchases', 'NumWebPurchases', 'NumCatalogPurchases',
    'NumStorePurchases', 'NumWebVisitsMonth', 'MntTotal'
]

X = df[feature_cols].copy()
print(f"Features used: {len(feature_cols)}")

# ===================== 3. STANDARDIZE =====================
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("Features standardized (mean=0, std=1)")

# ===================== 4. ELBOW METHOD =====================
print("\nRunning Elbow Method (K=1 to 10)...")
K_range = list(range(1, 11))
inertias = []
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10, max_iter=300)
    km.fit(X_scaled)
    inertias.append(float(km.inertia_))
    print(f"  K={k}: WCSS = {km.inertia_:.0f}")

# ===================== 5. SILHOUETTE SCORES =====================
print("\nComputing Silhouette Scores (K=2 to 10)...")
silhouette_scores = []
for k in range(2, 11):
    km = KMeans(n_clusters=k, random_state=42, n_init=10, max_iter=300)
    labels = km.fit_predict(X_scaled)
    score = silhouette_score(X_scaled, labels)
    silhouette_scores.append(round(float(score), 4))
    print(f"  K={k}: Silhouette = {score:.4f}")

# Find optimal K (highest silhouette)
optimal_k = silhouette_scores.index(max(silhouette_scores)) + 2
print(f"\nOptimal K by Silhouette: {optimal_k} (score = {max(silhouette_scores):.4f})")

# Use K=4 for richer customer personas (elbow bends around 3-4)
optimal_k = 4
print(f"Using K={optimal_k} for richer customer segmentation (elbow region + interpretability)")

# ===================== 6. TRAIN FINAL MODEL =====================
print(f"\nTraining K-Means with K={optimal_k}...")
final_km = KMeans(n_clusters=optimal_k, random_state=42, n_init=10, max_iter=300)
cluster_labels = final_km.fit_predict(X_scaled)
df['Cluster'] = cluster_labels

final_silhouette = silhouette_score(X_scaled, cluster_labels)
print(f"Final Silhouette Score: {final_silhouette:.4f}")

# ===================== 7. CLUSTER PROFILES =====================
print(f"\n{'='*60}")
print("CLUSTER PROFILES:")
print(f"{'='*60}")

profile_cols = ['Income', 'MntTotal', 'MntWines', 'MntMeatProducts',
                'Recency', 'NumWebPurchases', 'NumStorePurchases',
                'NumCatalogPurchases', 'NumWebVisitsMonth']

cluster_profiles = []
for c in range(optimal_k):
    mask = df['Cluster'] == c
    count = int(mask.sum())
    profile = {
        'cluster': c,
        'count': count,
        'avg_income': round(float(df.loc[mask, 'Income'].mean()), 0),
        'avg_total_spend': round(float(df.loc[mask, 'MntTotal'].mean()), 0),
        'avg_wines': round(float(df.loc[mask, 'MntWines'].mean()), 0),
        'avg_meat': round(float(df.loc[mask, 'MntMeatProducts'].mean()), 0),
        'avg_recency': round(float(df.loc[mask, 'Recency'].mean()), 1),
        'avg_web_purchases': round(float(df.loc[mask, 'NumWebPurchases'].mean()), 1),
        'avg_store_purchases': round(float(df.loc[mask, 'NumStorePurchases'].mean()), 1),
        'avg_catalog_purchases': round(float(df.loc[mask, 'NumCatalogPurchases'].mean()), 1),
        'avg_web_visits': round(float(df.loc[mask, 'NumWebVisitsMonth'].mean()), 1),
        'response_rate': round(float(df.loc[mask, 'Response'].mean()) * 100, 1),
    }
    cluster_profiles.append(profile)
    print(f"\nCluster {c} ({count} customers):")
    print(f"  Avg Income:     ${profile['avg_income']:,.0f}")
    print(f"  Avg Total Spend: ${profile['avg_total_spend']:,.0f}")
    print(f"  Avg Wines:       ${profile['avg_wines']:,.0f}")
    print(f"  Avg Meat:        ${profile['avg_meat']:,.0f}")
    print(f"  Avg Recency:     {profile['avg_recency']} days")
    print(f"  Response Rate:   {profile['response_rate']}%")

# ===================== 8. GENERATE CHARTS =====================
output_dir = os.path.dirname(__file__)

# --- Elbow Chart ---
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(K_range, inertias, 'bo-', linewidth=2, markersize=8)
ax.axvline(x=optimal_k, color='red', linestyle='--', alpha=0.7, label=f'Optimal K={optimal_k}')
ax.set_xlabel('Number of Clusters (K)', fontsize=13)
ax.set_ylabel('WCSS (Inertia)', fontsize=13)
ax.set_title('Elbow Method — Finding Optimal K', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'km_elbow.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: km_elbow.png")

# --- Silhouette Chart ---
fig, ax = plt.subplots(figsize=(8, 5))
colors = ['#f59e0b' if s != max(silhouette_scores) else '#22c55e' for s in silhouette_scores]
ax.bar(range(2, 11), silhouette_scores, color=colors)
ax.set_xlabel('Number of Clusters (K)', fontsize=13)
ax.set_ylabel('Silhouette Score', fontsize=13)
ax.set_title('Silhouette Scores by K', fontsize=15, fontweight='bold')
ax.set_xticks(range(2, 11))
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'km_silhouette.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: km_silhouette.png")

# --- Cluster Scatter Plot (Income vs MntTotal) ---
fig, ax = plt.subplots(figsize=(10, 7))
colors_list = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6']
for c in range(optimal_k):
    mask = df['Cluster'] == c
    ax.scatter(df.loc[mask, 'Income'], df.loc[mask, 'MntTotal'],
               c=colors_list[c % len(colors_list)], alpha=0.5, label=f'Cluster {c}', s=30)

# Plot centroids (inverse transform)
centers_original = scaler.inverse_transform(final_km.cluster_centers_)
income_idx = feature_cols.index('Income')
total_idx = feature_cols.index('MntTotal')
for c in range(optimal_k):
    ax.scatter(centers_original[c][income_idx], centers_original[c][total_idx],
               c='black', marker='X', s=200, edgecolors='white', linewidths=2, zorder=5)

ax.set_xlabel('Income ($)', fontsize=13)
ax.set_ylabel('Total Spending (MntTotal)', fontsize=13)
ax.set_title(f'K-Means Clusters (K={optimal_k}) — Income vs Total Spend', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'km_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: km_scatter.png")

# ===================== 9. SCATTER DATA FOR WEBSITE =====================
np.random.seed(42)
sample_idx = np.random.choice(len(df), min(300, len(df)), replace=False)
scatter_data = []
for i in sample_idx:
    scatter_data.append({
        'x': round(float(df.iloc[i]['Income'])),
        'y': round(float(df.iloc[i]['MntTotal'])),
        'cluster': int(df.iloc[i]['Cluster'])
    })

# Cluster centers in original scale
cluster_centers = []
for c in range(optimal_k):
    cluster_centers.append({
        'x': round(float(centers_original[c][income_idx])),
        'y': round(float(centers_original[c][total_idx]))
    })

# ===================== 10. SAVE RESULTS =====================
results = {
    'optimal_k': optimal_k,
    'silhouette_score': round(float(final_silhouette), 4),
    'elbow_k': K_range,
    'elbow_inertia': [round(v, 0) for v in inertias],
    'silhouette_scores': silhouette_scores,
    'cluster_profiles': cluster_profiles,
    'scatter_data': scatter_data,
    'cluster_centers': cluster_centers,
    'n_samples': len(df),
}

with open(os.path.join(output_dir, 'km_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: km_results.json")
print(f"\n{'='*60}")
print("ALL DONE! K-Means results saved to ML_CIA$ folder.")
print(f"{'='*60}")
