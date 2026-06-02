# Flexxus → PrestaShop Automation

Automatiza la carga de imágenes y descripciones en PrestaShop para productos que llegan desde Flexxus sin estos datos.

## ¿Qué hace?

Cuando productos llegan desde Flexxus a PrestaShop:
- ✅ Llegan con: SKU + Título
- ❌ Faltan: Imagen + Descripción

Esta app **automatiza completar esos datos**:

1. **Ingresás lista de SKU** (copiar-pegar)
2. **App busca automáticamente:**
   - Imagen (desde Google)
   - Descripción detallada (con IA - Google Gemini)
   - Resumen corto (con IA)
3. **Tú revisas y apruebas** (o editas si quieres)
4. **Guardas en PrestaShop** con 1 clic
5. **Exportas CSV** de auditoría

## 🚀 Cómo ejecutar

### Opción 1: Doble clic (Windows)
```
run_app.bat
```

### Opción 2: Terminal
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Luego abre: **http://localhost:8501**

## 📋 Configuración (.env)

```env
# PrestaShop
PS_API_KEY=tu_api_key_aqui
PS_API_URL=https://shop.infoandina.com/api

# Google Gemini (para generar descripciones)
GEMINI_API_KEY=tu_gemini_key_aqui
```

## 📊 Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **APIs**: PrestaShop API, Google Gemini
- **Búsqueda de imágenes**: Google Custom Search API

## 🎯 Flujo completo

```
Ingresa SKU(s)
    ↓
[🔍 Buscar en PS]
    ↓
Encuentra productos incompletos
    ↓
[Generar automáticamente]
  - Imagen (búsqueda)
  - Descripción (Gemini IA)
  - Resumen (Gemini IA)
    ↓
[Preview + Edición manual]
    ↓
[💾 Guardar en PrestaShop]
    ↓
[📥 Exportar CSV]
```

## 📈 Mejoras futuras

- [ ] Búsqueda de imágenes mejorada (Google Custom Search API)
- [ ] Validación de imágenes (que sean del producto correcto)
- [ ] Batch processing desde CSV
- [ ] Historial de cambios
- [ ] Integración con Flexxus API directa

## 📝 Licencia

Privado - Uso interno Club Digital Store

---

**¡Listo para automatizar! 🤖**
