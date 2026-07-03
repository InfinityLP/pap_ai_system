import pyttsx3
import multiprocessing
import queue

_current_process = None

def _audio_worker(text, lang):
    try:
        import pythoncom
        pythoncom.CoInitialize()
    except Exception:
        pass

    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 145)  # Slightly slower for better naturalness
        engine.setProperty('volume', 0.9)
        
        voices = engine.getProperty('voices')
        selected_voice = None
        
        for voice in voices:
            v_id = voice.id.lower()
            v_name = voice.name.lower()
            if lang == "PT":
                if 'pt-pt' in v_id or 'portugal' in v_name:
                    selected_voice = voice.id
                    break
                elif 'portuguese' in v_name or 'pt' in v_id or 'brazil' in v_name:
                    selected_voice = voice.id
            else:
                if 'es-es' in v_id or 'spanish' in v_name or 'es-mx' in v_id:
                    selected_voice = voice.id
                    break
                    
        if selected_voice:
            engine.setProperty('voice', selected_voice)

        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS Error: {e}")

def speak_text(text):
    global _current_process
    
    from core.system_state import SYSTEM_STATE
    lang = SYSTEM_STATE.get("language", "PT")
    
    if not text:
        return
    
    # Limpiar el texto de Markdown
    clean_text = text.replace('*', '').replace('#', '').replace('_', '').replace('`', '')
    
    # Detener el audio previo si está sonando
    stop_audio()
    
    _current_process = multiprocessing.Process(target=_audio_worker, args=(clean_text, lang))
    _current_process.daemon = True
    _current_process.start()

def stop_audio():
    global _current_process
    if _current_process is not None and _current_process.is_alive():
        _current_process.terminate()
        _current_process.join()
        _current_process = None
