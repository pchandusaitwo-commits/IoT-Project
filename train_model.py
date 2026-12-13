import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

df = pd.read_csv("iot_dataset.csv")

X = df.drop(columns=["label"])
y = df["label"]

constant_columns = [
    col for col in X.columns
    if X[col].nunique() <= 1
]

X = X.drop(columns=constant_columns)

print("Removed features:", constant_columns)
print("Selected features:", X.columns.tolist())

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    max_depth=10,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

importance = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=False)

print("\nFeature Importance:")
print(importance)

joblib.dump(
    {
        "model": model,
        "features": X.columns.tolist()
    },
    "ids_model.joblib"
)

print("\nModel saved successfully")