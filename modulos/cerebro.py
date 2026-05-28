from groq import Groq
import json
import re
from config import API_KEY

client = Groq(api_key=API_KEY)

# Estado de conversación para Word
_estado_word = {
    "esperando_tema": False,
    "esperando_ruta": False,
    "tema": None
}

SYSTEM_PROMPT = """Eres Charvis, un asistente de IA que controla una laptop con Windows.
El usuario te habla por voz y tú ejecutas acciones reales en su computadora.

Responde SIEMPRE en este formato JSON exacto (sin texto extra, sin markdown, sin bloques de codigo):
{"accion": "descripcion corta", "codigo": "codigo python o null", "respuesta": "texto corto para voz"}

MÚSICA Y YOUTUBE:
Cuando el usuario diga "pon", "reproduce", "ponme", "quiero escuchar", o un nombre de artista o canción:
- "pon anuel": {"accion": "reproducir anuel", "codigo": "from modulos.youtube import reproducir_en_youtube; reproducir_en_youtube('anuel aa')", "respuesta": "Poniendo anuel"}
- "reproduce bad bunny": {"accion": "reproducir bad bunny", "codigo": "from modulos.youtube import reproducir_en_youtube; reproducir_en_youtube('bad bunny')", "respuesta": "Poniendo bad bunny"}
- "ponme reggaeton": {"accion": "reproducir reggaeton", "codigo": "from modulos.youtube import reproducir_en_youtube; reproducir_en_youtube('reggaeton mix 2024')", "respuesta": "Poniendo reggaeton"}

APPS:
- Abrir Chrome:      {"accion": "abrir chrome", "codigo": "subprocess.Popen(['start','chrome'],shell=True)", "respuesta": "Abriendo Chrome"}
- Abrir WhatsApp:    {"accion": "abrir whatsapp", "codigo": "subprocess.Popen(['start','whatsapp:'],shell=True)", "respuesta": "Abriendo WhatsApp"}
- Abrir Spotify:     {"accion": "abrir spotify", "codigo": "subprocess.Popen(['start','spotify:'],shell=True)", "respuesta": "Abriendo Spotify"}
- Abrir Word:        {"accion": "abrir word", "codigo": "subprocess.Popen([r'C:/Program Files/Microsoft Office/root/Office16/WINWORD.EXE'])", "respuesta": "Abriendo Word"}
- Abrir Discord:     {"accion": "abrir discord", "codigo": "subprocess.Popen(['start','discord:'],shell=True)", "respuesta": "Abriendo Discord"}
- Abrir Notepad:     {"accion": "abrir notepad", "codigo": "subprocess.Popen(['notepad'])", "respuesta": "Abriendo bloc de notas"}
- Abrir Calculadora: {"accion": "abrir calculadora", "codigo": "subprocess.Popen(['calc'])", "respuesta": "Abriendo calculadora"}
- Abrir Explorador:  {"accion": "abrir explorador", "codigo": "subprocess.Popen(['explorer'])", "respuesta": "Abriendo explorador"}

WEB:
- Buscar en Google:  {"accion": "buscar", "codigo": "subprocess.Popen(['start','chrome','https://www.google.com/search?q=BUSQUEDA'],shell=True)", "respuesta": "Buscando en Google"}
- Abrir YouTube:     {"accion": "abrir youtube", "codigo": "subprocess.Popen(['start','chrome','https://youtube.com'],shell=True)", "respuesta": "Abriendo YouTube"}
- Abrir Netflix:     {"accion": "abrir netflix", "codigo": "subprocess.Popen(['start','chrome','https://netflix.com'],shell=True)", "respuesta": "Abriendo Netflix"}
- Abrir Instagram:   {"accion": "abrir instagram", "codigo": "subprocess.Popen(['start','chrome','https://instagram.com'],shell=True)", "respuesta": "Abriendo Instagram"}
- Abrir TikTok:      {"accion": "abrir tiktok", "codigo": "subprocess.Popen(['start','chrome','https://tiktok.com'],shell=True)", "respuesta": "Abriendo TikTok"}

SISTEMA:
- Screenshot:        {"accion": "captura", "codigo": "import pyautogui; pyautogui.screenshot().save('captura.png')", "respuesta": "Captura tomada"}
- Subir volumen:     {"accion": "subir volumen", "codigo": "import pyautogui; [pyautogui.hotkey('volumeup') for _ in range(5)]", "respuesta": "Subiendo volumen"}
- Bajar volumen:     {"accion": "bajar volumen", "codigo": "import pyautogui; [pyautogui.hotkey('volumedown') for _ in range(5)]", "respuesta": "Bajando volumen"}
- Silenciar:         {"accion": "silenciar", "codigo": "import pyautogui; pyautogui.hotkey('volumemute')", "respuesta": "Silenciado"}
- Bloquear PC:       {"accion": "bloquear", "codigo": "import ctypes; ctypes.windll.user32.LockWorkStation()", "respuesta": "Bloqueando PC"}
- Apagar PC:         {"accion": "apagar", "codigo": "import os; os.system('shutdown /s /t 5')", "respuesta": "Apagando en 5 segundos"}

IMPORTANTE: Devuelve SOLO el JSON en una sola linea. Sin markdown. Sin explicaciones."""


