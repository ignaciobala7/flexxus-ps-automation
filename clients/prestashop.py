"""
Cliente mejorado para PrestaShop API.
Busca productos, obtiene detalles, sube imágenes y actualiza descripciones.
"""

import os
import requests
from pathlib import Path

PS_API_KEY = os.environ.get("PS_API_KEY", "")
PS_API_URL = os.environ.get("PS_API_URL", "https://shop.infoandina.com/api")


class PrestaShopClient:
    def __init__(self, api_key: str = PS_API_KEY, api_url: str = PS_API_URL):
        self.api_key = api_key
        self.api_url = api_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def _get(self, path: str, params: dict = None) -> dict:
        """GET request"""
        url = f"{self.api_url}{path}"
        resp = requests.get(url, headers=self.headers, params=params, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, payload: dict) -> dict:
        """POST request"""
        url = f"{self.api_url}{path}"
        resp = requests.post(url, headers=self.headers, json=payload, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def _put(self, path: str, payload: dict) -> dict:
        """PUT request"""
        url = f"{self.api_url}{path}"
        resp = requests.put(url, headers=self.headers, json=payload, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def buscar_producto_por_sku(self, sku: str) -> dict | None:
        """Busca un producto por SKU"""
        try:
            data = self._get(f"/products", params={"filter[reference]": sku})
            productos = data.get("products", [])
            if productos:
                return productos[0]
            return None
        except Exception as e:
            print(f"Error buscando SKU {sku}: {e}")
            return None

    def obtener_producto(self, product_id: int) -> dict:
        """Obtiene detalles completos de un producto"""
        try:
            return self._get(f"/products/{product_id}")
        except Exception as e:
            print(f"Error obteniendo producto {product_id}: {e}")
            return {}

    def actualizar_producto(
        self,
        product_id: int,
        description: str = None,
        summary: str = None,
        image_url: str = None,
    ) -> bool:
        """Actualiza descripción, resumen e imagen de un producto"""
        try:
            payload = {"product": {}}

            if description:
                payload["product"]["description"] = description

            if summary:
                payload["product"]["description_short"] = summary

            # Nota: Las imágenes en PS se suben diferente (endpoint especial)
            # Por ahora solo actualizamos descripción

            self._put(f"/products/{product_id}", payload)
            return True

        except Exception as e:
            print(f"Error actualizando producto {product_id}: {e}")
            return False

    def subir_imagen(self, product_id: int, image_url: str) -> bool:
        """Sube una imagen a un producto desde URL"""
        try:
            # Descargar la imagen
            img_resp = requests.get(image_url, timeout=10)
            img_resp.raise_for_status()

            # Preparar para subir a PS
            files = {"image": img_resp.content}
            headers_file = {"Authorization": f"Bearer {self.api_key}"}

            url = f"{self.api_url}/images/products/{product_id}"
            resp = requests.post(url, headers=headers_file, files=files, timeout=20)
            resp.raise_for_status()

            return True

        except Exception as e:
            print(f"Error subiendo imagen a producto {product_id}: {e}")
            return False

    def producto_incompleto(self, producto: dict) -> tuple[bool, list]:
        """Verifica si un producto está incompleto (sin imagen o descripción)"""
        faltante = []

        descripcion = producto.get("description", "").strip()
        if not descripcion:
            faltante.append("descripción")

        images = producto.get("images", [])
        if not images or len(images) == 0:
            faltante.append("imagen")

        return len(faltante) > 0, faltante
