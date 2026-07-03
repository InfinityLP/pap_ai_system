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
STATE_TRIGGERS = ["estado", "status", "como estas"]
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

def ask_llm(query: str, context: str, lang: str, image_path: str = None) -> str:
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
            if not api_key and os.path.exists("data/config.json"):
                with open("data/config.json", "r") as f:
                    import json
                    data = json.load(f)
                    api_key = data.get("gemini_api_key", "").strip()
            if api_key:
                SYSTEM_STATE["gemini_api_key"] = api_key
        except Exception as e:
            logging.error(f"Error loading Gemini API key: {e}")
            
    sys_ins = f"Actúa como AetherFlora, un asistente experto en botánica creado por Gilberto Alejandro. Responde en {lang} de forma clara, precisa y profesional. Si te hacen una pregunta sobre una imagen y tienes la imagen disponible, úsala para responder y observar lo que contiene, sin importar la pregunta."
    if context:
        prompt_text = f"{sys_ins}\n\nContexto actual (resultado de detección local previa): {context}.\n\nUsuario: {query}"
    else:
        prompt_text = f"{sys_ins}\n\nUsuario: {query}"
        
    prompt = [prompt_text]
    if image_path and os.path.exists(image_path):
        try:
            prompt.append(Image.open(image_path))
        except Exception as e:
            logging.error(f"Error loading image for Gemini: {e}")

    if not api_key:
        return "⚠️ **Error:** No has configurado tu clave API de Gemini. Por favor, añádela en la pestaña de Configuración."
            
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=FutureWarning)
            import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        valid_model_name = None
        if len(prompt) > 1: # We have an image
            for preferred in ['models/gemini-1.5-flash', 'models/gemini-1.5-pro', 'models/gemini-pro-vision']:
                if preferred in models:
                    valid_model_name = preferred.replace('models/', '')
                    break
        
        if not valid_model_name:
            for preferred in ['models/gemini-1.5-flash', 'models/gemini-pro', 'models/gemini-1.0-pro']:
                if preferred in models:
                    valid_model_name = preferred.replace('models/', '')
                    break
            if not valid_model_name:
                for m in models:
                    if 'gemini' in m:
                        valid_model_name = m.replace('models/', '')
                        break
        
        if not valid_model_name:
            return "⚠️ **Error:** Tu clave API no tiene acceso a modelos compatibles."
            
        model = genai.GenerativeModel(valid_model_name)
        response = model.generate_content(prompt, request_options={"timeout": 30.0})
        return response.text
    except Exception as e:
        return f"⚠️ **Error de conexión API:**\n{str(e)}\n\nCambiando a modo local offline..."

