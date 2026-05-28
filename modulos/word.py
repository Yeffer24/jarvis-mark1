from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from groq import Groq
import os
from config import API_KEY

client = Groq(api_key=API_KEY)

def generar_word(tema, ruta_guardado):
    """Genera un documento Word con contenido sobre el tema dado"""
    try:
        # Pedir a Groq que genere el contenido
        respuesta = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{
                "role": "user",
                "content": f"""Genera un documento Word profesional sobre: {tema}
                
Responde SOLO en este formato JSON exacto:
{{
  "titulo": "Título del documento",
  "subtitulo": "Subtítulo opcional",
  "secciones": [
    {{
      "titulo": "Título de sección",
      "contenido": "Contenido de la sección en párrafos."
    }}
  ]
}}

Sin markdown, sin texto extra. Solo el JSON."""
            }],
            max_tokens=2000,
            temperature=0.7
        )

        import json, re
        raw = respuesta.choices[0].message.content.strip()
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            raw = match.group(0)
        datos = json.loads(raw)

        # Crear el documento Word
        doc = Document()

        # Título principal
        titulo = doc.add_heading(datos.get("titulo", tema), level=0)
        titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Subtítulo
        if datos.get("subtitulo"):
            sub = doc.add_paragraph(datos["subtitulo"])
            sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
            sub.runs[0].italic = True

        doc.add_paragraph()  # espacio

        # Secciones
        for seccion in datos.get("secciones", []):
            doc.add_heading(seccion.get("titulo", ""), level=1)
            doc.add_paragraph(seccion.get("contenido", ""))
            doc.add_paragraph()

        # Determinar ruta final
        ruta = ruta_guardado.strip()

        # Expandir rutas comunes
        aliases = {
            "escritorio":   os.path.join(os.path.expanduser("~"), "Desktop"),
            "desktop":      os.path.join(os.path.expanduser("~"), "Desktop"),
            "documentos":   os.path.join(os.path.expanduser("~"), "Documents"),
            "documents":    os.path.join(os.path.expanduser("~"), "Documents"),
            "descargas":    os.path.join(os.path.expanduser("~"), "Downloads"),
            "downloads":    os.path.join(os.path.expanduser("~"), "Downloads"),
        }

        for alias, carpeta in aliases.items():
            if alias in ruta.lower():
                nombre = f"{tema[:30].replace(' ', '_')}.docx"
                ruta = os.path.join(carpeta, nombre)
                break
        else:
            if not ruta.endswith(".docx"):
                nombre = f"{tema[:30].replace(' ', '_')}.docx"
                ruta = os.path.join(ruta, nombre)

        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        doc.save(ruta)
        print(f"[word] Documento guardado en: {ruta}")
        return ruta

    except Exception as e:
        print(f"[word] Error: {e}")
        return None