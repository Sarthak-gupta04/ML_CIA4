"""
Principal Component Analysis (PCA) - Dimensionality Reduction
Dataset: Customer Personality Analysis (Marketing Campaign)

This script:
1. Applies PCA to reduce 14 features to principal components
2. Analyzes explained variance by each component
3. Visualizes 2D PCA projection colored by K-Means clusters
4. Shows feature loadings (which features drive each PC)
5. Outputs results as JSON for the website
"""

import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
import os

# ===================== 1. LOAD DATA =====================
print("=" * 60)
print("PCA — Dimensionality Reduction")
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

# ===================== 3. PCA — ALL COMPONENTS =====================
pca_full = PCA()
pca_full.fit(X_scaled)

explained = pca_full.explained_variance_ratio_
cumulative = np.cumsum(explained)

print(f"\nExplained Variance by Component:")
for i, (ev, cv) in enumerate(zip(explained, cumulative)):
    marker = " <-- 95% reached" if cv >= 0.95 and (i == 0 or cumulative[i-1] < 0.95) else ""
    print(f"  PC{i+1}: {ev*100:.1f}% (cumulative: {cv*100:.1f}%){marker}")

# Find number of components for 95% variance
n_components_95 = int(np.argmax(cumulative >= 0.95) + 1)
print(f"\nComponents needed for 95% variance: {n_components_95}")

# ===================== 4. PCA — 2D PROJECTION =====================
pca_2d = PCA(n_components=2)
X_pca = pca_2d.fit_transform(X_scaled)

print(f"\n2D PCA captures: {pca_2d.explained_variance_ratio_.sum()*100:.1f}% variance")
print(f"  PC1: {pca_2d.explained_variance_ratio_[0]*100:.1f}%")
print(f"  PC2: {pca_2d.explained_variance_ratio_[1]*100:.1f}%")

# ===================== 5. K-MEANS ON PCA SPACE =====================
# Use K=4 clusters (same as our K-Means results)
km = KMeans(n_clusters=4, random_state=42, n_init=10)
pca_clusters = km.fit_predict(X_pca)
df['PCA_Cluster'] = pca_clusters

# ===================== 6. FEATURE LOADINGS =====================
loadings = pd.DataFrame(
    pca_2d.components_.T,
    columns=['PC1', 'PC2'],
    index=feature_cols
)

print(f"\nTop Feature Loadings:")
print("  PC1 top contributors:")
pc1_sorted = loadings['PC1'].abs().sort_values(ascending=False)
for feat in pc1_sorted.head(5).index:
    print(f"    {feat:25s} {loadings.loc[feat, 'PC1']:+.4f}")

print("  PC2 top contributors:")
pc2_sorted = loadings['PC2'].abs().sort_values(ascending=False)
for feat in pc2_sorted.head(5).index:
    print(f"    {feat:25s} {loadings.loc[feat, 'PC2']:+.4f}")

# ===================== 7. GENERATE CHARTS =====================
output_dir = os.path.dirname(__file__)

# --- Explained Variance Bar ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].bar(range(1, len(explained)+1), explained * 100, color='#10b981', alpha=0.7)
axes[0].set_xlabel('Principal Component', fontsize=12)
axes[0].set_ylabel('Explained Variance (%)', fontsize=12)
axes[0].set_title('Individual Explained Variance', fontsize=14, fontweight='bold')
axes[0].set_xticks(range(1, len(explained)+1))

axes[1].plot(range(1, len(cumulative)+1), cumulative * 100, 'go-', linewidth=2, markersize=6)
axes[1].axhline(y=95, color='red', linestyle='--', alpha=0.7, label='95% threshold')
axes[1].axvline(x=n_components_95, color='red', linestyle='--', alpha=0.3)
axes[1].set_xlabel('Number of Components', fontsize=12)
axes[1].set_ylabel('Cumulative Variance (%)', fontsize=12)
axes[1].set_title('Cumulative Explained Variance', fontsize=14, fontweight='bold')
axes[1].set_xticks(range(1, len(cumulative)+1))
axes[1].legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'pca_variance.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: pca_variance.png")

# --- PCA Scatter (2D projection colored by cluster) ---
fig, ax = plt.subplots(figsize=(10, 7))
colors = ['#6366f1', '#f59e0b', '#10b981', '#ef4444']
for c in range(4):
    mask = pca_clusters == c
    ax.scatter(X_pca[mask, 0], X_pca[mask, 1],
               c=colors[c], alpha=0.5, label=f'Cluster {c}', s=30)
ax.set_xlabel(f'PC1 ({pca_2d.explained_variance_ratio_[0]*100:.1f}%)', fontsize=13)
ax.set_ylabel(f'PC2 ({pca_2d.explained_variance_ratio_[1]*100:.1f}%)', fontsize=13)
ax.set_title('PCA 2D Projection — Customer Clusters', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'pca_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: pca_scatter.png")

# --- Feature Loadings Biplot ---
fig, ax = plt.subplots(figsize=(10, 7))
for c in range(4):
    mask = pca_clusters == c
    ax.scatter(X_pca[mask, 0], X_pca[mask, 1], c=colors[c], alpha=0.2, s=15)

# Plot loading vectors
for i, feat in enumerate(feature_cols):
    ax.annotate('', xy=(loadings.iloc[i, 0]*6, loadings.iloc[i, 1]*6),
                xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='#ef4444', lw=1.5))
    ax.text(loadings.iloc[i, 0]*6.5, loadings.iloc[i, 1]*6.5,
            feat, fontsize=7, ha='center', color='#ef4444', fontweight='bold')
ax.set_xlabel(f'PC1 ({pca_2d.explained_variance_ratio_[0]*100:.1f}%)', fontsize=12)
ax.set_ylabel(f'PC2 ({pca_2d.explained_variance_ratio_[1]*100:.1f}%)', fontsize=12)
ax.set_title('PCA Biplot — Feature Loadings', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'pca_biplot.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: pca_biplot.png")

# ===================== 8. SCATTER DATA FOR WEBSITE =====================
np.random.seed(42)
sample_idx = np.random.choice(len(X_pca), min(300, len(X_pca)), replace=False)
pca_scatter_data = []
for i in sample_idx:
    pca_scatter_data.append({
        'x': round(float(X_pca[i, 0]), 2),
        'y': round(float(X_pca[i, 1]), 2),
        'cluster': int(pca_clusters[i])
    })

# ===================== 9. SAVE RESULTS =====================
results = {
    'explained_variance': [round(float(v), 4) for v in explained],
    'cumulative_variance': [round(float(v), 4) for v in cumulative],
    'n_components_95': n_components_95,
    'pc1_variance': round(float(pca_2d.explained_variance_ratio_[0]) * 100, 1),
    'pc2_variance': round(float(pca_2d.explained_variance_ratio_[1]) * 100, 1),
    'total_2d_variance': round(float(pca_2d.explained_variance_ratio_.sum()) * 100, 1),
    'loadings': {
        'features': feature_cols,
        'pc1': [round(float(v), 4) for v in loadings['PC1'].values],
        'pc2': [round(float(v), 4) for v in loadings['PC2'].values],
    },
    'scatter_data': pca_scatter_data,
    'n_features': len(feature_cols),
}

with open(os.path.join(output_dir, 'pca_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: pca_results.json")
print(f"\n{'='*60}")
print("ALL DONE! PCA results saved to ML_CIA$ folder.")
print(f"{'='*60}")
