import speech_recognition as sr
import pyttsx3
import threading
import numpy as np
from config import IDIOMA_VOZ

recognizer = sr.Recognizer()
_hablando = False

def hablar(texto, callback=None):
    """Habla de forma bloqueante — no regresa hasta terminar de hablar"""
    global _hablando
    _hablando = True
    print(f"[voz] Hablando: {texto}")
    try:
        _engine = pyttsx3.init()
        voices = _engine.getProperty('voices')
        _engine.setProperty('voice', voices[0].id)  # Helena español
        _engine.setProperty('rate', 165)
        _engine.setProperty('volume', 1.0)
        _engine.say(texto)
        _engine.runAndWait()
        _engine.stop()
    except Exception as e:
        print(f"[voz] Error: {e}")
    finally:
        _hablando = False
        if callback:
            callback()

def esta_hablando():
    return _hablando

def escuchar(timeout=5, phrase_time_limit=8):
    """Escucha el micrófono y devuelve texto"""
    with sr.Microphone() as fuente:
        recognizer.adjust_for_ambient_noise(fuente, duration=0.3)
        try:
            audio = recognizer.listen(fuente, timeout=timeout, phrase_time_limit=phrase_time_limit)
            texto = recognizer.recognize_google(audio, language=IDIOMA_VOZ)
            return texto.lower().strip()
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception:
            return None

def capturar_nivel_microfono(callback_nivel):
    def _run():
        with sr.Microphone() as fuente:
            while True:
                try:
                    audio_chunk = fuente.stream.read(1024)
                    data = np.frombuffer(audio_chunk, dtype=np.int16)
                    nivel = int(np.abs(data).mean())
                    callback_nivel(nivel)
                except Exception:
                    callback_nivel(0)
    threading.Thread(target=_run, daemon=True).start()