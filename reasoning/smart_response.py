"""
AetherFlora AI - Smart Response Engine v5.0
Uses DuckDuckGo AI Chat (GPT-4o-mini) for real conversational AI,
with local botanical KB as fast fallback and web search for synthesis.
"""
import json
import os
import re
import time
import unicodedata
from duckduckgo_search import DDGS
from core.system_state import SYSTEM_STATE

MEMORY_FILE = "data/chat_memory.json"
CHAT_CONTEXT = []  # Conversation context for multi-turn

def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s)
                   if unicodedata.category(c) != 'Mn')

# Quick local KB for known botanical terms (instant response)
PLANT_KB = {
    "PT": {
        "maça": "🍎 **Maçã:** Fruto da macieira. Rica em fibras e vitamina C. Excelente para o sistema imunitário.",
        "manzana": "🍎 **Maçã (Manzana):** Fruta rica em fibras e pectina. Ajuda na digestão e saúde arterial.",
        "banana": "🍌 **Banana:** Fonte natural de potássio, magnésio e energia rápida.",
        "laranja": "🍊 **Laranja:** Citrino essencial rico em vitamina C e flavonoides.",
        "tomate": "🍅 **Tomate:** Fruto rico em licopeno, fundamental para a saúde cardiovascular.",
        "pitahaya": "🌵 **Pitahaya:** Fruta exótica rica em antioxidantes e fibras.",
        "apple": "🍎 **Apple (Maçã):** High in fiber and Vitamin C. Great for digestion."
    },
    "ES": {
        "manzana": "🍎 **Manzana:** Fruta pomácea rica en fibra y pectina. Excelente para la digestión.",
        "banana": "🍌 **Plátano:** Gran aporte de potasio y energía.",
        "naranja": "🍊 **Naranja:** Cítrico esencial rico en vitamina C.",
        "tomate": "🍅 **Tomate:** Fruto rico en licopeno y antioxidantes.",
        "pitahaya": "🌵 **Pitahaya:** Fruta exótica rica en fibra y antioxidantes."
    }
}

IDENTITY_TRIGGERS = ["quem es", "quien eres", "who are you", "que es aetherflora", "que eres"]

def load_memory():
    if not os.path.exists(MEMORY_FILE): return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f: return json.load(f)
    except: return {}

def save_memory(memory):
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

def ai_chat(prompt, lang="PT"):
    """Use DuckDuckGo AI Chat (GPT-4o-mini) for real conversational AI."""
    try:
        system_ctx = (
            f"Tu és o assistente inteligente da AetherFlora AI, criado por Gilberto Alejandro Otaño González. "
            f"Foco: análise de frutas com IA, nutrição, botânica, mas respondes a QUALQUER pergunta. "
            f"Responde sempre em {'Português de Portugal' if lang == 'PT' else 'Español'}. "
            f"Sê conciso mas informativo. Usa emojis quando relevante."
        )
        
        last_item = SYSTEM_STATE.get("last_image")
        if last_item:
            system_ctx += f" O último objeto analisado pelo utilizador foi: {last_item}."
        
        full_prompt = f"{system_ctx}\n\nUtilizador: {prompt}"
        
        with DDGS() as ddgs:
            result = ddgs.chat(full_prompt, model="gpt-4o-mini")
            return result if result else None
    except Exception as e:
        return None

def web_search_synthesis(query, lang):
    """Fallback: web search with synthesis."""
    try:
        with DDGS() as ddgs:
            region = 'pt-pt' if lang == "PT" else 'es-es'
            results = list(ddgs.text(f"{query} {lang}", region=region, max_results=5))
            
            clean = []
            for r in results:
                body = r.get('body', '')
                if body and len(body) > 40 and not re.search(r'[\u4e00-\u9fff\u0400-\u04FF]', body):
                    clean.append(body)
            
            if not clean: return None
            
            summary = " ".join(clean[:3])
            summary = re.sub(r'\s+', ' ', summary.replace("\n", " "))
            if len(summary) > 600: summary = summary[:600] + "..."
            
            prefix = f"🔎 **Resultado da pesquisa:**\n\n"
            return prefix + summary
    except: return None

def generate_response(user_text: str) -> str:
    """Main response generation pipeline with multi-layer AI."""
    lang = SYSTEM_STATE.get("language", "PT")
    clean_text = user_text.lower().strip()
    norm_text = strip_accents(clean_text)
    last_item = SYSTEM_STATE.get("last_image")
    
    # 1. Identity / System questions (instant)
    for trigger in IDENTITY_TRIGGERS:
        if trigger in norm_text:
            if lang == "PT":
                return "🤖 Sou o **assistente inteligente da AetherFlora AI**, criado por Gilberto Alejandro Otaño González. Posso analisar frutas com IA, responder perguntas sobre qualquer tema, e pesquisar na internet!"
            else:
                return "🤖 Soy el **asistente inteligente de AetherFlora AI**, creado por Gilberto Alejandro Otaño González. ¡Puedo analizar frutas con IA, responder preguntas sobre cualquier tema, y buscar en internet!"
    
    # 2. Context replacement (this/that → last analyzed item)
    context_words = ["este", "esta", "esto", "objeto", "fruta", "planta", "isso", "isto", "eso"]
    if last_item and any(cw in norm_text for cw in context_words):
        for cw in context_words:
            if cw in clean_text: clean_text = clean_text.replace(cw, last_item)
    
    # 3. Quick local KB match — ONLY for simple/direct fruit queries
    # Skip KB if the question is complex (more than 5 words) since the user
    # is likely asking something specific (e.g. a recipe, comparison, etc.)
    word_count = len(norm_text.split())
    if word_count <= 5:
        for plant, info in PLANT_KB.get(lang, {}).items():
            if plant in norm_text:
                return info
    
    # 4. AI Chat - Primary intelligence (GPT-4o-mini via DuckDuckGo)
    ai_ans = ai_chat(user_text, lang)
    if ai_ans:
        # Cache the response
        memory = load_memory()
        m_key = f"{lang}::{clean_text}"
        memory[m_key] = ai_ans
        save_memory(memory)
        return ai_ans
    
    # 5. Check cached memory
    memory = load_memory()
    m_key = f"{lang}::{clean_text}"
    if m_key in memory: return memory[m_key]
    
    # 6. Web search fallback
    search_ans = web_search_synthesis(user_text, lang)
    if search_ans:
        memory[m_key] = search_ans
        save_memory(memory)
        return search_ans
    
    # 7. Final fallback
    if lang == "PT":
        return "⚠️ Não consegui processar essa questão agora. Tenta reformular ou verifica a tua ligação à internet."
    else:
        return "⚠️ No pude procesar esa pregunta ahora. Intenta reformular o verifica tu conexión a internet."
