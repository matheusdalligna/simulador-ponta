import streamlit as st
import math
import pandas as pd

# 1. CONFIGURAÇÃO DA PÁGINA
st.set_page_config(page_title="Gota Perfeita - Simulador Pro", layout="centered")

# Estilo para melhorar a experiência no celular
st.markdown("""
    <style>
    .stMetric { background-color: #f8f9fa; padding: 15px; border-radius: 12px; border: 1px solid #ddd; }
    .ponta-card { padding: 15px; border-radius: 12px; text-align: center; margin-bottom: 10px; border: 2px solid #333; }
    label { font-weight: bold !important; }
    </style>
    """, unsafe_allow_html=True)

# --- DADOS DAS PONTAS ISO ---
tabela_iso = {
    "ISO 01 (Laranja)": {"vazao": 0.38, "cor_bg": "#FF8C00", "cor_txt": "white"},
    "ISO 015 (Verde)": {"vazao": 0.57, "cor_bg": "#32CD32", "cor_txt": "white"},
    "ISO 02 (Amarelo)": {"vazao": 0.76, "cor_bg": "#FFFF00", "cor_txt": "black"},
    "ISO 025 (Lilás)": {"vazao": 0.95, "cor_bg": "#DA70D6", "cor_txt": "white"},
    "ISO 03 (Azul)": {"vazao": 1.14, "cor_bg": "#0000FF", "cor_txt": "white"},
    "ISO 035 (Vinho)": {"vazao": 1.33, "cor_bg": "#800000", "cor_txt": "white"},
    "ISO 04 (Vermelho)": {"vazao": 1.52, "cor_bg": "#FF0000", "cor_txt": "white"},
    "ISO 05 (Marrom)": {"vazao": 1.89, "cor_bg": "#8B4513", "cor_txt": "white"}
}

st.title("🎯 Gota Perfeita Pro")

# --- SEÇÃO 1: DADOS DA PONTA ---
with st.expander("⚙️ Configurar Ponta e Espaçamento", expanded=True):
    ponta_nome = st.selectbox("Selecione a Ponta:", list(tabela_iso.keys()))
    esp_cm = st.number_input("Espaçamento (cm):", value=50, step=5)
    
    u_p = st.selectbox("Unidade de Pressão:", ["psi", "bar", "kPa"])
    c1, c2 = st.columns(2)
    with c1:
        p_min = st.number_input(f"P. Mín ({u_p})", value=30.0 if u_p=="psi" else 2.0)
    with c2:
        p_max = st.number_input(f"P. Máx ({u_p})", value=60.0 if u_p=="psi" else 4.0)

# Funções de Conversão
def to_psi(val, unit):
    if unit == "bar": return val * 14.5038
    if unit == "kPa": return val * 0.145038
    return val

p_min_psi = to_psi(p_min, u_p)
p_max_psi = to_psi(p_max, u_p)
q_nom = tabela_iso[ponta_nome]["vazao"]
q_min = q_nom * math.sqrt(p_min_psi / 40.0)
q_max = q_nom * math.sqrt(p_max_psi / 40.0)

# Banner da Ponta
dados = tabela_iso[ponta_nome]
st.markdown(f"""
    <div class="ponta-card" style="background-color: {dados['cor_bg']}; color: {dados['cor_txt']};">
        <b>{ponta_nome}</b> | Faixa: {q_min:.2f} a {q_max:.2f} L/min
    </div>
""", unsafe_allow_html=True)

st.divider()

# --- SEÇÃO 2: ESCOLHA DO MODO DE CÁLCULO ---
modo = st.radio(
    "O que você deseja fixar?",
    ["Taxa de Aplicação (L/ha)", "Velocidade (km/h)"],
    horizontal=True
)

if modo == "Taxa de Aplicação (L/ha)":
    # MODO: FIXA TAXA -> DESCOBRE VELOCIDADE
    taxa_fixa = st.number_input("Digite a Taxa Alvo (L/ha):", value=100.0, step=10.0)
    
    v_min = (q_min * 60000) / (taxa_fixa * esp_cm)
    v_max = (q_max * 60000) / (taxa_fixa * esp_cm)
    
    st.subheader("Resultado:")
    st.metric(label="Janela de Velocidade", value=f"{v_min:.1f} - {v_max:.1f} km/h")
    st.caption(f"Mantenha-se nesta faixa para respeitar a pressão de {p_min} a {p_max} {u_p}.")

else:
    # MODO: FIXA VELOCIDADE -> DESCOBRE TAXA
    vel_fixa = st.number_input("Digite a Velocidade (km/h):", value=8.0, step=0.5)
    
    t_min = (q_min * 60000) / (vel_fixa * esp_cm)
    t_max = (q_max * 60000) / (vel_fixa * esp_cm)
    
    st.subheader("Resultado:")
    st.metric(label="Janela de Taxa (L/ha)", value=f"{t_min:.1f} - {t_max:.1f} L/ha")
    st.caption(f"Variando a pressão entre {p_min} e {p_max} {u_p}, você atingirá esses volumes.")

# --- SEÇÃO 3: RESUMO VISUAL ---
st.divider()
with st.expander("📋 Tabela de Apoio"):
    if modo == "Taxa de Aplicação (L/ha)":
        st.write(f"Velocidades para aplicar **{taxa_fixa} L/ha**:")
        pressões = [p_min, (p_min + p_max)/2, p_max]
        v_list = [(q_nom * math.sqrt(to_psi(p, u_p)/40) * 60000) / (taxa_fixa * esp_cm) for p in pressões]
        df = pd.DataFrame({"Pressão": pressões, "Velocidade (km/h)": [round(v, 2) for v in v_list]})
        st.table(df)
    else:
        st.write(f"Taxas andando a **{vel_fixa} km/h**:")
        pressões = [p_min, (p_min + p_max)/2, p_max]
        t_list = [(q_nom * math.sqrt(to_psi(p, u_p)/40) * 60000) / (vel_fixa * esp_cm) for p in pressões]
        df = pd.DataFrame({"Pressão": pressões, "Taxa (L/ha)": [round(t, 1) for t in t_list]})
        st.table(df)