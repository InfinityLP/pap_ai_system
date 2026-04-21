from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from nlp.text_preprocess import normalize_text

texts = [
    "hola",
    "analiza la imagen",
    "que fruta es",
    "estado del sistema",
    "que es una manzana",
    "que es una pera",
    "para que sirve la inteligencia artificial"
]

labels = [
    "saludo",
    "imagen",
    "imagen",
    "estado",
    "pregunta",
    "pregunta",
    "pregunta"
]

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression()
model.fit(X, labels)

def detect_intent(text):
    clean = normalize_text(text)
    return model.predict(vectorizer.transform([clean]))[0]
