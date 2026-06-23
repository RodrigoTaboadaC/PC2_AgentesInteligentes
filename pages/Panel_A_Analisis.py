"""
PANEL A — ANÁLISIS DE DATOS (EDA Interactivo)
Práctica Calificada 2 - Agentes Inteligentes - USIL
Dataset: House Prices (Kaggle) - Housing.csv
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ──────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN DE LA PÁGINA
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Panel A — Análisis de Datos | House Prices",
    page_icon="🏠",
    layout="wide",
)

# ──────────────────────────────────────────────────────────────────────────
# CARGA DE DATOS (con cache para no releer el CSV en cada interacción)
# ──────────────────────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    df = pd.read_csv("Housing.csv")
    df["area_m2"] = (df["area"] * 0.092903).round(1)
    traduccion_furnish = {
        "furnished": "Amoblado",
        "semi-furnished": "Semi-amoblado",
        "unfurnished": "Sin amoblar",
    }
    df["furnishingstatus_es"] = df["furnishingstatus"].map(traduccion_furnish)
    return df

df = cargar_datos()

TRAD_FURNISH = {
    "furnished": "Amoblado",
    "semi-furnished": "Semi-amoblado",
    "unfurnished": "Sin amoblar",
}
TRAD_FURNISH_INV = {v: k for k, v in TRAD_FURNISH.items()}

# Diccionario de traducción de columnas (para mostrar la tabla final en español)
TRAD_COLUMNAS = {
    "price": "Precio (USD)",
    "area": "Área (sq ft)",
    "area_m2": "Área (m²)",
    "bedrooms": "Habitaciones",
    "bathrooms": "Baños",
    "stories": "Pisos",
    "mainroad": "Vía principal",
    "guestroom": "Cuarto de huéspedes",
    "basement": "Sótano",
    "hotwaterheating": "Calentador de agua",
    "airconditioning": "Aire acondicionado",
    "parking": "Estacionamientos",
    "prefarea": "Zona preferencial",
    "furnishingstatus": "Estado de amoblado (orig.)",
    "furnishingstatus_es": "Estado de amoblado",
}

# ──────────────────────────────────────────────────────────────────────────
# ENCABEZADO
# ──────────────────────────────────────────────────────────────────────────
st.title("🏠 Panel A — Análisis Exploratorio de Datos")
st.markdown(
    "Explora el dataset **House Prices** de forma interactiva. Usa los filtros "
    "de la barra lateral para segmentar las viviendas y observar cómo cambian "
    "los KPIs y los gráficos en tiempo real."
)
st.divider()

# ──────────────────────────────────────────────────────────────────────────
# SIDEBAR — FILTROS / CONTROLES
# ──────────────────────────────────────────────────────────────────────────
st.sidebar.header("🔎 Filtros")

# --- Filtro por rango numérico: área ---
area_min, area_max = int(df["area"].min()), int(df["area"].max())
rango_area = st.sidebar.slider(
    "Área (pies² / sq ft)",
    min_value=area_min,
    max_value=area_max,
    value=(area_min, area_max),
)
m2_min = round(rango_area[0] * 0.092903, 1)
m2_max = round(rango_area[1] * 0.092903, 1)
st.sidebar.caption(f"≈ {m2_min:,} m² – {m2_max:,} m²")

# --- Filtro por rango numérico: precio ---
precio_min, precio_max = int(df["price"].min()), int(df["price"].max())
rango_precio = st.sidebar.slider(
    "Precio (USD)",
    min_value=precio_min,
    max_value=precio_max,
    value=(precio_min, precio_max),
    step=50000,
    format="$%d",
)

# --- Filtro por categoría: dormitorios ---
opciones_hab = sorted(df["bedrooms"].unique())
hab_sel = st.sidebar.multiselect(
    "Número de habitaciones",
    options=opciones_hab,
    default=opciones_hab,
)

# --- Filtro por categoría: baños ---
opciones_banos = sorted(df["bathrooms"].unique())
banos_sel = st.sidebar.multiselect(
    "Número de baños",
    options=opciones_banos,
    default=opciones_banos,
)

# --- Filtro por categoría: zona preferencial ---
prefarea_sel = st.sidebar.radio(
    "Zona preferencial",
    options=["Todas", "Sí", "No"],
    index=0,
)

# --- Filtro por categoría: aire acondicionado ---
ac_sel = st.sidebar.radio(
    "Aire acondicionado",
    options=["Todas", "Sí", "No"],
    index=0,
)

# --- Filtro por categoría: estado de amoblado (en español) ---
opciones_furnish_es = df["furnishingstatus_es"].unique().tolist()
furnish_sel_es = st.sidebar.multiselect(
    "Estado de amoblado",
    options=opciones_furnish_es,
    default=opciones_furnish_es,
)
furnish_sel = [TRAD_FURNISH_INV[v] for v in furnish_sel_es]

# ──────────────────────────────────────────────────────────────────────────
# APLICAR FILTROS
# ──────────────────────────────────────────────────────────────────────────
df_f = df[
    (df["area"].between(rango_area[0], rango_area[1]))
    & (df["price"].between(rango_precio[0], rango_precio[1]))
    & (df["bedrooms"].isin(hab_sel))
    & (df["bathrooms"].isin(banos_sel))
    & (df["furnishingstatus"].isin(furnish_sel))
]

if prefarea_sel != "Todas":
    valor = "yes" if prefarea_sel == "Sí" else "no"
    df_f = df_f[df_f["prefarea"] == valor]

if ac_sel != "Todas":
    valor = "yes" if ac_sel == "Sí" else "no"
    df_f = df_f[df_f["airconditioning"] == valor]

st.sidebar.divider()
st.sidebar.button("🔄 Restablecer filtros (recargar página)")

# ──────────────────────────────────────────────────────────────────────────
# KPIs PRINCIPALES
# ──────────────────────────────────────────────────────────────────────────
st.subheader("📊 KPIs del dataset filtrado")

if len(df_f) == 0:
    st.warning("No hay registros que coincidan con los filtros seleccionados. Ajusta los filtros en la barra lateral.")
    st.stop()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Registros activos",
    f"{len(df_f):,}",
    delta=f"{len(df_f) - len(df)} vs. total ({len(df)})",
)
col2.metric("Precio promedio", f"${df_f['price'].mean():,.0f}")
col3.metric("Precio mediana", f"${df_f['price'].median():,.0f}")
col4.metric("Precio mínimo", f"${df_f['price'].min():,.0f}")
col5.metric("Precio máximo", f"${df_f['price'].max():,.0f}")

col6, col7, col8, col9, col10 = st.columns(5)
col6.metric("Desv. estándar precio", f"${df_f['price'].std():,.0f}")
col7.metric("Área promedio", f"{df_f['area_m2'].mean():,.1f} m²", help=f"≈ {df_f['area'].mean():,.0f} sq ft")
col8.metric("Habitaciones (prom.)", f"{df_f['bedrooms'].mean():.2f}")
col9.metric("Baños (prom.)", f"{df_f['bathrooms'].mean():.2f}")
col10.metric("% con zona preferencial", f"{(df_f['prefarea'] == 'yes').mean() * 100:.1f}%")

st.divider()

# ──────────────────────────────────────────────────────────────────────────
# TABLA DE ESTADÍSTICOS DESCRIPTIVOS
# ──────────────────────────────────────────────────────────────────────────
with st.expander("📋 Ver estadísticos descriptivos completos (variables numéricas)"):
    numericas = ["price", "area", "area_m2", "bedrooms", "bathrooms", "stories", "parking"]
    resumen = df_f[numericas].describe().T
    resumen = resumen.rename(
        index=TRAD_COLUMNAS,
        columns={
            "count": "n",
            "mean": "media",
            "std": "desv. estándar",
            "min": "mínimo",
            "25%": "Q1",
            "50%": "mediana",
            "75%": "Q3",
            "max": "máximo",
        },
    )
    st.dataframe(resumen.style.format("{:,.2f}"), use_container_width=True)

st.divider()

# ──────────────────────────────────────────────────────────────────────────
# VISUALIZACIONES INTERACTIVAS
# ──────────────────────────────────────────────────────────────────────────
st.subheader("📈 Visualizaciones interactivas")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Distribución de precios", "Área vs. Precio", "Mapa de calor", "Comparación por categoría"]
)

# --- TAB 1: Histograma interactivo de la variable objetivo ---
with tab1:
    col_a, col_b = st.columns([3, 1])
    with col_b:
        n_bins = st.slider("Número de bins", 10, 60, 30)
        mostrar_box = st.checkbox("Superponer marginal boxplot", value=True)
    with col_a:
        fig_hist = px.histogram(
            df_f,
            x="price",
            nbins=n_bins,
            marginal="box" if mostrar_box else None,
            title="Distribución del precio de las viviendas (filtrado)",
            labels={"price": "Precio (USD)"},
            color_discrete_sequence=["#2563EB"],
        )
        fig_hist.update_layout(yaxis_title="Frecuencia", bargap=0.05)
        st.plotly_chart(fig_hist, use_container_width=True)
    st.caption(
        "💡 La distribución mantiene una cola hacia la derecha: la mayoría de viviendas "
        "se concentra en precios bajos y medios, con algunos valores atípicos de precio elevado."
    )

# --- TAB 2: Dispersión interactiva (en m²) ---
with tab2:
    col_a, col_b = st.columns([3, 1])
    with col_b:
        color_por_es = st.selectbox(
            "Colorear por",
            options=["Estado de amoblado", "Aire acondicionado", "Zona preferencial", "Vía principal", "Ninguno"],
            index=0,
        )
        mapa_color = {
            "Estado de amoblado": "furnishingstatus_es",
            "Aire acondicionado": "airconditioning",
            "Zona preferencial": "prefarea",
            "Vía principal": "mainroad",
            "Ninguno": None,
        }
        color_por = mapa_color[color_por_es]

        nombres_y = {"price": "Precio (USD)", "bathrooms": "Baños",
                     "stories": "Pisos", "parking": "Estacionamientos"}
        var_y_es = st.selectbox(
            "Variable en eje Y",
            options=list(nombres_y.values()),
            index=0,
        )
        var_y = {v: k for k, v in nombres_y.items()}[var_y_es]
    with col_a:
        fig_scatter = px.scatter(
            df_f,
            x="area_m2",
            y=var_y,
            color=color_por,
            title=f"Relación entre área (m²) y {var_y_es}",
            labels={"area_m2": "Área (m²)", var_y: var_y_es},
            opacity=0.7,
            trendline="ols" if var_y == "price" else None,
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    st.caption(
        "💡 Se observa una relación positiva entre el área de la vivienda y el precio: "
        "a mayor área, el precio tiende a aumentar, aunque con dispersión considerable."
    )

# --- TAB 3: Mapa de calor de correlaciones ---
with tab3:
    numericas_corr = ["price", "area_m2", "bedrooms", "bathrooms", "stories", "parking"]
    nombres_corr = {c: TRAD_COLUMNAS.get(c, c) for c in numericas_corr}
    vars_corr_es = st.multiselect(
        "Variables a incluir en el mapa de calor",
        options=list(nombres_corr.values()),
        default=list(nombres_corr.values()),
    )
    vars_corr = [k for k, v in nombres_corr.items() if v in vars_corr_es]
    if len(vars_corr) >= 2:
        corr = df_f[vars_corr].rename(columns=TRAD_COLUMNAS).corr().round(2)
        fig_heat = px.imshow(
            corr,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            title="Mapa de calor de correlaciones (variables numéricas, dataset filtrado)",
            zmin=-1,
            zmax=1,
        )
        st.plotly_chart(fig_heat, use_container_width=True)
        st.caption(
            "💡 Las variables con mayor correlación positiva con el precio suelen ser "
            "área y baños, lo que indica su relevancia como predictoras del precio."
        )
    else:
        st.info("Selecciona al menos 2 variables para construir el mapa de calor.")

# --- TAB 4: Comparación por categoría (barras) ---
with tab4:
    col_a, col_b = st.columns([3, 1])
    with col_b:
        opciones_cat_es = {
            "Estado de amoblado": "furnishingstatus_es",
            "Aire acondicionado": "airconditioning",
            "Zona preferencial": "prefarea",
            "Vía principal": "mainroad",
            "Cuarto de huéspedes": "guestroom",
            "Sótano": "basement",
            "Calentador de agua": "hotwaterheating",
        }
        var_categoria_es = st.selectbox(
            "Variable categórica",
            options=list(opciones_cat_es.keys()),
            index=0,
        )
        var_categoria = opciones_cat_es[var_categoria_es]
        agregacion = st.radio("Métrica", options=["Precio promedio", "Conteo de viviendas"])
    with col_a:
        if agregacion == "Precio promedio":
            datos_agg = df_f.groupby(var_categoria)["price"].mean().reset_index()
            fig_bar = px.bar(
                datos_agg,
                x=var_categoria,
                y="price",
                title=f"Precio promedio por {var_categoria_es}",
                labels={"price": "Precio promedio (USD)", var_categoria: var_categoria_es},
                color=var_categoria,
            )
        else:
            datos_agg = df_f[var_categoria].value_counts().reset_index()
            datos_agg.columns = [var_categoria, "conteo"]
            fig_bar = px.bar(
                datos_agg,
                x=var_categoria,
                y="conteo",
                title=f"Cantidad de viviendas por {var_categoria_es}",
                labels={"conteo": "N° de viviendas", var_categoria: var_categoria_es},
                color=var_categoria,
            )
        st.plotly_chart(fig_bar, use_container_width=True)
    st.caption(
        "💡 Este gráfico permite comparar cómo varía el precio promedio o la cantidad de "
        "viviendas según distintas características categóricas del dataset."
    )

st.divider()

# ──────────────────────────────────────────────────────────────────────────
# TABLA DE DATOS FILTRADOS (en español)
# ──────────────────────────────────────────────────────────────────────────
with st.expander("🔍 Ver registros filtrados (tabla de datos)"):
    columnas_mostrar = ["price", "area", "area_m2", "bedrooms", "bathrooms", "stories",
                         "mainroad", "guestroom", "basement", "hotwaterheating",
                         "airconditioning", "parking", "prefarea", "furnishingstatus_es"]
    df_mostrar = df_f[columnas_mostrar].rename(columns=TRAD_COLUMNAS)
    st.dataframe(df_mostrar, use_container_width=True)
    st.caption(f"Mostrando {len(df_f):,} de {len(df):,} registros totales.")

st.divider()
st.caption(
    "Panel A — Análisis de Datos | Práctica Calificada 2 | Curso Agentes Inteligentes | USIL 2026-1"
)
