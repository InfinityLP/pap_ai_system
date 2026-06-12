"""
AetherFlora AI - Smart Response Engine v6.0
Fully local NLP with intent recognition, massive offline KB,
and safe Wikipedia fallback.
"""

import json
import os
import re
import cv2
import numpy as np
import random
import difflib
import threading
import datetime
import unicodedata
import wikipedia
import google.generativeai as genai

from core.system_state import SYSTEM_STATE
from PIL import Image
from vision.predict import load_model, predict_image as vision_predict_image
from nlp.intent_model import detect_intent

# Set default Wikipedia language to Portuguese
wikipedia.set_lang("pt")

def dominant_color(image: Image.Image) -> str:
    cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    small = cv2.resize(cv_image, (50, 50))
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hue = hsv[:, :, 0].mean()
    if hue < 15 or hue > 165:
        return "red"
    elif 35 < hue < 85:
        return "green"
    elif 15 < hue < 35:
        return "yellow"
    else:
        return "unknown"

MEMORY_FILE = "data/chat_memory.json"
_IN_MEMORY_CACHE = None
_CACHE_LOCK = threading.Lock()

def strip_accents(s):
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )

# Expanded Local Knowledge Base
PLANT_KB = {
    "PT": {
        "maça": "🍎 **Maçã:** Rica em fibras (pectina) e vitamina C. \n✅ **Benefícios:** Ajuda na digestão, controla o colesterol e promove a saúde do coração.\n⚠️ **Contraindicações:** Sementes contêm cianeto (não ingerir em grande quantidade).",
        "banana": "🍌 **Banana:** Excelente fonte de potássio e carboidratos rápidos. \n✅ **Benefícios:** Energia rápida, previne cãibras musculares, ajuda na regulação do humor (triptofano).\n⚠️ **Contraindicações:** Alto índice glicêmico, diabéticos devem consumir com moderação.",
        "laranja": "🍊 **Laranja:** Famosa pela Vitamina C e antioxidantes. \n✅ **Benefícios:** Reforça o sistema imunológico, ajuda na absorção de ferro.\n⚠️ **Contraindicações:** A acidez pode agravar gastrite e refluxo.",
        "tomate": "🍅 **Tomate:** Rico em licopeno e antioxidantes. \n✅ **Benefícios:** Proteção cardiovascular, prevenção de certos tipos de câncer (próstata).\n⚠️ **Contraindicações:** Pode causar azia e refluxo em pessoas sensíveis.",
        "pitahaya": "🌵 **Pitahaya (Fruta do Dragão):** Exótica e rica em antioxidantes e água. \n✅ **Benefícios:** Melhora o trânsito intestinal e hidrata a pele.\n⚠️ **Contraindicações:** Consumo excessivo pode ter leve efeito laxante.",
        "pera": "🍐 **Pera:** Fruta doce e rica em fibras. \n✅ **Benefícios:** Hidratante, boa para o coração e regula o intestino.\n⚠️ **Contraindicações:** Excesso de frutose pode causar inchaço abdominal.",
        "morango": "🍓 **Morango:** Baixo em calorias e rico em vitamina C. \n✅ **Benefícios:** Antioxidante poderoso, bom para a pele e imunidade.\n⚠️ **Contraindicações:** É um alergênico comum e frequentemente contém agrotóxicos.",
        "abacaxi": "🍍 **Abacaxi (Ananás):** Contém bromelina, uma enzima digestiva. \n✅ **Benefícios:** Ajuda na digestão de proteínas, anti-inflamatório natural.\n⚠️ **Contraindicações:** Pode irritar aftas e piorar gastrite devido à acidez.",
        "limao": "🍋 **Limão:** Cítrico desintoxicante. \n✅ **Benefícios:** Alcaliniza o corpo, estimula a digestão.\n⚠️ **Contraindicações:** Pode corroer o esmalte dentário se consumido puro com frequência.",
        "manga": "🥭 **Manga:** Rica em vitamina A e betacaroteno. \n✅ **Benefícios:** Excelente para a visão e imunidade.\n⚠️ **Contraindicações:** Muito calórica e rica em açúcares.",
    },
    "ES": {
        "manzana": "🍎 **Manzana:** Rica en fibra (pectina) y vitamina C. \n✅ **Beneficios:** Ayuda a la digestión, controla el colesterol y promueve la salud del corazón.\n⚠️ **Contraindicaciones:** Las semillas contienen cianuro (no ingerir en grandes cantidades).",
        "platano": "🍌 **Plátano:** Excelente fuente de potasio y energía. \n✅ **Beneficios:** Previene calambres, ayuda a la regulación del estado de ánimo.\n⚠️ **Contraindicaciones:** Alto índice glucémico, diabéticos deben moderarse.",
        "naranja": "🍊 **Naranja:** Famosa por la Vitamina C. \n✅ **Beneficios:** Refuerza el sistema inmunológico.\n⚠️ **Contraindicaciones:** Su acidez puede agravar la gastritis.",
        "tomate": "🍅 **Tomate:** Rico en licopeno. \n✅ **Beneficios:** Protección cardiovascular, prevención de problemas de próstata.\n⚠️ **Contraindicaciones:** Puede causar acidez o reflujo.",
        "pitahaya": "🌵 **Pitahaya (Fruta del Dragón):** Exótica y rica en antioxidantes. \n✅ **Beneficios:** Mejora el tránsito intestinal.\n⚠️ **Contraindicaciones:** Consumo excesivo tiene efecto laxante.",
        "pera": "🍐 **Pera:** Fruta dulce y rica en fibras. \n✅ **Beneficios:** Hidratante, buena para el corazón.\n⚠️ **Contraindicaciones:** Exceso de fructosa puede causar hinchazón.",
        "fresa": "🍓 **Fresa:** Baja en calorías. \n✅ **Beneficios:** Antioxidante poderoso, buena para la piel.\n⚠️ **Contraindicaciones:** Alérgeno común.",
        "pina": "🍍 **Piña:** Contiene bromelina. \n✅ **Beneficios:** Ayuda en la digestión de proteínas, antiinflamatorio.\n⚠️ **Contraindicaciones:** Puede irritar aftas o gastritis.",
        "limon": "🍋 **Limón:** Cítrico desintoxicante. \n✅ **Beneficios:** Estimula la digestión.\n⚠️ **Contraindicaciones:** Corroe el esmalte dental si se abusa.",
        "mango": "🥭 **Mango:** Rico en vitamina A. \n✅ **Beneficios:** Excelente para la visión.\n⚠️ **Contraindicaciones:** Muy calórico y alto en azúcar.",
    }
}

