"""
Hierarchical (Agglomerative) Clustering - Customer Segmentation
Dataset: Customer Personality Analysis (Marketing Campaign)

This script:
1. Runs Agglomerative Clustering with Ward's linkage
2. Generates dendrogram visualization
3. Compares clusters with K-Means results
4. Profiles each cluster
5. Generates scatter chart and outputs JSON
"""

import pandas as pd
import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from scipy.cluster.hierarchy import dendrogram, linkage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
import os

# ===================== 1. LOAD DATA =====================
print("=" * 60)
print("HIERARCHICAL CLUSTERING — Customer Segmentation")
print("=" * 60)

df = pd.read_csv(os.path.join(os.path.dirname(__file__), 'marketing_campaign.csv'))
print(f"\nDataset shape: {df.shape}")

# ===================== 2. FEATURE SELECTION =====================
feature_cols = [
    'Income', 'Recency', 'MntWines', 'MntFruits', 'MntMeatProducts',
    'MntFishProducts', 'MntSweetProducts', 'MntGoldProds',
    'NumDealsPurchases', 'NumWebPurchases', 'NumCatalogPurchases',
    'NumStorePurchases', 'NumWebVisitsMonth', 'MntTotal'
]

X = df[feature_cols].copy()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print(f"Features: {len(feature_cols)}, standardized")

# ===================== 3. DENDROGRAM =====================
print("\nComputing linkage matrix (Ward's method)...")
# Use a subsample for dendrogram (full 2205 is too dense)
np.random.seed(42)
sub_idx = np.random.choice(len(X_scaled), 500, replace=False)
Z = linkage(X_scaled[sub_idx], method='ward')

fig, ax = plt.subplots(figsize=(14, 6))
dendrogram(Z, truncate_mode='level', p=5, leaf_rotation=90,
           leaf_font_size=10, ax=ax,
           color_threshold=60,
           above_threshold_color='#6366f1')
ax.set_xlabel('Customers (truncated)', fontsize=12)
ax.set_ylabel('Distance (Ward)', fontsize=12)
ax.set_title('Agglomerative Clustering — Dendrogram', fontsize=15, fontweight='bold')
ax.axhline(y=60, color='red', linestyle='--', alpha=0.7, label='Cut at 4 clusters')
ax.legend()
plt.tight_layout()
output_dir = os.path.dirname(__file__)
plt.savefig(os.path.join(output_dir, 'hc_dendrogram.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: hc_dendrogram.png")

# ===================== 4. AGGLOMERATIVE CLUSTERING =====================
n_clusters = 4  # Match K-Means for comparison
print(f"\nRunning Agglomerative Clustering (n_clusters={n_clusters})...")
hc = AgglomerativeClustering(n_clusters=n_clusters, linkage='ward')
hc_labels = hc.fit_predict(X_scaled)
df['HC_Cluster'] = hc_labels

hc_silhouette = silhouette_score(X_scaled, hc_labels)
print(f"Silhouette Score: {hc_silhouette:.4f}")

# ===================== 5. CLUSTER PROFILES =====================
print(f"\n{'='*60}")
print("HIERARCHICAL CLUSTER PROFILES:")
print(f"{'='*60}")

cluster_profiles = []
for c in range(n_clusters):
    mask = df['HC_Cluster'] == c
    count = int(mask.sum())
    profile = {
        'cluster': c,
        'count': count,
        'avg_income': round(float(df.loc[mask, 'Income'].mean()), 0),
        'avg_total_spend': round(float(df.loc[mask, 'MntTotal'].mean()), 0),
        'avg_wines': round(float(df.loc[mask, 'MntWines'].mean()), 0),
        'avg_meat': round(float(df.loc[mask, 'MntMeatProducts'].mean()), 0),
        'avg_recency': round(float(df.loc[mask, 'Recency'].mean()), 1),
        'response_rate': round(float(df.loc[mask, 'Response'].mean()) * 100, 1),
    }
    cluster_profiles.append(profile)
    print(f"\nCluster {c} ({count} customers):")
    print(f"  Avg Income:      ${profile['avg_income']:,.0f}")
    print(f"  Avg Total Spend: ${profile['avg_total_spend']:,.0f}")
    print(f"  Response Rate:   {profile['response_rate']}%")

# ===================== 6. SCATTER PLOT =====================
fig, ax = plt.subplots(figsize=(10, 7))
colors = ['#6366f1', '#f59e0b', '#10b981', '#ef4444']
for c in range(n_clusters):
    mask = df['HC_Cluster'] == c
    ax.scatter(df.loc[mask, 'Income'], df.loc[mask, 'MntTotal'],
               c=colors[c], alpha=0.5, label=f'Cluster {c}', s=30)
ax.set_xlabel('Income ($)', fontsize=13)
ax.set_ylabel('Total Spending (MntTotal)', fontsize=13)
ax.set_title('Hierarchical Clusters — Income vs Total Spend', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'hc_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: hc_scatter.png")

# ===================== 7. SCATTER DATA FOR WEBSITE =====================
np.random.seed(42)
sample_idx = np.random.choice(len(df), min(300, len(df)), replace=False)
scatter_data = []
for i in sample_idx:
    scatter_data.append({
        'x': round(float(df.iloc[i]['Income'])),
        'y': round(float(df.iloc[i]['MntTotal'])),
        'cluster': int(df.iloc[i]['HC_Cluster'])
    })

# ===================== 8. COMPARISON WITH K-MEANS =====================
# Load K-Means results if available
km_comparison = None
km_path = os.path.join(output_dir, 'km_results.json')
if os.path.exists(km_path):
    with open(km_path) as f:
        km_data = json.load(f)
    km_comparison = {
        'km_silhouette': km_data['silhouette_score'],
        'hc_silhouette': round(float(hc_silhouette), 4),
        'km_k': km_data['optimal_k'],
        'hc_k': n_clusters,
    }
    print(f"\nComparison: K-Means Silhouette={km_data['silhouette_score']:.4f} vs HC Silhouette={hc_silhouette:.4f}")

# ===================== 9. SAVE RESULTS =====================
results = {
    'n_clusters': n_clusters,
    'silhouette_score': round(float(hc_silhouette), 4),
    'cluster_profiles': cluster_profiles,
    'scatter_data': scatter_data,
    'comparison': km_comparison,
    'n_samples': len(df),
}

with open(os.path.join(output_dir, 'hc_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: hc_results.json")
print(f"\n{'='*60}")
print("ALL DONE! Hierarchical Clustering results saved.")
print(f"{'='*60}")
