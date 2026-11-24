import joblib
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent / "model"


model = joblib.load(
    MODEL_DIR / "svm_model.pkl"
)

tfidf = joblib.load(
    MODEL_DIR / "tfidf_vectorizer.pkl"
)


def predict_text(message):

    vector = tfidf.transform(
        [message]
    )

    prediction = model.predict(vector)

    probability = model.predict_proba(vector)

    confidence = max(probability[0]) * 100


    if prediction[0] == 1:
        result = "SCAM"
    else:
        result = "NORMAL"


    return {
        "prediction": result,
        "confidence": round(confidence, 2),
        "confidence_is_calibrated": False,
    }
