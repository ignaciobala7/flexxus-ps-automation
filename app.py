"""
flexxus-ps-automation — Automatizar carga de imágenes y descripciones en PrestaShop

Flujo:
1. Usuario ingresa lista de SKU (copiar-pegar)
2. App busca en PS y verifica qué falta (imagen/descripción)
3. Genera automáticamente:
   - Imagen (búsqueda automática)
   - Descripción (con IA)
   - Resumen (con IA)
4. Muestra preview
5. Usuario aprueba/edita
6. Guarda en PS
7. Exporta CSV
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from clients.prestashop import PrestaShopClient
from image_search import buscar_imagen_google, procesar_imagen, validar_imagen
from ai_generator import generar_descripcion, generar_resumen

# ── Configuración ──────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Flexxus → PrestaShop Auto",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.title("🤖 Flexxus → PrestaShop Automation")
st.caption("Automatiza imágenes y descripciones para productos de Flexxus en PrestaShop")

# ── Inicialización ─────────────────────────────────────────────────────────

def _init_session():
    if "ready" in st.session_state:
        return

    st.session_state.ps = PrestaShopClient(
        api_key=os.environ.get("PS_API_KEY", ""),
        api_url=os.environ.get("PS_API_URL", ""),
    )
    st.session_state.productos_procesados = []
    st.session_state.ready = True


_init_session()

# ── Paso 1: Ingreso de SKU ─────────────────────────────────────────────────

st.header("Paso 1: Ingresa los SKU a procesar")
st.info("Copia y pega los SKU aquí (uno por línea)")

skus_input = st.text_area(
    "SKU list (copy-paste):",
    height=150,
    placeholder="SKU-001\nSKU-002\nSKU-003",
    key="skus_input",
)

if st.button("🔍 Buscar en PrestaShop", use_container_width=True, type="primary"):
    if not skus_input.strip():
        st.warning("Ingresá al menos un SKU")
    else:
        st.session_state.skus_a_procesar = [
            sku.strip()
            for sku in skus_input.split("\n")
            if sku.strip()
        ]
        st.session_state.productos_encontrados = []
        st.session_state.productos_incompletos = []

        with st.spinner("Buscando en PrestaShop..."):
            for sku in st.session_state.skus_a_procesar:
                prod = st.session_state.ps.buscar_producto_por_sku(sku)
                if prod:
                    st.session_state.productos_encontrados.append(prod)
                    incompleto, faltante = st.session_state.ps.producto_incompleto(prod)
                    if incompleto:
                        st.session_state.productos_incompletos.append({
                            "sku": sku,
                            "producto": prod,
                            "faltante": faltante,
                        })

        st.success(f"✅ {len(st.session_state.productos_encontrados)} encontrados")
        st.info(f"⚠️ {len(st.session_state.productos_incompletos)} incompletos (sin imagen/descripción)")

# ── Paso 2: Procesar incompletos ───────────────────────────────────────────

if "productos_incompletos" in st.session_state and st.session_state.productos_incompletos:
    st.divider()
    st.header("Paso 2: Completar productos incompletos")

    for idx, item in enumerate(st.session_state.productos_incompletos):
        sku = item["sku"]
        prod = item["producto"]
        faltante = item["faltante"]

        with st.container(border=True):
            col_sku, col_nombre = st.columns([1, 3])

            with col_sku:
                st.caption(f"SKU: **{sku}**")

            with col_nombre:
                titulo = prod.get("name", "")
                st.caption(f"Producto: **{titulo}**")

            # Mostrar qué falta
            st.write(f"Faltante: {', '.join(faltante)}")

            # Generar automáticamente
            with st.spinner(f"Generando contenido para {sku}..."):
                marca = prod.get("manufacturer", "")

                if "imagen" in faltante:
                    imagen_url = buscar_imagen_google(titulo, marca)
                    st.write(f"Imagen encontrada: {imagen_url if imagen_url else '❌ No encontrada'}")
                else:
                    imagen_url = None

                if "descripción" in faltante:
                    descripcion = generar_descripcion(titulo, marca)
                    resumen = generar_resumen(titulo, marca)
                else:
                    descripcion = prod.get("description", "")
                    resumen = prod.get("description_short", "")

            # Preview
            st.subheader("Preview")

            if imagen_url:
                st.image(imagen_url, width=200)

            with st.expander("Descripción (editable)"):
                descripcion_editada = st.text_area(
                    "Descripción:",
                    value=descripcion,
                    height=200,
                    key=f"desc_{idx}",
                )

            with st.expander("Resumen (editable)"):
                resumen_editado = st.text_input(
                    "Resumen:",
                    value=resumen,
                    key=f"res_{idx}",
                )

            # Botones
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("✅ Guardar en PS", key=f"guardar_{idx}"):
                    product_id = prod.get("id")
                    exito = st.session_state.ps.actualizar_producto(
                        product_id=product_id,
                        description=descripcion_editada,
                        summary=resumen_editado,
                    )

                    if imagen_url and exito:
                        st.session_state.ps.subir_imagen(product_id, imagen_url)

                    if exito:
                        st.success(f"✅ {sku} guardado en PrestaShop")
                        st.session_state.productos_procesados.append({
                            "sku": sku,
                            "titulo": titulo,
                            "imagen": "✅" if imagen_url else "❌",
                            "descripcion": "✅",
                            "timestamp": datetime.now().isoformat(),
                        })
                    else:
                        st.error(f"❌ Error guardando {sku}")

            with col2:
                if st.button("❌ Rechazar", key=f"rechazar_{idx}"):
                    st.info(f"Rechazado: {sku}")

            with col3:
                st.write("")  # spacer

# ── Paso 3: Exportar CSV ───────────────────────────────────────────────────

if st.session_state.productos_procesados:
    st.divider()
    st.header("Paso 3: Exportar auditoría")

    df = pd.DataFrame(st.session_state.productos_procesados)
    csv = df.to_csv(index=False)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"flexxus_ps_procesados_{timestamp}.csv"

    st.download_button(
        label=f"📥 Descargar CSV: {filename}",
        data=csv,
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
    )

    st.dataframe(df, use_container_width=True)