IDENTITY_TRIGGERS = ["quem es", "quien eres", "who are you", "que es aetherflora", "que eres", "como te llamas"]
GREETINGS = ["hola", "buenos dias", "hey", "olá", "bom dia"]

def load_memory():
    global _IN_MEMORY_CACHE
    if _IN_MEMORY_CACHE is not None:
        return _IN_MEMORY_CACHE.copy()
    
    with _CACHE_LOCK:
        if _IN_MEMORY_CACHE is not None:
            return _IN_MEMORY_CACHE.copy()
        if not os.path.exists(MEMORY_FILE):
            _IN_MEMORY_CACHE = {}
            return _IN_MEMORY_CACHE.copy()
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                _IN_MEMORY_CACHE = json.load(f)
        except:
            _IN_MEMORY_CACHE = {}
        return _IN_MEMORY_CACHE.copy()

def save_memory(memory):
    global _IN_MEMORY_CACHE
    with _CACHE_LOCK:
        _IN_MEMORY_CACHE = memory.copy()
        mem_copy = memory.copy()
    
    def _write_to_disk(mem_to_save):
        os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
        try:
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump(mem_to_save, f, ensure_ascii=False, indent=2)
        except:
            pass
                
    threading.Thread(target=_write_to_disk, args=(mem_copy,), daemon=True).start()

