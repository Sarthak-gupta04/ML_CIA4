"""
Random Forest Classifier - Customer Campaign Response Prediction
Dataset: Customer Personality Analysis (Marketing Campaign)
Target: Response (1 = accepted campaign, 0 = did not accept)

Advanced ensemble model that builds multiple Decision Trees and aggregates their votes.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os

# ===================== 1. LOAD DATA =====================
print("=" * 60)
print("RANDOM FOREST — Campaign Response Prediction")
print("=" * 60)

df = pd.read_csv(os.path.join(os.path.dirname(__file__), 'marketing_campaign.csv'))
print(f"\nDataset shape: {df.shape}")

# ===================== 2. FEATURE SELECTION =====================
feature_cols = [
    'Income', 'Recency', 'MntWines', 'MntFruits', 'MntMeatProducts',
    'MntFishProducts', 'MntSweetProducts', 'MntGoldProds',
    'NumDealsPurchases', 'NumWebPurchases', 'NumCatalogPurchases',
    'NumStorePurchases', 'NumWebVisitsMonth', 'Age', 'MntTotal',
    'Kidhome', 'Teenhome'
]

X = df[feature_cols]
y = df['Response']

# ===================== 3. TRAIN-TEST SPLIT =====================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train set: {X_train.shape[0]} samples")
print(f"Test set: {X_test.shape[0]} samples")

# ===================== 4. SCALE FEATURES =====================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ===================== 5. TRAIN RANDOM FOREST =====================
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    min_samples_split=15,
    min_samples_leaf=5,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)
model.fit(X_train_scaled, y_train)
print("\nRandom Forest trained successfully!")
print(f"Number of trees: {model.n_estimators}")

# ===================== 6. PREDICTIONS =====================
y_pred = model.predict(X_test_scaled)
y_prob = model.predict_proba(X_test_scaled)[:, 1]

# ===================== 7. EVALUATION METRICS =====================
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print(f"\n{'='*40}")
print("RESULTS:")
print(f"{'='*40}")
print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.1f}%)")
print(f"Precision: {precision:.4f} ({precision*100:.1f}%)")
print(f"Recall:    {recall:.4f} ({recall*100:.1f}%)")
print(f"F1-Score:  {f1:.4f} ({f1*100:.1f}%)")
print(f"\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['No Response', 'Response']))

# ===================== 8. CONFUSION MATRIX =====================
cm = confusion_matrix(y_test, y_pred)
print(f"Confusion Matrix:\n{cm}")

# ===================== 9. FEATURE IMPORTANCE =====================
importance_df = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': model.feature_importances_
}).sort_values('Importance', ascending=False)

print(f"\nFeature Importance (top 10):")
for _, row in importance_df.head(10).iterrows():
    print(f"  {row['Feature']:25s} {row['Importance']:.4f}")

# ===================== 10. OOB SCORE (if available) =====================
# Train a separate model with oob_score=True for reporting
model_oob = RandomForestClassifier(
    n_estimators=200, max_depth=8, min_samples_split=15, min_samples_leaf=5,
    class_weight='balanced', random_state=42, n_jobs=-1, oob_score=True
)
model_oob.fit(X_train_scaled, y_train)
oob_score = model_oob.oob_score_
print(f"\nOOB Score: {oob_score:.4f} ({oob_score*100:.1f}%)")

# ===================== 11. GENERATE CHARTS =====================
output_dir = os.path.dirname(__file__)

# --- Confusion Matrix ---
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Greens',
            xticklabels=['No Response', 'Response'],
            yticklabels=['No Response', 'Response'],
            annot_kws={'size': 18}, ax=ax)
ax.set_xlabel('Predicted', fontsize=14)
ax.set_ylabel('Actual', fontsize=14)
ax.set_title('Random Forest — Confusion Matrix', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'rf_confusion_matrix.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: rf_confusion_matrix.png")

# --- Feature Importance ---
top10 = importance_df.head(10)
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(top10)), top10['Importance'].values, color='#10b981')
ax.set_yticks(range(len(top10)))
ax.set_yticklabels(top10['Feature'].values, fontsize=11)
ax.set_xlabel('Importance Score', fontsize=13)
ax.set_title('Random Forest — Top 10 Feature Importance', fontsize=15, fontweight='bold')
ax.invert_yaxis()
for bar, val in zip(bars, top10['Importance'].values):
    ax.text(val + 0.003, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'rf_feature_importance.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: rf_feature_importance.png")

# --- Scatter Plot: Income vs MntTotal colored by prediction ---
fig, ax = plt.subplots(figsize=(10, 7))
correct = y_test == y_pred
ax.scatter(X_test.loc[correct & (y_test==0), 'Income'],
           X_test.loc[correct & (y_test==0), 'MntTotal'],
           c='#22c55e', alpha=0.5, label='True Negative', s=30)
ax.scatter(X_test.loc[correct & (y_test==1), 'Income'],
           X_test.loc[correct & (y_test==1), 'MntTotal'],
           c='#6366f1', alpha=0.7, label='True Positive', s=50)
ax.scatter(X_test.loc[~correct & (y_test==0), 'Income'],
           X_test.loc[~correct & (y_test==0), 'MntTotal'],
           c='#ef4444', alpha=0.7, label='False Positive', s=50, marker='x')
ax.scatter(X_test.loc[~correct & (y_test==1), 'Income'],
           X_test.loc[~correct & (y_test==1), 'MntTotal'],
           c='#f59e0b', alpha=0.7, label='False Negative', s=50, marker='x')
ax.set_xlabel('Income', fontsize=13)
ax.set_ylabel('Total Spending (MntTotal)', fontsize=13)
ax.set_title('Random Forest — Income vs Total Spend (Predictions)', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'rf_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: rf_scatter.png")

# ===================== 12. SCATTER DATA FOR WEBSITE =====================
np.random.seed(42)
sample_idx = np.random.choice(len(X_test), min(60, len(X_test)), replace=False)
scatter_data = []
for i in sample_idx:
    scatter_data.append({
        'x': round(float(X_test.iloc[i]['Income']), 0),
        'y': round(float(X_test.iloc[i]['MntTotal']), 0),
        'a': int(y_test.iloc[i]),
        'p': int(y_pred[i])
    })

# ===================== 13. SAVE RESULTS =====================
results = {
    'accuracy': round(accuracy, 4),
    'precision': round(precision, 4),
    'recall': round(recall, 4),
    'f1_score': round(f1, 4),
    'confusion_matrix': cm.tolist(),
    'feature_importance': {
        'labels': importance_df['Feature'].tolist()[:10],
        'values': [round(v, 4) for v in importance_df['Importance'].tolist()[:10]]
    },
    'scatter_data': scatter_data,
    'n_estimators': int(model.n_estimators),
    'max_depth': int(model.max_depth),
    'oob_score': round(oob_score, 4),
    'train_size': int(X_train.shape[0]),
    'test_size': int(X_test.shape[0]),
}

with open(os.path.join(output_dir, 'rf_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: rf_results.json")
print(f"\n{'='*60}")
print("ALL DONE! Random Forest results saved to ML_CIA$ folder.")
print(f"{'='*60}")
