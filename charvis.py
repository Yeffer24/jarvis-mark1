"""
╔══════════════════════════════════════════╗
║          CHARVIS  —  v1.0               ║
║   Asistente de voz con control total    ║
║   Di "Hola Jarvis" para activarte       ║
╚══════════════════════════════════════════╝
"""

import tkinter as tk
import threading
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from modulos.interfaz import CharvisUI
from modulos.voz import hablar, escuchar, esta_hablando
from modulos.cerebro import procesar_orden
from modulos.ejecutor import ejecutar_codigo, registrar_callback_log
from config import WAKE_WORDS

ui: CharvisUI = None
historial_claude = []

def on_log(linea, tipo):
    if ui:
        ui.root.after(0, lambda l=linea, t=tipo: ui.agregar_log(l, t))

def on_resultado_ejecucion(exito, detalle):
    pass

def escuchar_respuesta_voz(pregunta, timeout=8):
    """Pregunta en voz alta y espera respuesta hablada"""
    ui.root.after(0, lambda r=pregunta: ui.agregar_mensaje("charvis", r))
    ui.root.after(0, lambda r=pregunta: ui.set_estado("hablando", r))
    hablar(pregunta)  # bloqueante — espera que termine

    ui.root.after(0, lambda: ui.set_estado("escuchando", "te escucho..."))
    ui.root.after(0, lambda: ui.agregar_log("[esperando respuesta...]", "info"))

    respuesta = None
    intentos = 0
    while not respuesta and intentos < 3:
        respuesta = escuchar(timeout=timeout)
        intentos += 1

    if respuesta:
        ui.root.after(0, lambda r=respuesta: ui.agregar_mensaje("usuario", r))

    return respuesta

def procesar_con_followup(orden):
    """Procesa orden y maneja preguntas de seguimiento por voz"""
    datos = procesar_orden(orden, historial_claude)

    # Si no hay código, Charvis necesita más info — pregunta por voz
    while datos.get("codigo") is None and datos.get("respuesta"):
        pregunta = datos["respuesta"]

        respuesta_usuario = escuchar_respuesta_voz(pregunta)

        if not respuesta_usuario:
            hablar("No te escuché, cancelando.")
            return None

        historial_claude.append({"role": "assistant", "content": pregunta})
        historial_claude.append({"role": "user", "content": respuesta_usuario})

        ui.root.after(0, lambda: ui.set_estado("pensando", "procesando..."))
        datos = procesar_orden(respuesta_usuario, historial_claude)

    return datos

def loop_agente():
    global historial_claude

    registrar_callback_log(on_log)
    ui.root.after(0, lambda: ui.agregar_log('[sistema] Charvis listo. Di "Hola Jarvis".', "info"))

    while True:
        ui.root.after(0, lambda: ui.set_estado("dormido", 'di "Hola Jarvis" para activarme'))

        # Esperar wake word
        while True:
            if not ui.microfono_esta_activo():
                time.sleep(0.5)
                continue
            texto = escuchar(timeout=8)
            if texto:
                print(f"[captado]: {texto}")
                ui.root.after(0, lambda t=texto: ui.agregar_log(f"[mic] {t}", "info"))
                if any(wake in texto for wake in WAKE_WORDS):
                    break

        # Activado — hablar es bloqueante, espera que termine sola
        ui.root.after(0, lambda: ui.set_estado("escuchando", "te escucho..."))
        hablar("Dime")

        # Escuchar orden
        ui.root.after(0, lambda: ui.agregar_log("[esperando orden...]", "info"))
        orden = None
        intentos = 0
        while not orden and intentos < 3:
            orden = escuchar(timeout=6)
            intentos += 1

        if not orden:
            hablar("No te escuché. Vuelve a llamarme.")
            continue

        ui.root.after(0, lambda o=orden: ui.agregar_mensaje("usuario", o))
        ui.root.after(0, lambda: ui.set_estado("pensando", "procesando..."))

        if any(p in orden for p in ["adiós", "hasta luego", "apágate", "ciérrate"]):
            hablar("Hasta luego.")
            ui.root.after(1000, ui.root.destroy)
            break

        try:
            datos = procesar_con_followup(orden)

            if datos is None:
                continue

            historial_claude.append({"role": "user", "content": orden})
            historial_claude.append({"role": "assistant", "content": str(datos)})
            if len(historial_claude) > 20:
                historial_claude = historial_claude[-20:]

            respuesta = datos.get("respuesta", "Listo.")
            accion    = datos.get("accion", "")
            codigo    = datos.get("codigo")

            ui.root.after(0, lambda r=respuesta: ui.agregar_mensaje("charvis", r))
            ui.root.after(0, lambda r=respuesta: ui.set_estado("hablando", r))

            hablar(respuesta)  # bloqueante

            if codigo and codigo not in [None, "null", ""]:
                ui.root.after(0, lambda a=accion: ui.agregar_log(f"[ejecutando] {a}", "accion"))
                ejecutar_codigo(codigo, accion, on_resultado_ejecucion)

        except Exception as e:
            msg = "Hubo un error."
            ui.root.after(0, lambda: ui.agregar_mensaje("charvis", msg))
            ui.root.after(0, lambda err=str(e): ui.agregar_log(f"[error] {err}", "error"))
            hablar(msg)
            print(f"[error detallado] {e}")

def main():
    global ui
    os.makedirs("logs", exist_ok=True)

    ventana = tk.Tk()
    ui = CharvisUI(ventana)
    ui.microfono_activo = True

    hilo = threading.Thread(target=loop_agente, daemon=True)
    hilo.start()

    ventana.update_idletasks()
    ancho = ventana.winfo_width()
    alto  = ventana.winfo_height()
    sw    = ventana.winfo_screenwidth()
    sh    = ventana.winfo_screenheight()
    ventana.geometry(f"+{sw - ancho - 20}+{sh - alto - 60}")

    ventana.mainloop()

if __name__ == "__main__":
    main()