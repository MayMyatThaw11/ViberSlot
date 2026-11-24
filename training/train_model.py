import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)


# Load dataset

df = pd.read_csv(
    "../dataset/Viber_Scam_Dataset_Final_300_Ready_for_ML.csv"
)


print(df.head())
print(df.shape)

print(df["label"].value_counts())


# Input and output

X = df["text"]
y = df["label"]


# Split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# TF-IDF

tfidf =TfidfVectorizer(
    ngram_range=(1,2),
    max_features=5000,
    sublinear_tf=True
)


X_train_tfidf = tfidf.fit_transform(
    X_train
)

X_test_tfidf = tfidf.transform(
    X_test
)



# SVM

model = SVC(
    kernel="linear",
    probability=True
)


model.fit(
    X_train_tfidf,
    y_train
)


# Prediction

prediction = model.predict(
    X_test_tfidf
)


print("\nAccuracy:",
      accuracy_score(y_test,prediction))

print("Precision:",
      precision_score(y_test,prediction))

print("Recall:",
      recall_score(y_test,prediction))

print("F1:",
      f1_score(y_test,prediction))


print(
    classification_report(
        y_test,
        prediction
    )
)



# Save model

os.makedirs(
    "../backend/model",
    exist_ok=True
)


joblib.dump(
    model,
    "../backend/model/svm_model.pkl"
)


joblib.dump(
    tfidf,
    "../backend/model/tfidf_vectorizer.pkl"
)


print("\nModel saved successfully!")