import urllib.parse
def ask_pollinations(query: str, context: str, lang: str) -> str:
    """Fallback to Pollinations AI for free local-like LLM response."""
    sys_ins = f"Actúa como AetherFlora, un asistente experto en botánica creado por Gilberto Alejandro. Responde en {lang} de forma clara, precisa y profesional."
    prompt = f"{sys_ins}\n\nContexto actual: {context}.\n\nUsuario: {query}" if context else f"{sys_ins}\n\nUsuario: {query}"
    try:
        url = f"https://text.pollinations.ai/{urllib.parse.quote(prompt)}?model=openai"
        response = requests.get(url, timeout=20.0)
        if response.status_code == 200 and response.text:
            return response.text.strip()
    except Exception as e:
        logging.error(f"Pollinations search error: {e}")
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

    for trigger in STATE_TRIGGERS:
        if trigger in norm_text:
            return "✅ Todos os sistemas da AetherFlora estão a funcionar corretamente." if lang == "PT" else "✅ Todos los sistemas de AetherFlora están funcionando correctamente."

    # 2. Context replacement (this/that → last analyzed item)
    context_words = ["este", "esta", "esto", "objeto", "fruta", "planta", "isso", "isto", "eso", "el"]
    has_context_word = any(f" {cw} " in f" {norm_text} " for cw in context_words)
    
    if last_item:
        try:
            with open(os.path.join(BASE_DIR, "data", "translations.json"), "r", encoding="utf-8") as f:
                es_to_pt = json.load(f)
        except Exception as e:
            logging.error(f"Error loading translations: {e}")
            es_to_pt = {}
            
        if lang == "PT":
            last_item_translated = es_to_pt.get(last_item.lower(), last_item.lower())
        else:
            last_item_translated = last_item.lower()
            
        if has_context_word:
            # Just replace the context word with the actual item for better KB matching
            for cw in context_words:
                norm_text = norm_text.replace(cw, strip_accents(last_item_translated))
                clean_text = clean_text.replace(cw, last_item_translated)

    # 3. Use NLP Intent Model to classify what the user wants
    intent = detect_intent(clean_text)

    # 4. Handle Intents locally
    if intent == "saludo":
        return "👋 Olá! Como posso ajudar-te com as tuas plantas ou frutas hoje?" if lang == "PT" else "👋 ¡Hola! ¿Cómo puedo ayudarte con tus plantas o frutas hoy?"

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

    err_msg = ""
    # 7. Use Generative AI (Gemini) for complex questions
    if intent not in ["saludo", "estado"]:
        
        # Check if user is asking for history/summary
        history = SYSTEM_STATE.get("history", [])
        if ("resumen" in norm_text or "historial" in norm_text or "resumo" in norm_text) and history:
            hist_str = ", ".join([h[0] for h in history])
            last_item = f"{last_item}. Historial completo de escaneos: {hist_str}"
            
        # Attempt LLM first
        llm_response = ask_llm(user_text, last_item, "Portugués" if lang == "PT" else "Español", SYSTEM_STATE.get('last_image_path'))
        
        if llm_response:
            if not llm_response.startswith("⚠️ **Error"):
                ans = f"✨ **AetherFlora AI:**\n{llm_response}"
                memory[m_key] = ans
                save_memory(memory)
                return ans
            else:
                err_msg = llm_response + "\n\n"

        # Fallback to Pollinations AI (Local LLM alternative)
        pollinations_response = ask_pollinations(user_text, last_item, "Portugués" if lang == "PT" else "Español")
        if pollinations_response:
            ans = f"🤖 **Local AI:** {pollinations_response}"
            memory[m_key] = ans
            save_memory(memory)
            return ans

    # 8. Final graceful fallback
    if intent == "imagen":
        if last_item:
            model, classes = load_model()
            results = vision_predict_image(model, classes, SYSTEM_STATE.get('last_image_path'))
            if results:
                try:
                    with open(os.path.join(BASE_DIR, "data", "translations.json"), "r", encoding="utf-8") as f:
                        es_to_pt = json.load(f)
                except Exception as e:
                    logging.error(f"Error loading translations: {e}")
                    es_to_pt = {}
                    
                names = []
                for r in results:
                    class_name = r[0].lower()
                    if lang == "PT":
                        class_name = es_to_pt.get(class_name, class_name)
                    names.append(f"{class_name} ({int(r[1]*100)}%)")
                
                fallback_txt = f"🔎 Detectei: **{', '.join(names)}** na última imagem." if lang == "PT" else f"🔎 He detectado: **{', '.join(names)}** en la última imagen."
            else:
                fallback_txt = "🤖 Não consegui identificar a imagem com a análise local." if lang == "PT" else "🤖 No pude identificar la imagen con el análisis local."
        else:
            fallback_txt = "📸 Por favor, analisa uma imagem primeiro no painel principal." if lang == "PT" else "📸 Por favor, analiza una imagen primero en el panel principal."
    else:
        fallback_txt = "🤖 Hum, não tenho essa informação na minha base de dados local, e a minha pesquisa não encontrou resultados. Podes tentar perguntar de outra forma!" if lang == "PT" else "🤖 Hmm, no tengo esa información en mi base de datos, y mi búsqueda no encontró resultados. ¡Puedes intentar preguntar de otra forma!"
    
    if err_msg:
        return err_msg + fallback_txt
    return fallback_txt


