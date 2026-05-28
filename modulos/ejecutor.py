import subprocess
import os
import shutil
import webbrowser
import time
import threading
from datetime import datetime
from urllib.parse import quote_plus

_log_callbacks = []

def registrar_callback_log(fn):
    _log_callbacks.append(fn)

def _notificar_log(mensaje, tipo="info"):
    timestamp = datetime.now().strftime("%H:%M:%S")
    linea = f"[{timestamp}] {mensaje}"
    for fn in _log_callbacks:
        fn(linea, tipo)
    os.makedirs("logs", exist_ok=True)
    with open("logs/historial.txt", "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def _obtener_chrome_exe():
    candidatos = [
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for candidato in candidatos:
        if candidato and os.path.exists(candidato):
            return candidato
    return None


def abrir_en_chrome(url):
    url_limpia = str(url).strip()
    chrome = _obtener_chrome_exe()
    if chrome:
        subprocess.Popen([chrome, "--new-tab", url_limpia], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    subprocess.Popen(["cmd", "/c", "start", "chrome", "--new-tab", url_limpia], shell=True)


def abrir_objetivo(destino):
    destino_limpio = str(destino).strip().strip('"').strip("'")
    if not destino_limpio:
        raise ValueError("Destino vacío")

    destino_minuscula = destino_limpio.lower()
    if destino_minuscula.startswith(("http://", "https://", "www.")) or (":" in destino_limpio and " " not in destino_limpio):
        if destino_minuscula.startswith("www."):
            destino_limpio = f"https://{destino_limpio}"
        abrir_en_chrome(destino_limpio)
        return

    if os.path.exists(destino_limpio):
        os.startfile(destino_limpio)
        return

    subprocess.Popen(["cmd", "/c", "start", "", destino_limpio], shell=True)


def buscar_en_google(consulta):
    consulta_limpia = str(consulta).strip()
    url = f"https://www.google.com/search?q={quote_plus(consulta_limpia)}"
    abrir_en_chrome(url)

def ejecutar_codigo(codigo, accion, callback_resultado=None):
    def _run():
        _notificar_log(f"▶ Ejecutando: {accion}", "accion")
        namespace = {
            "subprocess": subprocess,
            "os": os,
            "shutil": shutil,
            "webbrowser": webbrowser,
            "time": time,
            "abrir_en_chrome": abrir_en_chrome,
            "abrir_objetivo": abrir_objetivo,
            "buscar_en_google": buscar_en_google,
            "__builtins__": __builtins__
        }
        try:
            # Limpiar el código si viene con comillas o caracteres raros
            codigo_limpio = codigo.strip().strip('"').strip("'")
            # Si viene como string con \n, convertir a saltos reales
            codigo_limpio = codigo_limpio.replace('\\n', '\n')
            
            print(f"[ejecutor] Corriendo:\n{codigo_limpio}")
            exec(codigo_limpio, namespace)
            _notificar_log(f"✓ Completado: {accion}", "success")
            if callback_resultado:
                callback_resultado(True, accion)
        except Exception as e:
            print(f"[ejecutor] Error: {e}")
            _notificar_log(f"✗ Error: {str(e)}", "error")
            if callback_resultado:
                callback_resultado(False, str(e))

    threading.Thread(target=_run, daemon=True).start()