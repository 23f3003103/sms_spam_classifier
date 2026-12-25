import pickle
from functools import lru_cache
from pathlib import Path

import nltk
from flask import Flask, jsonify, render_template, request
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
from sklearn.exceptions import NotFittedError
from sklearn.utils.validation import check_is_fitted


BASE_DIR = Path(__file__).resolve().parent
nltk.data.path.insert(0, str(BASE_DIR / "nltk_data"))
MAX_MESSAGE_LENGTH = 5000

app = Flask(__name__)


def _load_pickle(filename):
    path = BASE_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Required model file not found: {path}")
    with path.open("rb") as model_file:
        return pickle.load(model_file)


vectorizer = _load_pickle("vectorizer.pkl")
model = _load_pickle("model.pkl")
stemmer = PorterStemmer()


@lru_cache(maxsize=1)
def _english_stopwords():
    try:
        return set(stopwords.words("english"))
    except LookupError as error:
        raise RuntimeError(
            "NLTK stopwords data is missing. Install it with: "
            "python -m nltk.downloader stopwords"
        ) from error


def preprocess_text(message):
    try:
        tokens = nltk.word_tokenize(message.lower())
    except LookupError as error:
        raise RuntimeError(
            "NLTK tokenizer data is missing. Install it with: "
            "python -m nltk.downloader punkt punkt_tab"
        ) from error

    ignored_words = _english_stopwords()
    words = [
        token
        for token in tokens
        if token.isalnum() and token not in ignored_words
    ]
    return " ".join(stemmer.stem(word) for word in words)


def _check_readiness():
    try:
        check_is_fitted(vectorizer)
    except NotFittedError:
        return False, "The vectorizer is not fitted. Re-run SMS_Spam_Classifier.ipynb to generate vectorizer.pkl."

    try:
        check_is_fitted(model)
    except NotFittedError:
        return False, "The model is not fitted. Re-run SMS_Spam_Classifier.ipynb to generate a fitted model.pkl."

    try:
        nltk.data.find("tokenizers/punkt")
        nltk.data.find("tokenizers/punkt_tab")
        nltk.data.find("corpora/stopwords")
    except LookupError:
        return False, "NLTK data is missing. Run: python -m nltk.downloader punkt punkt_tab stopwords"

    return True, None


@app.get("/")
def index():
    model_ready, status_reason = _check_readiness()
    return render_template(
        "index.html",
        model_ready=model_ready,
        status_reason=status_reason,
    )


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a JSON object containing a text field."), 400

    message = payload.get("text")
    if not isinstance(message, str):
        return jsonify(error="The text field must be a string."), 400
    if not message.strip():
        return jsonify(error="Enter a message to check."), 400
    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify(error=f"Messages must be {MAX_MESSAGE_LENGTH} characters or fewer."), 400

    try:
        transformed_message = preprocess_text(message)
    except RuntimeError as error:
        return jsonify(error=str(error)), 503

    try:
        features = vectorizer.transform([transformed_message])
        predicted_class = int(model.predict(features)[0])
        probabilities = model.predict_proba(features)[0]
    except NotFittedError:
        return jsonify(
            error="The classifier model is not fitted yet. Retrain and save model.pkl from SMS_Spam_Classifier.ipynb."
        ), 503
    class_probabilities = {
        int(class_label): float(probability)
        for class_label, probability in zip(model.classes_, probabilities)
    }
    spam_probability = class_probabilities.get(1, 0.0)
    ham_probability = class_probabilities.get(0, 0.0)

    return jsonify(
        prediction="spam" if predicted_class == 1 else "ham",
        label="Spam" if predicted_class == 1 else "Not spam",
        confidence=max(spam_probability, ham_probability),
        spam_probability=spam_probability,
        ham_probability=ham_probability,
    )


if __name__ == "__main__":
    app.run()
