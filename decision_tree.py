"""
Decision Tree Classifier - Customer Campaign Response Prediction
Dataset: Customer Personality Analysis (Marketing Campaign)
Target: Response (1 = accepted campaign, 0 = did not accept)

This script:
1. Loads and preprocesses the dataset
2. Trains a Decision Tree classifier
3. Evaluates with Accuracy, Precision, Recall, F1-Score
4. Generates Confusion Matrix, Feature Importance, and Scatter charts
5. Outputs results as JSON for the website
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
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
print("DECISION TREE — Campaign Response Prediction")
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

# ===================== 4. TRAIN DECISION TREE =====================
model = DecisionTreeClassifier(
    max_depth=5,              # Prevent overfitting
    min_samples_split=20,     # Minimum samples to split a node
    min_samples_leaf=10,      # Minimum samples in a leaf
    class_weight='balanced',  # Handle class imbalance
    random_state=42
)
model.fit(X_train, y_train)
print("\nModel trained successfully!")

# ===================== 5. PREDICTIONS =====================
y_pred = model.predict(X_test)

# ===================== 6. EVALUATION METRICS =====================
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

# ===================== 7. CONFUSION MATRIX =====================
cm = confusion_matrix(y_test, y_pred)
print(f"Confusion Matrix:\n{cm}")

# ===================== 8. FEATURE IMPORTANCE =====================
importance_df = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': model.feature_importances_
}).sort_values('Importance', ascending=False)

print(f"\nFeature Importance (top 10):")
for _, row in importance_df.head(10).iterrows():
    print(f"  {row['Feature']:25s} {row['Importance']:.4f}")

print(f"\nTree depth: {model.get_depth()}")
print(f"Number of leaves: {model.get_n_leaves()}")

# ===================== 9. GENERATE CHARTS =====================
output_dir = os.path.dirname(__file__)

# --- Confusion Matrix ---
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Oranges',
            xticklabels=['No Response', 'Response'],
            yticklabels=['No Response', 'Response'],
            annot_kws={'size': 18}, ax=ax)
ax.set_xlabel('Predicted', fontsize=14)
ax.set_ylabel('Actual', fontsize=14)
ax.set_title('Decision Tree — Confusion Matrix', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'dt_confusion_matrix.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: dt_confusion_matrix.png")

# --- Feature Importance ---
top10 = importance_df.head(10)
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(top10)), top10['Importance'].values, color='#f59e0b')
ax.set_yticks(range(len(top10)))
ax.set_yticklabels(top10['Feature'].values, fontsize=11)
ax.set_xlabel('Importance Score', fontsize=13)
ax.set_title('Decision Tree — Top 10 Feature Importance', fontsize=15, fontweight='bold')
ax.invert_yaxis()
for bar, val in zip(bars, top10['Importance'].values):
    ax.text(val + 0.005, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'dt_feature_importance.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: dt_feature_importance.png")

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
ax.set_title('Decision Tree — Income vs Total Spend (Predictions)', fontsize=15, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'dt_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: dt_scatter.png")

# ===================== 10. SCATTER DATA FOR WEBSITE JS =====================
# Sample scatter data for Chart.js (subsample to keep it lightweight)
np.random.seed(42)
sample_idx = np.random.choice(len(X_test), min(200, len(X_test)), replace=False)
scatter_data = []
for i in sample_idx:
    idx = X_test.index[i]
    scatter_data.append({
        'x': float(X_test.iloc[i]['Income']),
        'y': float(X_test.iloc[i]['MntTotal']),
        'actual': int(y_test.iloc[i]),
        'predicted': int(y_pred[i])
    })

# ===================== 11. SAVE RESULTS =====================
results = {
    'accuracy': round(accuracy * 100, 1),
    'precision': round(precision * 100, 1),
    'recall': round(recall * 100, 1),
    'f1_score': round(f1 * 100, 1),
    'confusion_matrix': cm.tolist(),
    'feature_importance': {
        'labels': importance_df['Feature'].tolist(),
        'values': [round(v, 4) for v in importance_df['Importance'].tolist()]
    },
    'scatter_data': scatter_data,
    'tree_depth': int(model.get_depth()),
    'n_leaves': int(model.get_n_leaves()),
    'train_size': int(X_train.shape[0]),
    'test_size': int(X_test.shape[0]),
}

with open(os.path.join(output_dir, 'dt_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: dt_results.json")
print(f"\n{'='*60}")
print("ALL DONE! Decision Tree results saved to ML_CIA$ folder.")
print(f"{'='*60}")
