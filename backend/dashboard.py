import streamlit as st
import json
import pandas as pd
import plotly.express as px
import os

# Configuração da Página para o MacBook M4 Pro
st.set_page_config(page_title="Security Audit Dashboard - Recife", layout="wide")

st.title("🛡️ Dashboard de Auditoria de Segurança")
st.sidebar.info("Contexto Regional: Recife, PE")

LOG_FILE = "security_audit_history.json"

def load_data():
    if not os.path.exists(LOG_FILE):
        return pd.DataFrame()
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Conversão para DataFrame
    df = pd.DataFrame(data)
    
    # Back-compatibility: Se existirem logs antigos sem 'cloud_provider', preencher
    if not df.empty and 'cloud_provider' not in df.columns:
        df['cloud_provider'] = 'Legacy'
    
    # Normalização de inventário se vier como lista de dicts (novo formato) ou lista de strings
    if not df.empty and 'inventory' in df.columns:
        # Se for lista de dicts, extrair apenas os nomes para visualização simplificada
        df['inventory_display'] = df['inventory'].apply(
            lambda x: [i['class_name'] for i in x] if x and isinstance(x[0], dict) else x
        )
    return df

df = load_data()

if df.empty:
    st.warning("Nenhum dado de auditoria encontrado. Realize uma análise primeiro!")
else:
    # 1. KPIs Rápidos
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Auditorias", len(df))
    try:
        top_provider = df['cloud_provider'].value_counts().idxmax()
    except:
        top_provider = "N/A"
    col2.metric("Provedor Principal", top_provider)
    col3.metric("Localização", "Recife/PE")

    st.divider()

    # 2. Distribuição por Provedor (AWS vs Azure)
    st.subheader("🌐 Distribuição de Infraestrutura Analisada")
    if 'cloud_provider' in df.columns:
        fig_provider = px.pie(
            df, 
            names='cloud_provider', 
            title="AWS vs Azure vs Hybrid",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_provider, use_container_width=True)

    # 3. Tabela de Histórico Detalhada
    st.subheader("📝 Histórico Recente de Auditorias")
    
    # Preparar colunas para exibição
    display_cols = ['timestamp']
    if 'cloud_provider' in df.columns: display_cols.append('cloud_provider')
    if 'inventory_display' in df.columns: display_cols.append('inventory_display')
    elif 'inventory' in df.columns: display_cols.append('inventory')
    if 'analysis_summary' in df.columns: display_cols.append('analysis_summary')
    
    st.dataframe(
        df[display_cols],
        column_config={
            "timestamp": "Data/Hora",
            "cloud_provider": "Provedor",
            "inventory_display": "Componentes Identificados",
            "analysis_summary": "Resumo da IA"
        },
        hide_index=True,
        use_container_width=True
    )

    # 4. Botão de Limpeza (Cuidado!)
    if st.sidebar.button("Limpar Histórico de Logs"):
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
            # Compatibilidade com versões novas e antigas do Streamlit
            try:
                st.rerun()
            except AttributeError:
                st.experimental_rerun()
