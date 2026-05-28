# CHARVIS — Asistente de IA con control de laptop

Asistente de voz con interfaz gráfica flotante para Windows.
Di "Hola Charvis" y dale órdenes en español.

## Instalación rápida

1. Haz doble clic en `instalar.bat`
2. Abre `config.py` y pon tu API key de Anthropic
3. Ejecuta `python charvis.py`

## Estructura del proyecto

```
charvis/
├── charvis.py          ← punto de entrada, ejecuta esto
├── config.py           ← tu API key y colores
├── requirements.txt    ← librerías necesarias
├── instalar.bat        ← instalador automático Windows
│
├── modulos/
│   ├── interfaz.py     ← ventana flotante con UI
│   ├── voz.py          ← escuchar y hablar
│   ├── cerebro.py      ← conexión con Claude API
│   └── ejecutor.py     ← ejecuta las acciones
│
└── logs/
    └── historial.txt   ← registro de todo lo que hizo
```

## Comandos de ejemplo

- "Hola Charvis" → activa el asistente
- "Abre YouTube"
- "Toma una captura de pantalla"
- "Crea una carpeta llamada Proyectos en el escritorio"
- "Abre cualquier app, carpeta o archivo que tengas en la laptop"
- "Busca en Google el clima de Lima"
- "Bloquea la pantalla"
- "Adiós" → cierra Charvis

## Obtener API key

Ve a https://console.anthropic.com y crea una cuenta gratuita.
