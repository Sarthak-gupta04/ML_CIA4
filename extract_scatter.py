import json

with open('lr_scatter_data.json') as f:
    lr = json.load(f)
with open('dt_results.json') as f:
    dt = json.load(f)

# LR: take 60 representative points
types = {}
for p in lr:
    key = str(p['actual']) + str(p['predicted'])
    types.setdefault(key, []).append(p)
lr_sample = []
for k, pts in types.items():
    lr_sample.extend(pts[:20])
for p in lr_sample:
    p['x'] = round(p['x'])
    p['y'] = round(p['y'])
lr_sample = lr_sample[:60]

# DT: take 60 representative points
types2 = {}
for p in dt['scatter_data']:
    key = str(p['actual']) + str(p['predicted'])
    types2.setdefault(key, []).append(p)
dt_sample = []
for k, pts in types2.items():
    dt_sample.extend(pts[:20])
for p in dt_sample:
    p['x'] = round(p['x'])
    p['y'] = round(p['y'])
dt_sample = dt_sample[:60]

print("=== LR SCATTER ===")
print(json.dumps(lr_sample))
print("=== DT SCATTER ===")
print(json.dumps(dt_sample))
print("=== COUNTS ===")
for k, v in types.items():
    labels = {'00':'TN','01':'FP','10':'FN','11':'TP'}
    print(f"LR {labels[k]}: {len(v)}")
for k, v in types2.items():
    labels = {'00':'TN','01':'FP','10':'FN','11':'TP'}
    print(f"DT {labels[k]}: {len(v)}")
