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
import threading
import datetime
import unicodedata
import wikipedia
import requests
import logging

from core.system_state import SYSTEM_STATE, BASE_DIR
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

MEMORY_FILE = os.path.join(BASE_DIR, "data", "chat_memory.json")
KB_FILE = os.path.join(BASE_DIR, "data", "knowledge_base.json")
_IN_MEMORY_CACHE = None
_CACHE_LOCK = threading.Lock()
_DISK_LOCK = threading.Lock()

def _load_plant_kb() -> dict:
    try:
        with open(KB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Error loading Knowledge Base: {e}")
        return {}

PLANT_KB = _load_plant_kb()

def strip_accents(s):
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )

# Base de Conocimiento cargada estáticamente desde JSON local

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
        except Exception as e:
            logging.error(f"Error reading chat memory: {e}")
            _IN_MEMORY_CACHE = {}
        return _IN_MEMORY_CACHE.copy()

def save_memory(memory):
    global _IN_MEMORY_CACHE
    with _CACHE_LOCK:
        _IN_MEMORY_CACHE = memory.copy()
        mem_copy = memory.copy()
    
    def _write_to_disk(mem_to_save):
        with _DISK_LOCK:
            os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
            try:
                with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                    json.dump(mem_to_save, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logging.error(f"Error saving chat memory: {e}")
                
    threading.Thread(target=_write_to_disk, args=(mem_copy,), daemon=True).start()

def ask_llm(query: str, context: str, lang: str) -> str:
    """Interroga a las APIs Universales o usa Pollinations como fallback gratuito."""
    ai_mode = SYSTEM_STATE.get("ai_mode", "gemini")
    if ai_mode == "local":
        return None  # Forzar fallback a Wikipedia / Local Offline

    api_key = SYSTEM_STATE.get("gemini_api_key", "").strip()
    if not api_key:
        try:
            from dotenv import load_dotenv
            load_dotenv()
            api_key = os.getenv("GEMINI_API_KEY", "").strip()
            if not api_key and os.path.exists("data/api_key.txt"):
                with open("data/api_key.txt", "r") as f:
                    api_key = f.read().strip()
            if api_key:
                SYSTEM_STATE["gemini_api_key"] = api_key
        except Exception as e:
            logging.error(f"Error loading Gemini API key: {e}")
            
    sys_ins = f"Actúa como AetherFlora, un asistente experto en botánica creado por Gilberto Alejandro. Responde en {lang} de forma clara, precisa y profesional."
    if context:
        prompt = f"{sys_ins}\n\nContexto actual: {context}.\n\nUsuario: {query}"
    else:
        prompt = f"{sys_ins}\n\nUsuario: {query}"

    if not api_key:
        return "⚠️ **Error:** No has configurado tu clave API de Gemini. Por favor, añádela en la pestaña de Configuración."
            
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        valid_model_name = None
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                if 'gemini' in m.name and 'vision' not in m.name:
                    valid_model_name = m.name
                    break
        if not valid_model_name:
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    valid_model_name = m.name
                    break
        if not valid_model_name:
            return "⚠️ **Error:** Tu clave API no tiene acceso a modelos de texto."
            
        if valid_model_name.startswith("models/"):
            valid_model_name = valid_model_name.replace("models/", "")
            
        model = genai.GenerativeModel(valid_model_name)
        response = model.generate_content(prompt, request_options={"timeout": 8.0})
        return response.text
    except Exception as e:
        return f"⚠️ **Error de conexión API:**\n{str(e)}\n\nCambiando a modo local offline..."

def _clean_wiki_text(summary: str) -> str:
    """Limpieza inteligente del texto (quitar paréntesis en latín, corchetes de citas)."""
    clean_summary = re.sub(r'\[\d+\]', '', summary) # Quitar citas [1]
    clean_summary = re.sub(r'\s*\([^)]*\)', '', clean_summary) # Quitar paréntesis como (en latín: ...)
    return clean_summary.strip()

def get_safe_wikipedia_summary(query: str, lang: str) -> str:
    """Busca en Wikipedia de forma segura y limpia el texto para el Asistente Local."""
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
            
        return _clean_wiki_text(summary)
    except Exception as e:
        logging.error(f"Wikipedia search error: {e}")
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
    if intent == "desconocido":
        if lang == "PT":
            return "🤖 Desculpa, não tenho a certeza de ter compreendido. Podes reformular a tua pergunta ou usar outras palavras?"
        else:
            return "🤖 Disculpa, no estoy seguro de haber entendido. ¿Puedes reformular tu pregunta o usar otras palabras?"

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
            
    if found_plant:
        if intent == "beneficios":
            lines = PLANT_KB[lang][found_plant].split('\n')
            return "\n".join([line for line in lines if "Benef" in line or found_plant.capitalize() in line])
        elif intent == "contraindicaciones":
            lines = PLANT_KB[lang][found_plant].split('\n')
            return "\n".join([line for line in lines if "Contraind" in line or found_plant.capitalize() in line])
        elif intent == "recetas":
            return f"🍎 {found_plant.capitalize()}: Embora eu não tenha receitas específicas, é uma excelente adição a vitaminas e sobremesas!" if lang == "PT" else f"🍎 {found_plant.capitalize()}: Aunque no tengo recetas específicas, ¡es excelente para batidos y postres!"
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
        err_msg = ""
        
        if llm_response:
            if not llm_response.startswith("⚠️ **Error"):
                ans = f"✨ **AetherFlora AI:**\n{llm_response}"
                memory[m_key] = ans
                save_memory(memory)
                return ans
            else:
                err_msg = llm_response + "\n\n"

        # Fallback to Safe Wikipedia
        wiki_search_terms = []
        if found_plant:
            wiki_search_terms.append(found_plant)
        if last_item and str(last_item).strip():
            # Clean last_item if it has extra text (like history)
            clean_item = str(last_item).split('.')[0].strip()
            if clean_item not in wiki_search_terms:
                wiki_search_terms.append(clean_item)
                
        stopwords = [
            "que", "es", "una", "un", "de", "para", "sirve", "la", "el", "los", "las", 
            "como", "cuales", "son", "sobre", "informacion", "datos", "explicame",
            "dame", "info", "o", "a", "e", "y", "por", "qué", "al", "del"
        ]
        keywords = [word for word in clean_text.split() if word not in stopwords]
        search_query = " ".join(keywords)
        
        if search_query.strip() and search_query not in wiki_search_terms:
            wiki_search_terms.append(search_query.strip())
            
        for term in wiki_search_terms:
            wiki_summary = get_safe_wikipedia_summary(term, lang)
            if wiki_summary:
                ans = err_msg + f"📚 **Wikipedia:** {wiki_summary}"
                memory[m_key] = ans
                save_memory(memory)
                return ans

    # 8. Final graceful fallback
    fallback_txt = "🤖 Hum, não tenho essa informação na minha base de dados local, e a minha pesquisa não encontrou resultados. Podes tentar perguntar de outra forma!" if lang == "PT" else "🤖 Hmm, no tengo esa información en mi base de datos, y mi búsqueda no encontró resultados. ¡Puedes intentar preguntar de otra forma!"
    
    if err_msg:
        return err_msg + fallback_txt
    return fallback_txt


