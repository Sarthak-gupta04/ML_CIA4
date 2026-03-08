import json

with open('km_results.json') as f: km = json.load(f)
with open('hc_results.json') as f: hc = json.load(f)
with open('pca_results.json') as f: pca = json.load(f)

print('KM_OPTIMAL_K:', km['optimal_k'])
print('KM_SILHOUETTE:', km['silhouette_score'])
print('KM_ELBOW_INERTIA:', km['elbow_inertia'])
print('KM_SILHOUETTE_SCORES:', km['silhouette_scores'])
print('KM_CENTERS:', km['cluster_centers'])
print()

print('HC_SILHOUETTE:', hc['silhouette_score'])
print('HC_N_CLUSTERS:', hc['n_clusters'])
if hc.get('comparison'):
    print('HC_KM_SIL:', hc['comparison']['km_silhouette'])
    print('HC_HC_SIL:', hc['comparison']['hc_silhouette'])
print()

print('PCA_EXPLAINED:', pca['explained_variance'])
print('PCA_CUMULATIVE:', pca['cumulative_variance'])
print('PCA_PC1:', pca['pc1_variance'])
print('PCA_PC2:', pca['pc2_variance'])
print('PCA_N95:', pca['n_components_95'])
print()

for i, p in enumerate(km['cluster_profiles']):
    print('KM_C%d: n=%d inc=%.0f spend=%.0f wines=%.0f meat=%.0f resp=%.1f%%' % (
        i, p['count'], p['avg_income'], p['avg_total_spend'], p['avg_wines'], p['avg_meat'], p['response_rate']))

print()
for i, p in enumerate(hc['cluster_profiles']):
    print('HC_C%d: n=%d inc=%.0f spend=%.0f resp=%.1f%%' % (
        i, p['count'], p['avg_income'], p['avg_total_spend'], p['response_rate']))

# Print compact scatter data samples
print()
print('KM sample:', km['scatter_data'][:3])
print('HC sample:', hc['scatter_data'][:3])
print('PCA sample:', pca['scatter_data'][:3])
