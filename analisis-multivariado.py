import streamlit as st
import pandas as pd
import numpy as np

# --- Configuración de la página ---
st.set_page_config(page_title="Estadística Agrupada", layout="centered")
st.title("📊 Estadística para Datos Agrupados")

st.markdown("""
<style>
    .main {
        background-color: #f9f9f9;
    }
    h1, h2, h3 {
        color: #2C3E50;
    }
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# --- Entrada de datos ---
st.sidebar.header("⚙️ Configuración de datos")

num_intervals = st.sidebar.number_input("Número de intervalos", min_value=1, value=7, step=1)

intervals = []
frequencies = []

st.sidebar.markdown("### Define intervalos y frecuencias")
for i in range(num_intervals):
    col1, col2, col3 = st.sidebar.columns(3)
    with col1:
        Li = st.number_input(f"Límite inferior {i+1}", value=20 + 10*i, key=f"Li{i}")
    with col2:
        Ls = st.number_input(f"Límite superior {i+1}", value=30 + 10*i, key=f"Ls{i}")
    with col3:
        fi = st.number_input(f"fi {i+1}", min_value=0, value=[20,35,50,49,25,15,6][i] if i < 7 else 0, key=f"fi{i}")
    
    intervals.append(f"[{Li},{Ls})")
    frequencies.append(fi)

# --- Construcción de la tabla ---
df = pd.DataFrame({
    "Intervalos": intervals,
    "fi": frequencies
})

df["Fi"] = df["fi"].cumsum()
df["Li"] = df["Intervalos"].apply(lambda x: float(x.split(",")[0].replace("[", "")))
df["Ls"] = df["Intervalos"].apply(lambda x: float(x.split(",")[1].replace(")", "").replace("]", "")))
df["Marca de clase"] = (df["Li"] + df["Ls"]) / 2

A = df["Ls"].iloc[0] - df["Li"].iloc[0] if len(df) > 0 else 0
n = df["fi"].sum()

st.subheader("📋 Tabla de datos ingresados")
st.dataframe(df)

# --- Funciones estadísticas ---
def calcular_percentil(p):
    if n == 0:
        return None, None, None
    pos = p * n / 100
    for i in range(len(df)):
        if pos <= df["Fi"].iloc[i]:
            Li = df["Li"].iloc[i]
            Fi_1 = df["Fi"].iloc[i-1] if i > 0 else 0
            fi_val = df["fi"].iloc[i]
            Pk = Li + ((pos - Fi_1) / fi_val) * A
            return Pk, pos, df["Intervalos"].iloc[i]
    return None, None, None

def calcular_media():
    return (df["fi"] * df["Marca de clase"]).sum() / n if n > 0 else None

def calcular_varianza(media):
    return (df["fi"] * (df["Marca de clase"] - media)**2).sum() / n if n > 0 else None

def calcular_moda():
    if n == 0: return None
    modal_idx = df["fi"].idxmax()
    Li = df["Li"].iloc[modal_idx]
    fi_modal = df["fi"].iloc[modal_idx]
    fi_prev = df["fi"].iloc[modal_idx-1] if modal_idx > 0 else 0
    fi_next = df["fi"].iloc[modal_idx+1] if modal_idx < len(df)-1 else 0
    return Li + ((fi_modal - fi_prev) / ((fi_modal - fi_prev) + (fi_modal - fi_next))) * A

# --- Cálculos ---
media = calcular_media()
varianza = calcular_varianza(media)
desviacion = np.sqrt(varianza) if varianza is not None else None
moda = calcular_moda()

Q1, pos1, inter1 = calcular_percentil(25)
Q2, pos2, inter2 = calcular_percentil(50)
Q3, pos3, inter3 = calcular_percentil(75)

# --- Resultados ---
st.subheader("📌 Resultados principales")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Media", f"{media:.2f}" if media else "N/A")
with col2:
    st.metric("Varianza", f"{varianza:.2f}" if varianza else "N/A")
with col3:
    st.metric("Desv. Est.", f"{desviacion:.2f}" if desviacion else "N/A")

col4, col5 = st.columns(2)
with col4:
    st.metric("Moda", f"{moda:.2f}" if moda else "N/A")
with col5:
    st.metric("Mediana (Q2)", f"{Q2:.2f}" if Q2 else "N/A")

st.subheader("📊 Cuartiles")
st.write(f"**Q1 (25%)** → posición {pos1:.2f}, intervalo {inter1}, valor: **{Q1:.2f}**")
st.write(f"**Q2 (50%)** → posición {pos2:.2f}, intervalo {inter2}, valor: **{Q2:.2f}**")
st.write(f"**Q3 (75%)** → posición {pos3:.2f}, intervalo {inter3}, valor: **{Q3:.2f}**")

# --- Percentil personalizado ---
st.subheader("🎯 Percentil personalizado")
p = st.slider("Selecciona el percentil (1-99)", min_value=1, max_value=99, value=90, step=1)
Pk, posp, interp = calcular_percentil(p)
if Pk:
    st.success(f"**P{p}** → posición {posp:.2f}, intervalo {interp}, valor: **{Pk:.2f}**")
