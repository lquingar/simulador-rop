import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Configuración de página ANCHA para aprovechar todo el monitor horizontal
st.set_page_config(page_title="Auditor de Desviaciones ROP", layout="wide")

# --- BLOQUE DE ESTILOS INYECTADOS (Para hacer los números gigantes y vistosos) ---
st.markdown("""
    <style>
    /* Cambiar el tamaño y diseño de los números principales en st.metric */
    [data-testid="stMetricValue"] {
        font-size: 48px !important;
        font-weight: 800 !important;
        color: #1E293B !important;
    }
    /* Hacer que las etiquetas superiores sean un poco más visibles */
    [data-testid="stMetricLabel"] {
        font-size: 16px !important;
        font-weight: 600 !important;
        color: #475569 !important;
    }
    /* Estilizar el diferencial (Ahorro) para que se note el impacto */
    [data-testid="stMetricDelta"] {
        font-size: 20px !important;
        font-weight: 700 !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚡ Simulador de Desviaciones ROP")
st.write("Monitoreo ágil y preciso basado en la ventana de 60 días, con stock positivo para la identificación de sobrestock.")

# --- BARRA LATERAL (INPUTS OFICIALES) ---
st.sidebar.header("📥 Parámetros del SKU")
venta_60_dias = st.sidebar.number_input("VENTA (En ventana de 60 días)", min_value=0, value=210, step=1)
dias_stock = st.sidebar.number_input("DIAS con Stock (Exposición)", min_value=1, max_value=60, value=28, step=1)

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Factores y Exhibición")
factor_actual = st.sidebar.number_input("Factor Sistema Actual", min_value=1.0, max_value=2.5, value=1.0, step=0.1)
factor_propuesto = st.sidebar.number_input("Factor Modelo Optimizado", min_value=1.0, max_value=2.5, value=1.5, step=0.1)
imagen = st.sidebar.number_input("IMAGEN (Exhibición)", min_value=0, value=8, step=1)
inventario_tienda = st.sidebar.number_input("INVENTARIO EN TIENDA", min_value=0, value=5, step=1)


# --- BLOQUE DE CÁLCULO UNIFICADO ---

# Paso 1: Promedio diario inicial basado estrictamente en días con stock
promedio_inicial = venta_60_dias / dias_stock

# Paso 2: Componente estocástico de tiempo sobre el universo de 60 días
fraccion_tiempo = dias_stock / 60
raiz_tiempo = np.sqrt(fraccion_tiempo)


# --- METODOLOGÍA A: SISTEMA ACTUAL (Lineal) ---
promedio_final_actual = promedio_inicial
ideal_venta_mes_actual = promedio_final_actual * 30
venta_escalada_actual = ideal_venta_mes_actual * factor_actual
meta_rop_actual = venta_escalada_actual + imagen
pedido_actual_final = max(0, int(np.floor(meta_rop_actual - inventario_tienda)))


# --- METODOLOGÍA B: TU MODELO PROPUESTO (Estocástico) ---
promedio_final_propuesto = promedio_inicial * raiz_tiempo
ideal_venta_mes_propuesto = promedio_final_propuesto * 30
venta_escalada_propuesta = ideal_venta_mes_propuesto * factor_propuesto
meta_rop_propuesta = venta_escalada_propuesta + imagen
pedido_propuesto_final = max(0, int(np.floor(meta_rop_propuesta - inventario_tienda)))


# Diferencia neta lograda
piezas_ahorradas = pedido_actual_final - pedido_propuesto_final

# --- DESPLIEGUE EN INTERFAZ GRÁFICA ---

# 1. KPIs Superiores ejecutivos (Con los estilos aplicados)
c1, c2 = st.columns(2)
with c1:
    st.metric(label=f"Sugerencia Sistema Actual (Factor {factor_actual})", value=f"{pedido_actual_final} pzas")
with c2:
    st.metric(label=f"Modelo Optimizado (Factor {factor_propuesto})", value=f"{pedido_propuesto_final} pzas", 
              delta=f"-{piezas_ahorradas} pzas" if piezas_ahorradas >= 0 else f"+{abs(piezas_ahorradas)} pzas", 
              delta_color="inverse")

st.markdown("---")

# 2. Tabla Analítica y Gráfico acoplados de manera horizontal
col_tabla, col_grafica = st.columns([1.1, 0.9])

with col_tabla:
    st.markdown("##### 📋 Auditoría de Variables por Modelo")
    data_excel = {
        "Etapa del Cálculo": [
            "Promedio Inicial (Venta / Días Stock)", 
            "Factor Raíz Cuadrada (sqrt(Días / 60))", 
            "Promedio Diario Corregido", 
            "Inventario Ideal Mensual (Promedio * 30)", 
            "Venta Escalada (Ideal Mensual * Factor)",
            "Meta Final ROP (Venta Escalada + Imagen)", 
            "PEDIDO FINAL SUGERIDO (- Tienda)"
        ],
        "Sistema Actual (Vigente)": [
            f"{promedio_inicial:.4f}", 
            "1.0000 (Lineal)", 
            f"{promedio_final_actual:.4f}", 
            f"{ideal_venta_mes_actual:.2f}", 
            f"{venta_escalada_actual:.2f}", 
            f"{meta_rop_actual:.2f}", 
            f"{pedido_actual_final} u"
        ],
        "Tu Modelo (Estocástico)": [
            f"{promedio_inicial:.4f}", 
            f"{raiz_tiempo:.4f}", 
            f"{promedio_final_propuesto:.4f}", 
            f"{ideal_venta_mes_propuesto:.2f}", 
            f"{venta_escalada_propuesta:.2f}", 
            f"{meta_rop_propuesta:.2f}", 
            f"{pedido_propuesto_final} u"
        ]
    }
    df_tabla = pd.DataFrame(data_excel)
    st.dataframe(df_tabla, use_container_width=True, hide_index=True)

with col_grafica:
    st.markdown("##### 📊 Unidades Finales a Despachar")
    fig, ax = plt.subplots(figsize=(5, 1.8)) 
    modelos = ['Sistema Actual', 'Propuesta']
    valores = [pedido_actual_final, pedido_propuesto_final]
    colores = ['#E53E3E', '#2B6CB0']

    bars = ax.barh(modelos, valores, color=colores, height=0.5)
    ax.grid(axis='x', linestyle='--', alpha=0.3)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{width} pzas', 
                va='center', ha='left', fontweight='bold', color='#2D3748', fontsize=10)

    st.pyplot(fig)