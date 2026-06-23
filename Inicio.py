"""
INICIO — Dashboard House Prices
Práctica Calificada 2 - Agentes Inteligentes - USIL 2026-1

Para ejecutar:
    streamlit run Inicio.py
"""

import streamlit as st

st.set_page_config(
    page_title="Dashboard House Prices | USIL",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Dashboard de Predicción de Precios de Viviendas")

st.markdown(
    """
    Bienvenido al dashboard interactivo desarrollado para la **Práctica Calificada 2**
    del curso **Agentes Inteligentes** — USIL 2026-1.

    Este sistema integra técnicas de análisis de datos y modelamiento predictivo
    sobre el dataset **House Prices** (Kaggle), con el objetivo de estimar el precio
    de venta de una vivienda a partir de sus características.

    👉 Usa el menú de la barra lateral para navegar entre los dos paneles:
    """
)

col1, col2 = st.columns(2)

with col1:
    st.info(
        """
        ### 📊 Panel A — Análisis de Datos
        Explora el dataset de forma interactiva: filtros por área, precio,
        habitaciones y otras características. Incluye KPIs, estadísticos
        descriptivos y visualizaciones (histograma, dispersión, mapa de calor
        y comparaciones por categoría).
        """
    )

with col2:
    st.success(
        """
        ### 🔮 Panel B — Análisis Predictivo
        Ingresa las características de una vivienda (área, dormitorios, baños,
        comodidades, etc.) y obtén una predicción del precio estimado usando
        el modelo de Regresión Lineal Múltiple entrenado sobre el dataset.
        """
    )

st.divider()

st.markdown(
    """
    **Equipo:**
    Taboada Caceres, Cesar Rodrigo · Solari Hipólito, María Sofia ·
    Cardenas Barreto, Joaquin · Ruiz Vega, Leandro Jose

    **Curso:** Agentes Inteligentes · **Docente:** Jose Herrera
    """
)
