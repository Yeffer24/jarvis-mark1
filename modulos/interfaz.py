import tkinter as tk
from tkinter import font as tkfont
import threading
import time
import math
import random
from datetime import datetime
from config import *

class CharvisUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JARVIS")
        self.root.geometry("460x700")
        self.root.resizable(False, False)
        self.root.configure(bg="#050510")
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.97)
        self.root.overrideredirect(True)

        self._offset_x = 0
        self._offset_y = 0

        self.estado = "dormido"
        self.microfono_activo = True
        self.historial = []
        self.nivel_mic = 0
        self.onda_puntos = [0] * 50
        self.animacion_angulo = 0
        self.particulas = [(random.randint(0,460), random.randint(0,700), random.uniform(0.2,1.5)) for _ in range(30)]

        self._build_ui()
        self._iniciar_animacion()

    def _build_ui(self):
        self._build_titlebar()
        self._build_orbe()
        self._build_estado()
        self._build_historial()
        self._build_onda()
        self._build_log()
        self._build_controles()

    def _build_titlebar(self):
        bar = tk.Frame(self.root, bg="#08081a", height=42)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        # Logo y título
        logo = tk.Label(bar, text="⬡", bg="#08081a", fg="#b44dff", font=("Consolas", 16))
        logo.pack(side="left", padx=(10,4), pady=8)

        tk.Label(bar, text="JARVIS", bg="#08081a",
                 fg="#ffffff", font=("Consolas", 13, "bold")).pack(side="left", pady=8)

        tk.Label(bar, text="v1.0", bg="#08081a",
                 fg="#6633cc", font=("Consolas", 9)).pack(side="left", padx=4, pady=8)

        # Línea decorativa
        tk.Label(bar, text="◆ SISTEMA ACTIVO ◆", bg="#08081a",
                 fg="#4d0099", font=("Consolas", 8)).pack(side="left", padx=20)

        btn_close = tk.Label(bar, text="⬡", bg="#08081a", fg="#330066",
                             font=("Consolas", 14), cursor="hand2")
        btn_close.pack(side="right", padx=10)
        btn_close.bind("<Button-1>", lambda e: self.root.destroy())
        btn_close.bind("<Enter>", lambda e: btn_close.config(fg="#ff0066"))
        btn_close.bind("<Leave>", lambda e: btn_close.config(fg="#330066"))

        btn_min = tk.Label(bar, text="⬡", bg="#08081a", fg="#330066",
                           font=("Consolas", 14), cursor="hand2")
        btn_min.pack(side="right", padx=2)
        btn_min.bind("<Button-1>", lambda e: self._minimizar())
        btn_min.bind("<Enter>", lambda e: btn_min.config(fg="#b44dff"))
        btn_min.bind("<Leave>", lambda e: btn_min.config(fg="#330066"))

        # Borde inferior de la barra
        sep = tk.Frame(self.root, bg="#b44dff", height=1)
        sep.pack(fill="x")

        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>", self._drag_move)

    def _build_orbe(self):
        frame = tk.Frame(self.root, bg="#050510")
        frame.pack(pady=(12, 0))
        self.canvas_orbe = tk.Canvas(frame, width=200, height=200,
                                      bg="#050510", highlightthickness=0)
        self.canvas_orbe.pack()

    def _build_estado(self):
        self.lbl_estado = tk.Label(self.root, text="◆ SISTEMA EN ESPERA ◆",
                                    bg="#050510", fg="#4d0099",
                                    font=("Consolas", 10, "bold"))
        self.lbl_estado.pack(pady=(4, 0))

        self.lbl_texto = tk.Label(self.root,
                                   text='di "Hola Jarvis" para activarme',
                                   bg="#050510", fg="#330066",
                                   font=("Consolas", 9), wraplength=420)
        self.lbl_texto.pack(pady=(2, 8))

        # Línea separadora decorativa
        sep_frame = tk.Frame(self.root, bg="#050510")
        sep_frame.pack(fill="x", padx=20)
        tk.Frame(sep_frame, bg="#4d0099", height=1).pack(fill="x")

    def _build_historial(self):
        header = tk.Frame(self.root, bg="#050510")
        header.pack(fill="x", padx=14, pady=(8,2))
        tk.Label(header, text="◈", bg="#050510", fg="#b44dff", font=("Consolas", 9)).pack(side="left")
        tk.Label(header, text=" CANAL DE COMUNICACIÓN", bg="#050510",
                 fg="#6633cc", font=("Consolas", 8, "bold")).pack(side="left")

        frame = tk.Frame(self.root, bg="#0a0a1f", bd=0,
                         highlightbackground="#2d0066", highlightthickness=1)
        frame.pack(fill="x", padx=12, pady=(0, 8))

        self.txt_historial = tk.Text(frame, height=6, bg="#0a0a1f",
                                      fg="#e0e0ff", font=("Consolas", 9),
                                      relief="flat", state="disabled",
                                      wrap="word", padx=10, pady=8,
                                      insertbackground="#b44dff",
                                      selectbackground="#4d0099")
        self.txt_historial.pack(fill="x")
        self.txt_historial.tag_config("usuario", foreground="#00ffff")
        self.txt_historial.tag_config("charvis", foreground="#b44dff")
        self.txt_historial.tag_config("sistema", foreground="#4d0099")

    def _build_onda(self):
        header = tk.Frame(self.root, bg="#050510")
        header.pack(fill="x", padx=14, pady=(0,2))
        tk.Label(header, text="◈", bg="#050510", fg="#b44dff", font=("Consolas", 9)).pack(side="left")
        tk.Label(header, text=" SENSOR DE VOZ", bg="#050510",
                 fg="#6633cc", font=("Consolas", 8, "bold")).pack(side="left")

        frame = tk.Frame(self.root, bg="#0a0a1f",
                         highlightbackground="#2d0066", highlightthickness=1)
        frame.pack(fill="x", padx=12, pady=(0, 8))

        self.canvas_onda = tk.Canvas(frame, width=434, height=55,
                                      bg="#0a0a1f", highlightthickness=0)
        self.canvas_onda.pack()

    def _build_log(self):
        header = tk.Frame(self.root, bg="#050510")
        header.pack(fill="x", padx=14, pady=(0,2))
        tk.Label(header, text="◈", bg="#050510", fg="#b44dff", font=("Consolas", 9)).pack(side="left")
        tk.Label(header, text=" REGISTRO DE OPERACIONES", bg="#050510",
                 fg="#6633cc", font=("Consolas", 8, "bold")).pack(side="left")

        frame = tk.Frame(self.root, bg="#0a0a1f",
                         highlightbackground="#2d0066", highlightthickness=1)
        frame.pack(fill="x", padx=12, pady=(0, 8))

        self.txt_log = tk.Text(frame, height=5, bg="#0a0a1f",
                                fg="#e0e0ff", font=("Consolas", 8),
                                relief="flat", state="disabled",
                                wrap="word", padx=10, pady=6)
        self.txt_log.pack(fill="x")
        self.txt_log.tag_config("accion",  foreground="#00ffff")
        self.txt_log.tag_config("success", foreground="#00ff9d")
        self.txt_log.tag_config("error",   foreground="#ff0066")
        self.txt_log.tag_config("info",    foreground="#4d0099")

    def _build_controles(self):
        # Línea decorativa superior
        tk.Frame(self.root, bg="#4d0099", height=1).pack(fill="x", padx=12)

        frame = tk.Frame(self.root, bg="#050510")
        frame.pack(fill="x", padx=12, pady=(8, 12))

        self.btn_mic = tk.Button(frame, text="⬡  MIC ACTIVO",
                                  bg="#0a0a1f", fg="#00ff9d",
                                  font=("Consolas", 9, "bold"),
                                  relief="flat", cursor="hand2",
                                  bd=0, padx=10, pady=8,
                                  activebackground="#1a0033",
                                  activeforeground="#00ff9d",
                                  command=self._toggle_microfono)
        self.btn_mic.pack(side="left", fill="x", expand=True, padx=(0, 4))

        btn_clear = tk.Button(frame, text="⬡  LIMPIAR",
                               bg="#0a0a1f", fg="#4d0099",
                               font=("Consolas", 9),
                               relief="flat", cursor="hand2",
                               bd=0, padx=10, pady=8,
                               activebackground="#1a0033",
                               activeforeground="#b44dff",
                               command=self._limpiar)
        btn_clear.pack(side="left", fill="x", expand=True, padx=4)

        self.btn_top = tk.Button(frame, text="⬡  ANCLADO",
                                  bg="#0a0a1f", fg="#b44dff",
                                  font=("Consolas", 9),
                                  relief="flat", cursor="hand2",
                                  bd=0, padx=10, pady=8,
                                  activebackground="#1a0033",
                                  activeforeground="#b44dff",
                                  command=self._toggle_topmost)
        self.btn_top.pack(side="left", fill="x", expand=True, padx=(4, 0))

    # ─── ANIMACIONES ──────────────────────────────────────────

    def _iniciar_animacion(self):
        self._animar_orbe()
        self._animar_onda()

    def _animar_orbe(self):
        c = self.canvas_orbe
        c.delete("all")
        cx, cy = 100, 100

        # Color según estado
        col = {"dormido": "#2d0066", "escuchando": "#00ffff",
               "pensando": "#b44dff", "hablando": "#ff00ff"}.get(self.estado, "#2d0066")

        col2 = {"dormido": "#1a0033", "escuchando": "#004466",
                "pensando": "#4d0099", "hablando": "#660066"}.get(self.estado, "#1a0033")

        # Partículas de fondo
        for i, (px, py, vel) in enumerate(self.particulas):
            nx = (px + vel) % 200
            ny = py
            self.particulas[i] = (nx, ny, vel)
            alpha_size = random.randint(1, 2)
            c.create_oval(nx-alpha_size, ny-alpha_size, nx+alpha_size, ny+alpha_size,
                          fill=col2, outline="")

        # Anillos hexagonales girando
        for radio, offset, grosor in [(80, 0, 1), (70, 30, 1), (60, 15, 1)]:
            puntos = []
            for i in range(6):
                angulo = math.radians(i * 60 + self.animacion_angulo * 0.5 + offset)
                px = cx + radio * math.cos(angulo)
                py = cy + radio * math.sin(angulo)
                puntos.extend([px, py])
            if len(puntos) >= 4:
                c.create_polygon(puntos, outline=col2, fill="", width=grosor)

        # Anillo exterior girando rápido
        if self.estado != "dormido":
            for i in range(12):
                angulo = math.radians(i * 30 + self.animacion_angulo * 2)
                r1, r2 = 85, 90
                x1 = cx + r1 * math.cos(angulo)
                y1 = cy + r1 * math.sin(angulo)
                x2 = cx + r2 * math.cos(angulo)
                y2 = cy + r2 * math.sin(angulo)
                c.create_line(x1, y1, x2, y2, fill=col, width=2)

        # Pulso central
        pulso = math.sin(self.animacion_angulo * 0.08) * 6
        r_nucleo = 38 + pulso if self.estado != "dormido" else 38

        # Núcleo con gradiente simulado
        for r in range(int(r_nucleo), 0, -3):
            intensidad = int(255 * r / r_nucleo)
            if self.estado == "escuchando":
                color_r = f"#00{intensidad//4:02x}{intensidad//2:02x}"
            elif self.estado == "pensando":
                color_r = f"#{intensidad//2:02x}00{intensidad:02x}"
            elif self.estado == "hablando":
                color_r = f"#{intensidad:02x}00{intensidad:02x}"
            else:
                color_r = f"#{intensidad//8:02x}00{intensidad//4:02x}"
            try:
                c.create_oval(cx-r, cy-r, cx+r, cy+r, fill=color_r, outline="")
            except:
                pass

        # Borde del núcleo
        c.create_oval(cx-r_nucleo, cy-r_nucleo, cx+r_nucleo, cy+r_nucleo,
                      outline=col, width=2, fill="")

        # Símbolo central
        simbolo = {"dormido": "⬡", "escuchando": "◉",
                   "pensando": "⟳", "hablando": "⬡"}.get(self.estado, "⬡")
        c.create_text(cx, cy, text=simbolo, fill=col,
                      font=("Consolas", 20, "bold"))

        # Cruz de mira
        largo = 15
        c.create_line(cx-largo, cy, cx-8, cy, fill=col2, width=1)
        c.create_line(cx+8, cy, cx+largo, cy, fill=col2, width=1)
        c.create_line(cx, cy-largo, cx, cy-8, fill=col2, width=1)
        c.create_line(cx, cy+8, cx, cy+largo, fill=col2, width=1)

        self.animacion_angulo = (self.animacion_angulo + 2) % 360
        self.root.after(40, self._animar_orbe)

    def _animar_onda(self):
        c = self.canvas_onda
        c.delete("all")
        w, h = 434, 55
        mid = h // 2
        n = len(self.onda_puntos)

        if self.microfono_activo and self.estado == "escuchando":
            nuevo = min(self.nivel_mic / 6, mid - 6)
            nuevo += random.uniform(-3, 3)
            self.onda_puntos.pop(0)
            self.onda_puntos.append(nuevo)
            color = "#00ffff"
            color2 = "#004466"
        elif self.estado == "hablando":
            for i in range(n):
                v = math.sin((self.animacion_angulo + i * 12) * 0.1) * 16
                v += math.sin((self.animacion_angulo * 2 + i * 8) * 0.07) * 8
                self.onda_puntos[i] = v
            color = "#ff00ff"
            color2 = "#660066"
        elif self.estado == "pensando":
            for i in range(n):
                v = math.sin((self.animacion_angulo + i * 20) * 0.06) * 10
                self.onda_puntos[i] = v
            color = "#b44dff"
            color2 = "#4d0099"
        else:
            self.onda_puntos = [random.uniform(-1.5, 1.5) for _ in range(n)]
            color = "#2d0066"
            color2 = "#1a0033"

        # Línea de onda doble (efecto espejo)
        puntos_top = []
        puntos_bot = []
        for i, val in enumerate(self.onda_puntos):
            x = int(i * w / n)
            puntos_top.extend([x, int(mid - abs(val))])
            puntos_bot.extend([x, int(mid + abs(val))])

        if len(puntos_top) >= 4:
            c.create_line(puntos_top, fill=color2, width=1, smooth=True)
            c.create_line(puntos_bot, fill=color2, width=1, smooth=True)
            # Línea central más brillante
            puntos_mid = []
            for i, val in enumerate(self.onda_puntos):
                x = int(i * w / n)
                puntos_mid.extend([x, int(mid - val)])
            c.create_line(puntos_mid, fill=color, width=2, smooth=True)

        # Línea central de referencia
        c.create_line(0, mid, w, mid, fill="#1a0033", width=1, dash=(4,4))

        self.root.after(35, self._animar_onda)

    # ─── MÉTODOS PÚBLICOS ────────────────────────────────────

    def set_estado(self, estado, texto=""):
        self.estado = estado
        labels = {
            "dormido":    ("◆ SISTEMA EN ESPERA ◆",    "#4d0099"),
            "escuchando": ("◉ ESCUCHANDO SEÑAL ◉",     "#00ffff"),
            "pensando":   ("⟳ PROCESANDO ⟳",           "#b44dff"),
            "hablando":   ("◆ TRANSMITIENDO ◆",        "#ff00ff"),
        }
        label, color = labels.get(estado, ("◆", "#4d0099"))
        self.lbl_estado.config(text=label, fg=color)
        if texto:
            self.lbl_texto.config(text=texto,
                fg=color if estado != "dormido" else "#330066")

    def agregar_mensaje(self, quien, texto):
        self.txt_historial.config(state="normal")
        ts = datetime.now().strftime("%H:%M")
        if quien == "usuario":
            self.txt_historial.insert("end", f"[{ts}] TÚ › {texto}\n", "usuario")
        elif quien == "charvis":
            self.txt_historial.insert("end", f"[{ts}] CHARVIS › {texto}\n", "charvis")
        else:
            self.txt_historial.insert("end", f"{texto}\n", "sistema")
        self.txt_historial.see("end")
        self.txt_historial.config(state="disabled")

    def agregar_log(self, linea, tipo="info"):
        self.txt_log.config(state="normal")
        self.txt_log.insert("end", linea + "\n", tipo)
        self.txt_log.see("end")
        self.txt_log.config(state="disabled")

    def set_nivel_mic(self, nivel):
        self.nivel_mic = nivel

    def _toggle_microfono(self):
        self.microfono_activo = not self.microfono_activo
        if self.microfono_activo:
            self.btn_mic.config(text="⬡  MIC ACTIVO", fg="#00ff9d")
        else:
            self.btn_mic.config(text="⬡  MIC APAGADO", fg="#ff0066")
            self.set_estado("dormido", "micrófono desactivado")

    def _limpiar(self):
        self.txt_historial.config(state="normal")
        self.txt_historial.delete("1.0", "end")
        self.txt_historial.config(state="disabled")
        self.txt_log.config(state="normal")
        self.txt_log.delete("1.0", "end")
        self.txt_log.config(state="disabled")

    def _toggle_topmost(self):
        actual = self.root.attributes('-topmost')
        self.root.attributes('-topmost', not actual)
        color = "#b44dff" if not actual else "#4d0099"
        self.btn_top.config(fg=color)

    def _minimizar(self):
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind("<Map>", lambda e: self._restaurar())

    def _restaurar(self):
        self.root.overrideredirect(True)
        self.root.unbind("<Map>")

    def _drag_start(self, event):
        self._offset_x = event.x
        self._offset_y = event.y

    def _drag_move(self, event):
        x = self.root.winfo_pointerx() - self._offset_x
        y = self.root.winfo_pointery() - self._offset_y
        self.root.geometry(f"+{x}+{y}")

    def microfono_esta_activo(self):
        return self.microfono_activo