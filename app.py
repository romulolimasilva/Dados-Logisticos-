import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------
# CONFIG
# -------------------------------
st.set_page_config(
    page_title="Dashboard Logístico",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📦 Dashboard Logístico Inteligente")

# -------------------------------
# CARREGAMENTO
# -------------------------------
@st.cache_data
def load_data():
    caminho = r"C:\streamlit\dashvendas\base_data\base_logistica.xlsx"
    df = pd.read_excel(caminho)

    df.columns = df.columns.str.strip()
    df = df.drop(columns=['Unnamed: 13'], errors='ignore')

    df['Motorista'] = df['Nome Motorista'] + ' ' + df['Sobrenome']

    df['Data Pedido'] = pd.to_datetime(df['Data Pedido'])
    df['Data Entrega'] = pd.to_datetime(df['Data Entrega'])

    df['Custo Total'] = (
        df['Custo Combustível'] +
        df['Custo Manutenção'] +
        df['Custos Fixos']
    )

    df['Lucro'] = df['Valor do Frete Líquido'] - df['Custo Total']
    df['Tempo Entrega'] = (df['Data Entrega'] - df['Data Pedido']).dt.days
    df['Entrega no Prazo'] = df['Tempo Entrega'] <= df['Prazo Entrega']

    df['Ano'] = df['Data Pedido'].dt.year
    df['Mes'] = df['Data Pedido'].dt.month

    return df

df = load_data()

# -------------------------------
# SIDEBAR
# -------------------------------
st.sidebar.header("🔎 Filtros")

ano = st.sidebar.selectbox("Ano", sorted(df['Ano'].unique()))
mes = st.sidebar.selectbox("Mês", sorted(df['Mes'].unique()))
motoristas = st.sidebar.multiselect("Motorista", df['Motorista'].unique())

df_filtrado = df[(df['Ano'] == ano) & (df['Mes'] == mes)].copy()

if motoristas:
    df_filtrado = df_filtrado[df_filtrado['Motorista'].isin(motoristas)]

# Validação
if df_filtrado.empty:
    st.warning("Sem dados para o período selecionado.")
    st.stop()

# -------------------------------
# KPIs
# -------------------------------
receita = df_filtrado['Valor do Frete Líquido'].sum()
custo = df_filtrado['Custo Total'].sum()
lucro = df_filtrado['Lucro'].sum()
prazo = df_filtrado['Entrega no Prazo'].mean() * 100

# mês anterior (corrigido para janeiro)
if mes == 1:
    df_ant = df[(df['Ano'] == ano - 1) & (df['Mes'] == 12)]
else:
    df_ant = df[(df['Ano'] == ano) & (df['Mes'] == mes - 1)]

receita_ant = df_ant['Valor do Frete Líquido'].sum()
lucro_ant = df_ant['Lucro'].sum()

delta_receita = receita - receita_ant
delta_lucro = lucro - lucro_ant

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Receita", f"R$ {receita:,.0f}", f"{delta_receita:,.0f}")
col2.metric("💸 Custo", f"R$ {custo:,.0f}")
col3.metric("📈 Lucro", f"R$ {lucro:,.0f}", f"{delta_lucro:,.0f}")
col4.metric("⏱️ Prazo", f"{prazo:.1f}%")

st.divider()

# -------------------------------
# ALERTAS
# -------------------------------
st.subheader("🚨 Alertas de Gestão")

if lucro < 0:
    st.error("Operação com prejuízo!")

if prazo < 90:
    st.warning("Baixo nível de entregas no prazo!")

if df_filtrado['Custo Total'].mean() > df_filtrado['Valor do Frete Líquido'].mean():
    st.error("Custo médio maior que receita média!")

# -------------------------------
# INSIGHTS
# -------------------------------
st.subheader("🧠 Insights Automáticos")

if lucro > 0 and prazo > 95:
    st.success("Operação saudável e eficiente.")

elif lucro > 0 and prazo < 90:
    st.warning("Lucro positivo, mas com falhas na entrega.")

elif lucro < 0:
    st.error("Operação deficitária — revisar custos.")

# -------------------------------
# RANKING
# -------------------------------
st.subheader("🏆 Performance de Motoristas")

ranking = df_filtrado.groupby('Motorista')['Lucro'].sum().reset_index()
ranking = ranking.sort_values(by='Lucro', ascending=False)

if not ranking.empty:
    melhor = ranking.iloc[0]
    pior = ranking.iloc[-1]

    col1, col2 = st.columns(2)
    col1.success(f"Melhor: {melhor['Motorista']} (R$ {melhor['Lucro']:,.0f})")
    col2.error(f"Pior: {pior['Motorista']} (R$ {pior['Lucro']:,.0f})")

# -------------------------------
# EFICIÊNCIA OPERACIONAL (CORRIGIDO)
# -------------------------------
st.subheader("🚚 Eficiência Operacional")

# Tratamento KM (resolve INF)
df_filtrado['Km'] = pd.to_numeric(df_filtrado['Km'], errors='coerce')
df_filtrado = df_filtrado[df_filtrado['Km'] > 0].copy()

# Cálculos seguros
df_filtrado['Custo por KM'] = df_filtrado['Custo Total'] / df_filtrado['Km']
df_filtrado['Combustível por KM'] = df_filtrado['Custo Combustível'] / df_filtrado['Km']

custo_km = df_filtrado['Custo por KM'].replace([float('inf')], 0).mean()
comb_km = df_filtrado['Combustível por KM'].replace([float('inf')], 0).mean()
custo_combustivel = df_filtrado['Custo Combustível'].sum()
km_total = df_filtrado['Km'].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Custo/KM", f"R$ {custo_km:.2f}")
col2.metric("⛽ Comb/KM", f"R$ {comb_km:.2f}")
col3.metric("⛽ Combustível", f"R$ {custo_combustivel:,.0f}")
col4.metric("KM Rodado", f"{km_total:,.0f}")

# ALERTA DE EFICIÊNCIA
if custo_km > 5:
    st.error("Custo por KM muito alto!")
elif custo_km > 3:
    st.warning("Custo por KM acima do ideal.")
else:
    st.success("Custo operacional sob controle.")

st.divider()

# -------------------------------
# GRÁFICOS
# -------------------------------
st.subheader("📊 Análises")

receita_mes = df.groupby(['Ano', 'Mes'])['Valor do Frete Líquido'].sum().reset_index()

fig1 = px.line(
    receita_mes,
    x='Mes',
    y='Valor do Frete Líquido',
    color='Ano',
    title="Receita ao Longo do Tempo"
)

fig2 = px.bar(
    ranking,
    x='Motorista',
    y='Lucro',
    color='Lucro',
    title="Lucro por Motorista"
)

prazo_df = df_filtrado['Entrega no Prazo'].value_counts().reset_index()
prazo_df.columns = ['Status', 'Quantidade']

fig3 = px.pie(
    prazo_df,
    names='Status',
    values='Quantidade',
    title="Entregas no Prazo"
)

col1, col2 = st.columns(2)
col1.plotly_chart(fig1, use_container_width=True)
col2.plotly_chart(fig2, use_container_width=True)

st.plotly_chart(fig3, use_container_width=True)

# -------------------------------
# TABELA
# -------------------------------
st.subheader("📋 Dados Detalhados")
st.dataframe(df_filtrado, use_container_width=True)