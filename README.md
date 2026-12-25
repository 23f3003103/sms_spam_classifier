# SMS Spam Classifier

A small Flask web app that uses `model.pkl` and `vectorizer.pkl` from the project
root to classify an SMS message as spam or not spam. It applies the same
tokenization, stopword removal, and stemming used in `SMS_Spam_Classifier.ipynb`.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m nltk.downloader punkt punkt_tab stopwords
python app.py
```

Open <http://127.0.0.1:5000> in your browser. The NLTK downloader command installs
the data used by the notebook; run it once before starting the app.

The prediction endpoint accepts JSON:

```json
{"text": "Congratulations! You have won a free prize"}
```

Send it as a `POST` request to `/api/predict`. The response includes the
predicted label, confidence, and class probabilities.
