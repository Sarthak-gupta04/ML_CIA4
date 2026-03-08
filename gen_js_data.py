import json

with open('km_results.json') as f: km = json.load(f)
with open('hc_results.json') as f: hc = json.load(f)
with open('pca_results.json') as f: pca = json.load(f)

# KM scatter: 80 points
km_pts = km['scatter_data'][:80]
km_js = ','.join(['{x:%d,y:%d,c:%d}' % (p['x'], p['y'], p['cluster']) for p in km_pts])
print('=== KM_SCATTER ===')
print(km_js)

# HC scatter: 80 points
hc_pts = hc['scatter_data'][:80]
hc_js = ','.join(['{x:%d,y:%d,c:%d}' % (p['x'], p['y'], p['cluster']) for p in hc_pts])
print('=== HC_SCATTER ===')
print(hc_js)

# PCA scatter: 80 points
pca_pts = pca['scatter_data'][:80]
pca_js = ','.join(['{x:%.2f,y:%.2f,c:%d}' % (p['x'], p['y'], p['cluster']) for p in pca_pts])
print('=== PCA_SCATTER ===')
print(pca_js)
