"""
Módulo de procesamiento de lenguaje natural y clasificación de intenciones.
Carga intenciones desde un archivo JSON y entrena un modelo ligero LogisticRegression + TF-IDF en tiempo de ejecución.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import numpy as np
from nlp.text_preprocess import normalize_text

import json
import os
import logging
from core.system_state import BASE_DIR

texts = []
labels = []

try:
    with open(os.path.join(BASE_DIR, "data", "intents.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
        for intent, phrases in data.items():
            for phrase in phrases:
                texts.append(phrase)
                labels.append(intent)
except Exception as e:
    logging.error(f"Error loading intents: {e}")
    # Fallback minimo por si no encuentra el archivo
    texts = ["hola", "analiza esto"]
    labels = ["saludo", "imagen"]

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression()
model.fit(X, labels)

def detect_intent(text: str) -> str:
    """
    Analiza una frase en lenguaje natural y predice su intención.
    
    Args:
        text (str): Texto crudo introducido por el usuario.
        
    Returns:
        str: Nombre de la intención detectada (ej. 'saludo', 'imagen', 'desconocido').
    """
    clean = normalize_text(text)
    if not clean.strip():
        return "desconocido"
        
    vec = vectorizer.transform([clean])
    probs = model.predict_proba(vec)[0]
    max_prob = np.max(probs)
    
    if max_prob < 0.25:
        return "desconocido"
        
    return model.classes_[np.argmax(probs)]

