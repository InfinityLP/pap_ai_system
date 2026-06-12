import pyttsx3
import threading

_engine = None

def get_engine():
    global _engine
    if _engine is None:
        try:
            _engine = pyttsx3.init()
            _engine.setProperty('rate', 150)
            _engine.setProperty('volume', 0.9)
            
            # Intentar buscar una voz en español o portugués
            voices = _engine.getProperty('voices')
            for voice in voices:
                if 'spanish' in voice.name.lower() or 'es_es' in voice.id.lower() or 'es-mx' in voice.id.lower() or 'portuguese' in voice.name.lower() or 'pt' in voice.id.lower() or 'brazil' in voice.name.lower():
                    _engine.setProperty('voice', voice.id)
                    break
        except Exception:
            pass
    return _engine

def speak_text(text):
    if not text:
        return
    
    # Limpiar el texto de Markdown
    clean_text = text.replace('*', '').replace('#', '').replace('_', '').replace('`', '')
    
    def _run_speak():
        try:
            engine = get_engine()
            if engine:
                engine.say(clean_text)
                engine.runAndWait()
        except Exception:
            pass
            
    threading.Thread(target=_run_speak, daemon=True).start()

def stop_audio():
    global _engine
    if _engine:
        try:
            _engine.stop()
        except Exception:
            pass
