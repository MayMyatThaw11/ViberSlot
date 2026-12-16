from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC


RANDOM_STATE = 42

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    PROJECT_ROOT
    / "dataset"
    / "Viber_Scam_Dataset_Combined_Clean.csv"
)

MODEL_DIR = PROJECT_ROOT / "backend" / "model"

MODEL_PATH = MODEL_DIR / "svm_model_candidate.pkl"
VECTORIZER_PATH = MODEL_DIR / "tfidf_vectorizer_candidate.pkl"


# Load dataset
df = pd.read_csv(DATASET_PATH)

required_columns = {"text", "label"}

missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(
        f"Dataset is missing columns: {missing_columns}"
    )


# Basic cleaning and validation
df = df.dropna(subset=["text", "label"]).copy()

df["text"] = df["text"].astype(str).str.strip()
df["label"] = pd.to_numeric(
    df["label"],
    errors="raise"
).astype(int)

df = df[df["text"] != ""].copy()

if not df["label"].isin([0, 1]).all():
    raise ValueError("Labels must contain only 0 and 1.")

if df["text"].duplicated().any():
    raise ValueError(
        "Duplicate messages still exist in the dataset."
    )


print("Dataset:", DATASET_PATH)
print("Total unique messages:", len(df))

print("\nLabel distribution:")
print(df["label"].value_counts().sort_index())


# Input and target
X = df["text"]
y = df["label"]


# Stratified 80/20 split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y,
)


print("\nTraining messages:", len(X_train))
print("Testing messages:", len(X_test))


# TF-IDF: fit only on training data
tfidf = TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=5000,
    sublinear_tf=True,
)

X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf = tfidf.transform(X_test)


# Linear SVM
model = SVC(
    kernel="linear",
    probability=True,
    random_state=RANDOM_STATE,
)

model.fit(X_train_tfidf, y_train)


# Evaluation
predictions = model.predict(X_test_tfidf)

accuracy = accuracy_score(y_test, predictions)
precision = precision_score(
    y_test,
    predictions,
    zero_division=0,
)
recall = recall_score(
    y_test,
    predictions,
    zero_division=0,
)
f1 = f1_score(
    y_test,
    predictions,
    zero_division=0,
)

print("\nEvaluation Results")
print("------------------")
print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1-score:  {f1:.4f}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions,
        target_names=["NORMAL", "SCAM"],
        zero_division=0,
    )
)
error_analysis = pd.DataFrame({
    "text": X_test.reset_index(drop=True),
    "actual": y_test.reset_index(drop=True),
    "predicted": predictions,
})

errors = error_analysis[
    error_analysis["actual"] != error_analysis["predicted"]
]

print("\nMisclassified Messages:")
print("-----------------------")

if errors.empty:
    print("No misclassified messages.")
else:
    for _, row in errors.iterrows():
        actual_name = (
            "SCAM" if row["actual"] == 1 else "NORMAL"
        )
        predicted_name = (
            "SCAM" if row["predicted"] == 1 else "NORMAL"
        )

        print(f"\nMessage: {row['text']}")
        print(f"Actual: {actual_name}")
        print(f"Predicted: {predicted_name}")

# Save as candidate files first
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(model, MODEL_PATH)
joblib.dump(tfidf, VECTORIZER_PATH)

print("\nCandidate files saved:")
print(MODEL_PATH)
print(VECTORIZER_PATH)

print(
    "\nThe application model has not been replaced yet."
)