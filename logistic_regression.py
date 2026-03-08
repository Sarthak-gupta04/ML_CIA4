"""
Logistic Regression - Customer Campaign Response Prediction
Dataset: Customer Personality Analysis (Marketing Campaign)
Target: Response (1 = accepted campaign, 0 = did not accept)

This script:
1. Loads and preprocesses the dataset
2. Trains a Logistic Regression model
3. Evaluates with Accuracy, Precision, Recall, F1-Score
4. Generates Confusion Matrix and Feature Importance charts
5. Outputs results as JSON for the website
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os

# ===================== 1. LOAD DATA =====================
print("=" * 60)
print("LOGISTIC REGRESSION — Campaign Response Prediction")
print("=" * 60)

df = pd.read_csv(os.path.join(os.path.dirname(__file__), 'marketing_campaign.csv'))
print(f"\nDataset shape: {df.shape}")
print(f"Target variable: 'Response'")
print(f"Response distribution:\n{df['Response'].value_counts()}")

# ===================== 2. FEATURE SELECTION =====================
# Select meaningful features for predicting campaign response
feature_cols = [
    'Income', 'Recency', 'MntWines', 'MntFruits', 'MntMeatProducts',
    'MntFishProducts', 'MntSweetProducts', 'MntGoldProds',
    'NumDealsPurchases', 'NumWebPurchases', 'NumCatalogPurchases',
    'NumStorePurchases', 'NumWebVisitsMonth', 'Age', 'MntTotal',
    'Kidhome', 'Teenhome'
]

X = df[feature_cols]
y = df['Response']

print(f"\nFeatures used ({len(feature_cols)}): {feature_cols}")
print(f"Class balance: {dict(y.value_counts())}")

# ===================== 3. TRAIN-TEST SPLIT =====================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\nTrain set: {X_train.shape[0]} samples")
print(f"Test set: {X_test.shape[0]} samples")

# ===================== 4. FEATURE SCALING =====================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ===================== 5. TRAIN LOGISTIC REGRESSION =====================
model = LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight='balanced'  # Handle imbalanced classes (85% vs 15%)
)
model.fit(X_train_scaled, y_train)
print("\nModel trained successfully!")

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
print(f"\nConfusion Matrix:")
print(cm)

# ===================== 9. FEATURE IMPORTANCE (COEFFICIENTS) =====================
coef_df = pd.DataFrame({
    'Feature': feature_cols,
    'Coefficient': model.coef_[0]
}).sort_values('Coefficient', key=abs, ascending=False)

print(f"\nTop Feature Coefficients:")
print(coef_df.to_string(index=False))

# ===================== 10. GENERATE CHARTS =====================
output_dir = os.path.dirname(__file__)

# --- Confusion Matrix Heatmap ---
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['No Response', 'Response'],
            yticklabels=['No Response', 'Response'],
            annot_kws={'size': 18}, ax=ax)
ax.set_xlabel('Predicted', fontsize=14)
ax.set_ylabel('Actual', fontsize=14)
ax.set_title('Logistic Regression — Confusion Matrix', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'lr_confusion_matrix.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved: lr_confusion_matrix.png")

# --- Feature Importance Bar Chart ---
top_features = coef_df.head(10)
colors = ['#ef4444' if c < 0 else '#22c55e' for c in top_features['Coefficient']]

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(top_features)), top_features['Coefficient'].values, color=colors)
ax.set_yticks(range(len(top_features)))
ax.set_yticklabels(top_features['Feature'].values, fontsize=11)
ax.set_xlabel('Coefficient Value', fontsize=13)
ax.set_title('Logistic Regression — Top 10 Feature Coefficients', fontsize=15, fontweight='bold')
ax.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
ax.invert_yaxis()

# Add value labels
for bar, val in zip(bars, top_features['Coefficient'].values):
    ax.text(val + (0.02 if val >= 0 else -0.02), bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center', ha='left' if val >= 0 else 'right',
            fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'lr_feature_importance.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: lr_feature_importance.png")

# ===================== 11. SAVE RESULTS AS JSON =====================
results = {
    'accuracy': round(accuracy * 100, 1),
    'precision': round(precision * 100, 1),
    'recall': round(recall * 100, 1),
    'f1_score': round(f1 * 100, 1),
    'confusion_matrix': cm.tolist(),
    'feature_importance': {
        'labels': coef_df['Feature'].tolist(),
        'values': [round(v, 4) for v in coef_df['Coefficient'].tolist()]
    },
    'train_size': int(X_train.shape[0]),
    'test_size': int(X_test.shape[0]),
    'class_balance': {'no_response': int((y == 0).sum()), 'response': int((y == 1).sum())}
}

with open(os.path.join(output_dir, 'lr_results.json'), 'w') as f:
    json.dump(results, f, indent=2)

print("\nSaved: lr_results.json")
print(f"\n{'='*60}")
print("ALL DONE! Results saved to ML_CIA$ folder.")
print(f"{'='*60}")