def ask_llm(query: str, context: str, lang: str) -> str:
    """Interroga a Gemini API si hay clave, o retorna None para usar Wikipedia local."""
    ai_mode = SYSTEM_STATE.get("ai_mode", "gemini")
    if ai_mode == "local":
        return None  # Forzar fallback a Wikipedia

    api_key = SYSTEM_STATE.get("gemini_api_key", "").strip()
    if not api_key:
        try:
            with open("data/api_key.txt", "r") as f:
                api_key = f.read().strip()
                SYSTEM_STATE["gemini_api_key"] = api_key
        except:
            pass
            
    if not api_key:
        return "⚠️ **Error:** No hay una clave API de Gemini configurada. Ve a Configuración y añade tu clave, o cambia el motor a 'Local (Wikipedia)'."
        
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        # Buscar dinámicamente un modelo compatible
        valid_model_name = None
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                # Priorizar la familia gemini que no sea solo vision
                if 'gemini' in m.name and 'vision' not in m.name:
                    valid_model_name = m.name
                    break
        
        if not valid_model_name:
            # Fallback al primero que soporte generateContent
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    valid_model_name = m.name
                    break
                    
        if not valid_model_name:
            return "⚠️ **Error:** Tu clave API es correcta, pero tu cuenta de Google no tiene acceso a ningún modelo de texto."
            
        # Limpiar el prefijo 'models/' si existe
        if valid_model_name.startswith("models/"):
            valid_model_name = valid_model_name.replace("models/", "")
            
        model = genai.GenerativeModel(valid_model_name)
        
        sys_ins = f"Actúa como AetherFlora, un asistente experto en botánica creado por Gilberto Alejandro. Responde en {lang} de forma clara, precisa y profesional."
        if context:
            prompt = f"{sys_ins}\n\nContexto actual (última detección o historial): {context}.\n\nUsuario: {query}"
        else:
            prompt = f"{sys_ins}\n\nUsuario: {query}"
            
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ **Error de conexión con Gemini:**\n{str(e)}\n\nVerifica que tu API Key sea correcta o que tengas conexión a internet."

def get_safe_wikipedia_summary(query: str, lang: str) -> str:
    """Busca en Wikipedia de forma segura para evitar alucinaciones."""
    wikipedia.set_lang(lang.lower())
    try:
        results = wikipedia.search(query, results=3)
        if not results:
            return None
            
        try:
            page = wikipedia.page(results[0], auto_suggest=False)
        except wikipedia.exceptions.DisambiguationError as e:
            if e.options:
                page = wikipedia.page(e.options[0], auto_suggest=False)
            else:
                return None
        except wikipedia.exceptions.PageError:
            page = wikipedia.page(results[0], auto_suggest=True)
            
        summary = page.summary.split('\n')[0]
        
        if len(summary) < 50 or "pode referir-se a" in summary or "puede referirse a" in summary:
            return None
            
        return summary
    except Exception as e:
        return None

