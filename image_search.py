"""
Búsqueda automática de imágenes desde Google/Bing.
Descarga la mejor imagen basada en marca + título.
"""

import requests
from bing_image_downloader import downloader
import io
from PIL import Image


def buscar_imagen(titulo: str, marca: str = "") -> str | None:
    """
    Busca una imagen en Bing basada en título y marca.
    Retorna la URL de la imagen encontrada.
    """
    query = f"{marca} {titulo}".strip()

    try:
        # Descargar una sola imagen de Bing
        downloader.download(
            query,
            limit=1,
            output_dir="dataset",
            adult_filter_off=True,
            force_replace=True,
            timeout=15,
        )

        # Nota: bing_image_downloader descarga a carpeta local
        # Para producción, mejor usar Google Custom Search API
        # Este es un fallback básico

        return None  # Retornar None por ahora, implementar con API real

    except Exception as e:
        print(f"Error buscando imagen: {e}")
        return None


def buscar_imagen_google(titulo: str, marca: str = "") -> str | None:
    """
    Busca imagen usando Google Custom Search API.
    (Requiere: GOOGLE_SEARCH_API_KEY en .env)
    """
    import os

    google_api_key = os.environ.get("GOOGLE_SEARCH_API_KEY")
    google_search_engine_id = os.environ.get("GOOGLE_SEARCH_ENGINE_ID")

    if not google_api_key or not google_search_engine_id:
        print("Google Custom Search API no configurada")
        return None

    query = f"{marca} {titulo} producto".strip()

    try:
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "q": query,
            "cx": google_search_engine_id,
            "key": google_api_key,
            "searchType": "image",
            "num": 1,
        }

        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()

        items = resp.json().get("items", [])
        if items:
            # Retornar URL de la primera imagen encontrada
            return items[0].get("link")

        return None

    except Exception as e:
        print(f"Error en Google Custom Search: {e}")
        return None


def validar_imagen(image_url: str) -> bool:
    """Valida que la URL de imagen sea válida y descargable"""
    try:
        resp = requests.head(image_url, timeout=5)
        return resp.status_code == 200
    except Exception:
        return False


def procesar_imagen(image_url: str, width: int = 400, height: int = 500) -> bytes:
    """
    Descarga y procesa una imagen.
    Redimensiona a 400x500px con fondo blanco.
    """
    try:
        resp = requests.get(image_url, timeout=10)
        resp.raise_for_status()

        img = Image.open(io.BytesIO(resp.content))

        # Convertir a RGB si es necesario
        if img.mode != "RGB":
            img = img.convert("RGB")

        # Redimensionar manteniendo proporción
        img.thumbnail((width, height), Image.Resampling.LANCZOS)

        # Crear canvas blanco
        canvas = Image.new("RGB", (width, height), "white")
        offset = (
            (width - img.width) // 2,
            (height - img.height) // 2,
        )
        canvas.paste(img, offset)

        # Guardar en bytes
        output = io.BytesIO()
        canvas.save(output, format="JPEG", quality=90)
        return output.getvalue()

    except Exception as e:
        print(f"Error procesando imagen: {e}")
        return None
