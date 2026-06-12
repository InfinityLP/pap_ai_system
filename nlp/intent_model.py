from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from nlp.text_preprocess import normalize_text

texts = [
    "hola", "buenos dias", "saludos", "hey", "ola", "bom dia", "buenas",
    "analiza la imagen", "mira esto", "que hay en la imagen", "que ves",
    "que fruta es", "identifica", "analisa a imagem", "o que é isso",
    "estado del sistema", "como estas", "status", "todo bien",
    "que es una manzana", "definicion de pera", "que significa", "hablame de",
    "para que sirve la inteligencia artificial", "que es la fotosintesis",
    "que es", "informacion sobre", "dame datos de", "explicame",
    "cuales son los beneficios", "propiedades de la naranja", "nutricion", "vitaminas",
    "beneficios de", "que aporta", "es saludable", "ventajas de",
    "recetas con platano", "como preparar", "que puedo cocinar con",
    "ideas para comer", "postres con", "receta de",
    "me hace mal comer", "contraindicaciones de", "efectos secundarios",
    "es malo comer", "riesgos de", "desventajas de"
]

labels = [
    "saludo", "saludo", "saludo", "saludo", "saludo", "saludo", "saludo",
    "imagen", "imagen", "imagen", "imagen",
    "imagen", "imagen", "imagen", "imagen",
    "estado", "estado", "estado", "estado",
    "pregunta_general", "pregunta_general", "pregunta_general", "pregunta_general",
    "pregunta_general", "pregunta_general",
    "pregunta_general", "pregunta_general", "pregunta_general", "pregunta_general",
    "beneficios", "beneficios", "beneficios", "beneficios",
    "beneficios", "beneficios", "beneficios", "beneficios",
    "recetas", "recetas", "recetas",
    "recetas", "recetas", "recetas",
    "contraindicaciones", "contraindicaciones", "contraindicaciones",
    "contraindicaciones", "contraindicaciones", "contraindicaciones"
]

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

model = LogisticRegression()
model.fit(X, labels)

def detect_intent(text):
    clean = normalize_text(text)
    return model.predict(vectorizer.transform([clean]))[0]
