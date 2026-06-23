"""
PANEL B — ANÁLISIS PREDICTIVO
Práctica Calificada 2 - Agentes Inteligentes - USIL
Dataset: House Prices (Kaggle) - Housing.csv
"""

import streamlit as st
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

st.set_page_config(
    page_title="Panel B — Análisis Predictivo | House Prices",
    page_icon="🔮",
    layout="wide",
)

# ==============================================================================
# 1. ENTRENAMIENTO DEL MODELO
# ==============================================================================
@st.cache_resource
def inicializar_modelo_y_columnas():
    # Cargar el dataset (Asegúrate de tener Housing.csv en la misma carpeta)
    df = pd.read_csv("Housing.csv")

    # Preprocesamiento y variables dummy (One-Hot Encoding)
    categorical_cols = ['mainroad', 'guestroom', 'basement', 'hotwaterheating', 'airconditioning', 'prefarea']
    df = pd.get_dummies(df, columns=categorical_cols, drop_first=True)
    df = pd.get_dummies(df, columns=['furnishingstatus'], drop_first=False)

    # Separar características (X) y objetivo (Y)
    X = df.drop(columns=['price'])
    y = df['price']

    # Dividir los datos (60% entrenamiento, 20% validación, 20% prueba)
    X_train_full, X_test, y_train_full, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    X_train, X_val, y_train, y_val = train_test_split(X_train_full, y_train_full, test_size=0.25, random_state=42)

    # Entrenar el Modelo 1: Regresión Lineal Múltiple
    modelo_lineal = LinearRegression()
    modelo_lineal.fit(X_train, y_train)

    return modelo_lineal, X_train.columns.tolist()

# Ejecutar el entrenamiento automáticamente al abrir la app
modelo, columnas_modelo = inicializar_modelo_y_columnas()


# ==============================================================================
# 2. DISEÑO DEL DASHBOARD (Panel B — Análisis Predictivo)
# ==============================================================================
st.title("🔮 Panel B — Análisis Predictivo de Viviendas")
st.subheader("📝 Ingrese las características de la propiedad")

# Crear el formulario con los controles de entrada (Sliders y Selectores)
with st.form("formulario_prediccion"):
    col1, col2 = st.columns(2)

    with col1:
        area = st.slider("Área total (pies cuadrados)", min_value=1000, max_value=15000, value=5000, step=50)
        st.caption(f"≈ {area * 0.092903:,.1f} m²")
        bedrooms = st.selectbox("Número de dormitorios", options=[1, 2, 3, 4, 5, 6], index=2)
        bathrooms = st.selectbox("Número de baños", options=[1, 2, 3, 4], index=0)
        stories = st.selectbox("Número de pisos", options=[1, 2, 3, 4], index=0)

    with col2:
        mainroad = st.selectbox("¿Tiene acceso a vía principal?", options=["yes", "no"])
        guestroom = st.selectbox("¿Tiene cuarto de huéspedes?", options=["yes", "no"])
        basement = st.selectbox("¿Tiene sótano?", options=["yes", "no"])
        hotwaterheating = st.selectbox("¿Tiene calentador de agua?", options=["yes", "no"])
        airconditioning = st.selectbox("¿Tiene aire acondicionado?", options=["yes", "no"])
        parking = st.selectbox("Espacios de estacionamiento", options=[0, 1, 2, 3], index=1)
        prefarea = st.selectbox("¿Está en una zona preferencial?", options=["yes", "no"])
        furnishingstatus = st.selectbox("Estado de amueblado", options=["furnished", "semi-furnished", "unfurnished"])

    enviado = st.form_submit_button("Calcular Predicción de Precio")

# Procesar la predicción cuando el usuario presione el botón
if enviado:
    # Crear el diccionario con las opciones elegidas
    input_dict = {
        'area': area, 'bedrooms': bedrooms, 'bathrooms': bathrooms, 'stories': stories,
        'parking': parking, 'mainroad_yes': 1 if mainroad == "yes" else 0,
        'guestroom_yes': 1 if guestroom == "yes" else 0, 'basement_yes': 1 if basement == "yes" else 0,
        'hotwaterheating_yes': 1 if hotwaterheating == "yes" else 0,
        'airconditioning_yes': 1 if airconditioning == "yes" else 0,
        'prefarea_yes': 1 if prefarea == "yes" else 0,
        'furnishingstatus_semi-furnished': 1 if furnishingstatus == "semi-furnished" else 0,
        'furnishingstatus_unfurnished': 1 if furnishingstatus == "unfurnished" else 0
    }

    # Convertir a DataFrame y ordenar las columnas exactamente como se entrenó
    df_input = pd.DataFrame([input_dict])
    df_input = df_input.reindex(columns=columnas_modelo, fill_value=0)

    # Realizar la inferencia
    prediccion = modelo.predict(df_input)[0]

    # Mostrar el resultado final
    st.subheader("💰 Resultado de la Inferencia")
    st.metric(label="Precio Estimado de la Propiedad", value=f"USD {prediccion:,.2f}")

    st.info(f"""
    **¿Qué significa esta predicción?** El agente inteligente de regresión lineal ha calculado que, basándose en las tendencias del mercado histórico,
    una vivienda con {area} pies cuadrados ({area * 0.092903:,.1f} m²), {bedrooms} dormitorios y las comodidades seleccionadas tiene un valor estimado central de **USD {prediccion:,.2f}**.
    """)
