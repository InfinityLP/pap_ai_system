from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import numpy as np
from nlp.text_preprocess import normalize_text

import json
import os

texts = []
labels = []

try:
    _base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(_base, "data", "intents.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
        for intent, phrases in data.items():
            for phrase in phrases:
                texts.append(phrase)
                labels.append(intent)
except Exception as e:
    print(f"Error loading intents: {e}")
    # Fallback minimo por si no encuentra el archivo
    texts = ["hola", "analiza esto"]
    labels = ["saludo", "imagen"]

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression()
model.fit(X, labels)

def detect_intent(text):
    clean = normalize_text(text)
    if not clean.strip():
        return "desconocido"
        
    vec = vectorizer.transform([clean])
    probs = model.predict_proba(vec)[0]
    max_prob = np.max(probs)
    
    if max_prob < 0.25:
        return "desconocido"
        
    return model.classes_[np.argmax(probs)]