def generate_response(user_text: str) -> str:
    """Main response generation pipeline with local NLP and Safe Wikipedia Fallback."""
    lang = SYSTEM_STATE.get("language", "PT")
    clean_text = user_text.lower().strip()
    norm_text = strip_accents(clean_text)
    last_item = SYSTEM_STATE.get("last_image")

    # 1. Identity / System questions
    for trigger in IDENTITY_TRIGGERS:
        if trigger in norm_text:
            if lang == "PT":
                return "🤖 Sou o **assistente inteligente da AetherFlora AI**. Fui criado para analisar frutas usando Visão Artificial e responder às tuas perguntas sobre botânica e nutrição, operando de forma 100% local e segura!"
            else:
                return "🤖 Soy el **asistente inteligente de AetherFlora AI**. Fui creado para analizar frutas usando Visión Artificial y responder a tus preguntas sobre botánica y nutrición, ¡operando de forma 100% local y segura!"

    # 2. Context replacement (this/that → last analyzed item)
    context_words = ["este", "esta", "esto", "objeto", "fruta", "planta", "isso", "isto", "eso", "el"]
    has_context_word = any(f" {cw} " in f" {norm_text} " for cw in context_words)
    
    if last_item and has_context_word:
        # Just replace the context word with the actual item for better KB matching
        for cw in context_words:
            norm_text = norm_text.replace(cw, strip_accents(last_item.lower()))
            clean_text = clean_text.replace(cw, last_item.lower())

    # 3. Use NLP Intent Model to classify what the user wants
    intent = detect_intent(clean_text)

    # 4. Handle Intents locally
    if intent == "saludo":
        return "👋 Olá! Como posso ajudar-te com as tuas plantas ou frutas hoje?" if lang == "PT" else "👋 ¡Hola! ¿Cómo puedo ayudarte con tus plantas o frutas hoy?"

    elif intent == "estado":
        return "✅ Todos os sistemas da AetherFlora estão a funcionar em Modo Local." if lang == "PT" else "✅ Todos los sistemas de AetherFlora están funcionando en Modo Local."

    elif intent == "imagen":
        if last_item:
            model, classes = load_model()
            results = vision_predict_image(model, classes, SYSTEM_STATE.get('last_image_path'))
            if results:
                names = [f"{r[0]} ({int(r[1]*100)}%)" for r in results]
                return f"🔎 Detectei: **{', '.join(names)}** na última imagem." if lang == "PT" else f"🔎 He detectado: **{', '.join(names)}** en la última imagen."
        return "📸 Por favor, analisa uma imagem primeiro no painel principal." if lang == "PT" else "📸 Por favor, analiza una imagen primero en el panel principal."

    # 5. Local Knowledge Base Search (Beneficios, Recetas, etc)
    # Check if the query contains a known plant
    found_plant = None
    for plant, info in PLANT_KB.get(lang, {}).items():
        if plant in norm_text:
            found_plant = plant
            break
            
    if found_plant and len(clean_text.split()) < 5:
        if intent == "beneficios":
            lines = PLANT_KB[lang][found_plant].split('\n')
            return "\n".join([line for line in lines if "Benef" in line or found_plant.capitalize() in line])
        elif intent == "contraindicaciones":
            lines = PLANT_KB[lang][found_plant].split('\n')
            return "\n".join([line for line in lines if "Contraind" in line or found_plant.capitalize() in line])
        else:
            return PLANT_KB[lang][found_plant]

    # 6. Check cached memory
    memory = load_memory()
    m_key = f"{lang}::{clean_text}"
    if m_key in memory:
        return memory[m_key]

    # 7. Use Generative AI (Gemini) for complex questions
    if intent not in ["saludo", "estado", "imagen"]:
        
        # Check if user is asking for history/summary
        history = SYSTEM_STATE.get("history", [])
        if ("resumen" in norm_text or "historial" in norm_text or "resumo" in norm_text) and history:
            hist_str = ", ".join([h[0] for h in history])
            last_item = f"{last_item}. Historial completo de escaneos: {hist_str}"
            
        # Attempt LLM first
        llm_response = ask_llm(user_text, last_item, "Portugués" if lang == "PT" else "Español")
        if llm_response and len(llm_response) > 10:
            ans = f"✨ **AetherFlora AI:**\n{llm_response}"
            memory[m_key] = ans
            save_memory(memory)
            return ans

        # Fallback to Safe Wikipedia
        stopwords = [
            "que", "es", "una", "un", "de", "para", "sirve", "la", "el", "los", "las", 
            "como", "cuales", "son", "sobre", "informacion", "datos", "explicame",
            "dame", "info", "o", "a", "e", "y"
        ]
        keywords = [word for word in clean_text.split() if word not in stopwords]
        
        search_query = " ".join(keywords)
        
        if search_query.strip():
            wiki_summary = get_safe_wikipedia_summary(search_query.strip(), lang)
            
            if wiki_summary:
                ans = f"📚 **Wikipedia:** {wiki_summary}"
                memory[m_key] = ans
                save_memory(memory)
                return ans
            
            if last_item and last_item.lower() not in search_query.lower():
                wiki_summary_2 = get_safe_wikipedia_summary(last_item.strip(), lang)
                if wiki_summary_2:
                    ans = f"📚 **Wikipedia:** {wiki_summary_2}"
                    memory[m_key] = ans
                    save_memory(memory)
                    return ans

    # 8. Final graceful fallback
    if lang == "PT":
        return "🤖 Hum, não tenho essa informação na minha base de dados local, e a minha pesquisa não encontrou resultados. Podes tentar perguntar de outra forma!"
    else:
        return "🤖 Hmm, no tengo esa información en mi base de datos, y mi búsqueda no encontró resultados. ¡Puedes intentar preguntar de otra forma!"


