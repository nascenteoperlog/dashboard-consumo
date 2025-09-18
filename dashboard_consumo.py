import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Consumo de Combustível",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.title("🚛 Dashboard de Consumo de Combustível")
st.markdown("---")

# Carregar dados
@st.cache_data
def load_data():
    df = pd.read_excel('/home/ubuntu/upload/TESTE.xlsx')
    # Filtrar registros com KM RODADO > 0
    df_filtered = df[df['KM RODADO'] > 0]
    return df, df_filtered

df_original, df_filtered = load_data()

# Sidebar com filtros
st.sidebar.header("🔧 Filtros")

# Filtro por modelo
modelos_disponiveis = ['Todos'] + list(df_filtered['MODELO'].unique())
modelo_selecionado = st.sidebar.selectbox("Selecione o Modelo:", modelos_disponiveis)

# Filtro por tipo
tipos_disponiveis = ['Todos'] + list(df_filtered['TIPO'].unique())
tipo_selecionado = st.sidebar.selectbox("Selecione o Tipo:", tipos_disponiveis)

# Aplicar filtros
df_filtrado = df_filtered.copy()
if modelo_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['MODELO'] == modelo_selecionado]
if tipo_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['TIPO'] == tipo_selecionado]

# Métricas principais
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total de Veículos", len(df_filtrado))

with col2:
    media_geral = df_filtrado['MEDIA'].mean()
    st.metric("Média Geral (KM/L)", f"{media_geral:.2f}")

with col3:
    km_total = df_filtrado['KM RODADO'].sum()
    st.metric("KM Total Rodado", f"{km_total:,}")

with col4:
    litros_total = df_filtrado['LITROS'].sum()
    st.metric("Litros Total", f"{litros_total:,.2f}")

st.markdown("---")

# Layout em duas colunas
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Média de Consumo por Modelo")
    
    # Calcular média por modelo
    media_por_modelo = df_filtrado.groupby('MODELO')['MEDIA'].mean().reset_index()
    media_por_modelo = media_por_modelo.sort_values(by='MEDIA', ascending=False)
    
    # Gráfico de barras
    fig_modelo = px.bar(
        media_por_modelo, 
        x='MODELO', 
        y='MEDIA',
        title="Eficiência por Modelo",
        labels={'MEDIA': 'Média (KM/L)', 'MODELO': 'Modelo'},
        color='MEDIA',
        color_continuous_scale='Viridis'
    )
    fig_modelo.update_layout(height=400)
    st.plotly_chart(fig_modelo, use_container_width=True)

with col2:
    st.subheader("🚗 Consumo por Placa")
    
    # Top 10 placas com melhor consumo
    top_placas = df_filtrado.nlargest(10, 'MEDIA')
    
    fig_placa = px.bar(
        top_placas, 
        x='PLACA', 
        y='MEDIA',
        title="Top 10 Placas - Melhor Consumo",
        labels={'MEDIA': 'Média (KM/L)', 'PLACA': 'Placa'},
        color='MEDIA',
        color_continuous_scale='Blues'
    )
    fig_placa.update_layout(height=400)
    fig_placa.update_xaxes(tickangle=45)
    st.plotly_chart(fig_placa, use_container_width=True)

# Seção de análise detalhada
st.markdown("---")
st.subheader("📈 Análise Detalhada")

# Tabs para diferentes visualizações
tab1, tab2, tab3 = st.tabs(["Consumo Geral", "Distribuição", "Dados Brutos"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        # Consumo geral por modelo
        consumo_geral_modelo = df_filtrado.groupby('MODELO').agg({
            'KM RODADO': 'sum',
            'LITROS': 'sum'
        }).reset_index()
        consumo_geral_modelo['MEDIA_GERAL'] = consumo_geral_modelo['KM RODADO'] / consumo_geral_modelo['LITROS']
        consumo_geral_modelo = consumo_geral_modelo.sort_values(by='MEDIA_GERAL', ascending=False)
        
        fig_geral_modelo = px.bar(
            consumo_geral_modelo,
            x='MODELO',
            y='MEDIA_GERAL',
            title="Consumo Geral por Modelo",
            labels={'MEDIA_GERAL': 'Média Geral (KM/L)', 'MODELO': 'Modelo'},
            color='MEDIA_GERAL',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_geral_modelo, use_container_width=True)
    
    with col2:
        # Scatter plot KM x Litros
        fig_scatter = px.scatter(
            df_filtrado,
            x='KM RODADO',
            y='LITROS',
            color='MODELO',
            size='MEDIA',
            title="Relação KM Rodado x Litros Consumidos",
            labels={'KM RODADO': 'KM Rodado', 'LITROS': 'Litros', 'MEDIA': 'Média (KM/L)'},
            hover_data=['PLACA', 'TIPO']
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        # Histograma de consumo
        fig_hist = px.histogram(
            df_filtrado,
            x='MEDIA',
            nbins=20,
            title="Distribuição do Consumo",
            labels={'MEDIA': 'Média (KM/L)', 'count': 'Frequência'}
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        # Box plot por tipo
        fig_box = px.box(
            df_filtrado,
            x='TIPO',
            y='MEDIA',
            title="Distribuição do Consumo por Tipo",
            labels={'MEDIA': 'Média (KM/L)', 'TIPO': 'Tipo'}
        )
        st.plotly_chart(fig_box, use_container_width=True)

with tab3:
    st.subheader("📋 Dados Filtrados")
    
    # Opção para baixar dados
    csv = df_filtrado.to_csv(index=False)
    st.download_button(
        label="📥 Baixar dados como CSV",
        data=csv,
        file_name='dados_consumo_filtrados.csv',
        mime='text/csv'
    )
    
    # Mostrar tabela
    st.dataframe(df_filtrado, use_container_width=True)

# Rodapé
st.markdown("---")
st.markdown("**Dashboard criado com Streamlit** | Dados de consumo de combustível")
