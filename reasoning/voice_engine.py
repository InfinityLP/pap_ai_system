import pyttsx3
import threading
import queue

_audio_queue = queue.Queue()
_worker_started = False

def _audio_worker():
    # En Windows, inicializar COM en este hilo es requerido por pyttsx3
    try:
        import pythoncom
        pythoncom.CoInitialize()
    except Exception:
        pass

    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 0.9)
        
        voices = engine.getProperty('voices')
        for voice in voices:
            if 'spanish' in voice.name.lower() or 'es_es' in voice.id.lower() or 'es-mx' in voice.id.lower() or 'portuguese' in voice.name.lower() or 'pt' in voice.id.lower() or 'brazil' in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
    except Exception:
        engine = None

    while True:
        text = _audio_queue.get()
        if text is None:
            break
        try:
            if engine:
                engine.say(text)
                engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
        finally:
            _audio_queue.task_done()

def speak_text(text):
    global _worker_started
    if not text:
        return
    
    # Limpiar el texto de Markdown
    clean_text = text.replace('*', '').replace('#', '').replace('_', '').replace('`', '')
    
    if not _worker_started:
        threading.Thread(target=_audio_worker, daemon=True).start()
        _worker_started = True
        
    _audio_queue.put(clean_text)

def stop_audio():
    # Vaciar la cola. Detener runAndWait() desde otro hilo en Windows causa crashes.
    while not _audio_queue.empty():
        try:
            _audio_queue.get_nowait()
            _audio_queue.task_done()
        except Exception as e:
            import logging
            logging.debug(f"Audio queue clear exception: {e}")
            pass
