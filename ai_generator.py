"""
Generación automática de descripciones y resúmenes con Google Gemini.
"""

import os
import google.generativeai as genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")


def generar_descripcion(titulo: str, marca: str = "") -> str:
    """
    Genera una descripción detallada de un producto usando Gemini.
    """
    if not GEMINI_API_KEY:
        return f"Producto: {titulo}"

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-pro")

    prompt = f"""Genera una descripción de producto detallada y profesional en HTML para PrestaShop.
    
Datos del producto:
- Título: {titulo}
- Marca: {marca}

La descripción debe:
1. Ser detallada (200-300 palabras)
2. Incluir especificaciones técnicas (si las conoces)
3. Estar formateada en HTML con:
   - Párrafos <p>
   - Listas <ul><li> para características
   - Información técnica clara
4. Ser SEO-friendly
5. Atractiva para compradores

Retorna SOLO el HTML, sin explicaciones."""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generando descripción: {e}")
        return f"<p>{titulo}</p>"


def generar_resumen(titulo: str, marca: str = "") -> str:
    """
    Genera un resumen corto (1-2 líneas) para el producto.
    """
    if not GEMINI_API_KEY:
        return titulo[:100]

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-pro")

    prompt = f"""Genera un resumen corto (máximo 1 línea, 80-120 caracteres) para un producto en PrestaShop.

Datos:
- Título: {titulo}
- Marca: {marca}

El resumen debe ser:
- Atractivo
- Conciso
- Que resuma la esencia del producto
- Sin HTML

Retorna SOLO el texto, sin comillas ni explicaciones."""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generando resumen: {e}")
        return titulo[:100]


def enriquecer_producto(titulo: str, marca: str = "", generar_desc: bool = True, generar_res: bool = True) -> dict:
    """
    Enriquece un producto generando descripción y resumen.
    """
    resultado = {
        "titulo": titulo,
        "marca": marca,
        "descripcion": None,
        "resumen": None,
    }

    if generar_desc:
        resultado["descripcion"] = generar_descripcion(titulo, marca)

    if generar_res:
        resultado["resumen"] = generar_resumen(titulo, marca)

    return resultado
