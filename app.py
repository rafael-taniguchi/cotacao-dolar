import requests
import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import datetime, timedelta

st.title("📈 Monitor da Cotação do Dólar")

def coletar_cotacao(data_inicial, data_final):
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial={data_inicial}&dataFinal={data_final}"
    resposta = requests.get(url).json()
    return resposta

# Seletor interativo
opcao = st.selectbox(
    "Selecione o intervalo:",
    ("30 dias", "60 dias", "90 dias")
)

# Definir intervalo com base na escolha
dias = int(opcao.split()[0])
hoje = datetime.today()
data_inicial = (hoje - timedelta(days=dias)).strftime("%d/%m/%Y")
data_final = hoje.strftime("%d/%m/%Y")

# Coleta da série de cotações
cotacoes = coletar_cotacao(data_inicial, data_final)

df = pd.DataFrame(cotacoes)
df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y").dt.date  
df["valor"] = df["valor"].astype(float).round(2)  

# Mostrar tabela
st.subheader("Tabela de Cotações")
st.dataframe(df)

# Indicadores estatísticos
valor_min = df["valor"].min()
valor_max = df["valor"].max()
valor_media = df["valor"].mean().round(2)
variacao = ((df["valor"].iloc[-1] - df["valor"].iloc[0]) / df["valor"].iloc[0] * 100).round(2)

st.subheader("📊 Indicadores Estatísticos")
st.write(f"🔹 Cotação mínima: R$ {valor_min:.2f}")
st.write(f"🔹 Cotação máxima: R$ {valor_max:.2f}")
st.write(f"🔹 Cotação média: R$ {valor_media:.2f}")
if variacao > 0:
    st.write(f"📈 Variação percentual no período: +{variacao}% 🔺")
else:
    st.write(f"📉 Variação percentual no período: {variacao}% 🔻")

# Gráfico interativo
st.subheader(f"Gráfico da Variação do Dólar ({opcao})")
fig = px.line(
    df,
    x="data",
    y="valor",
    markers=True,
    title=f"Variação do Dólar nos Últimos {opcao}",
    labels={"data": "Data", "valor": "Cotação (R$)"}
)

# Estilo: cor diferente para subida/queda
cor = "green" if variacao < 0 else "red"
fig.update_traces(line=dict(color=cor), marker=dict(color=cor))

st.plotly_chart(fig, use_container_width=True)