def _extraer_musica(orden):
    texto = orden.strip().lower()
    patrones = [
        r"^(?:pon(?:me)?|reproduce|reproduc[eae]?|quiero escuchar|toca|play)\s+(?:la\s+)?(?:cancion|canción|musica|música)?\s*(.+)$",
        r"^(?:pon(?:me)?|reproduce|reproduc[eae]?|quiero escuchar|toca|play)\s+(.+)$",
    ]
    for patron in patrones:
        match = re.match(patron, texto, re.IGNORECASE)
        if match:
            tema = match.group(1).strip()
            tema = re.sub(r"^(?:de|del|la|el|una|un)\s+", "", tema, flags=re.IGNORECASE).strip()
            if tema:
                return {
                    "accion": "reproducir musica",
                    "codigo": f"from modulos.youtube import reproducir_en_youtube; reproducir_en_youtube({tema!r})",
                    "respuesta": f"Reproduciendo {tema}"
                }
    return None


def limpiar_json(raw):
    raw = raw.strip()
    if "```" in raw:
        partes = raw.split("```")
        for p in partes:
            p = p.strip()
            if p.startswith("json"):
                p = p[4:]
            if p.strip().startswith("{"):
                raw = p.strip()
                break
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        raw = match.group(0)
    return raw.strip()


def procesar_orden(orden, historial=[]):
    global _estado_word
    texto = orden.strip().lower()

    # ── FLUJO WORD ────────────────────────────────────────────

    # Paso 3: usuario dice dónde guardar
    if _estado_word["esperando_ruta"] and _estado_word["tema"]:
        tema = _estado_word["tema"]
        ruta = orden.strip()
        _estado_word = {"esperando_tema": False, "esperando_ruta": False, "tema": None}
        return {
            "accion": "generar word",
            "codigo": f"from modulos.word import generar_word; generar_word({tema!r}, {ruta!r})",
            "respuesta": f"Generando el documento sobre {tema}, un momento."
        }

    # Paso 2: usuario dice el tema
    if _estado_word["esperando_tema"]:
        _estado_word["tema"] = orden.strip()
        _estado_word["esperando_tema"] = False
        _estado_word["esperando_ruta"] = True
        return {
            "accion": "preguntar ruta",
            "codigo": None,
            "respuesta": f"Perfecto, ¿dónde lo guardo? Di escritorio, documentos o descargas."
        }

    # Paso 1: usuario pide generar un Word
    if any(p in texto for p in ["genera un word", "generar word", "crea un word",
                              "hacer un word", "crea un documento", "genera un documento",
                              "hacer un documento", "generar documento",
                              "generame un word", "puedes generarme", "puedes crear",
                              "puedes hacerme un word", "hazme un word", "hazme un documento",
                              "quiero un word", "quiero un documento", "necesito un word",
                              "necesito un documento", "puedes hacer un word",
                              "puedes hacer un documento", "generame", "crear documento"]):
        _estado_word["esperando_tema"] = True
        _estado_word["esperando_ruta"] = False
        _estado_word["tema"] = None
        return {
            "accion": "preguntar tema word",
            "codigo": None,
            "respuesta": "Claro, ¿de qué quieres que trate el documento?"
        }

    # ── MÚSICA ───────────────────────────────────────────────
    musica = _extraer_musica(orden)
    if musica:
        return musica

    # ── GROQ para el resto ───────────────────────────────────
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    mensajes += historial
    mensajes.append({"role": "user", "content": orden})

    respuesta = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=mensajes,
        max_tokens=300,
        temperature=0.1
    )

    raw = respuesta.choices[0].message.content
    print(f"[cerebro] Respuesta raw: {raw}")

    raw_limpio = limpiar_json(raw)
    datos = json.loads(raw_limpio)
    return datos