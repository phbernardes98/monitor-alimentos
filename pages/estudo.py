import altair as alt
import pandas as pd
import streamlit as st

AZUL, LARANJA = "#257de0", "#df6230"

st.set_page_config(page_title="Estudo: Ceasa x consumidor", page_icon="📊", layout="wide")
st.page_link("app.py", label="Voltar para os preços", icon="⬅️")
st.title("Quando o preço sobe na Ceasa, em quanto tempo o consumidor sente?")
st.write("A Ceasa é onde feiras e mercados compram. Nos 7 alimentos analisados, a variação costuma chegar "
         "ao consumidor **no mesmo mês**.")

ceasa = pd.read_csv("painel/dados_painel.csv", parse_dates=["mes"])
produtos = sorted(ceasa["produto"].unique())
produto = st.selectbox("Produto", produtos, index=produtos.index("Tomate"))
brasil = ceasa[(ceasa["produto"] == produto) & (ceasa["localidade"] == "Brasil")].sort_values("mes")

correlacao = f"{brasil['atacado'].corr(brasil['varejo']):.2f}".replace(".", ",")
st.metric("Correlação entre Ceasa e consumidor no mesmo mês", correlacao,
          help="Vai de -1 a 1. Perto de 1, os dois preços variam juntos.")

nomes = ["Ceasa (atacado)", "Consumidor (IPCA)"]
series = brasil.rename(columns={"atacado": nomes[0], "varejo": nomes[1]}).melt(
    id_vars="mes", value_vars=nomes, var_name="Preço", value_name="variacao").dropna()
zero = alt.Chart(series).mark_rule(color="#898781").encode(y=alt.datum(0))
linhas = alt.Chart(series).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=50)).encode(
    x=alt.X("mes:T", title=None, axis=alt.Axis(format="%m/%Y", grid=False)),
    y=alt.Y("variacao:Q", title="Variação no mês (%)"),
    color=alt.Color("Preço:N", title=None, legend=alt.Legend(orient="top"),
                    scale=alt.Scale(domain=nomes, range=[AZUL, LARANJA])),
    tooltip=[alt.Tooltip("mes:T", title="Mês", format="%m/%Y"), "Preço:N",
             alt.Tooltip("variacao:Q", title="Variação (%)", format=".1f")])
st.altair_chart(zero + linhas, width="stretch")

st.caption("Fontes: IBGE (IPCA, tabela 7060) e Conab/Prohort. Ceasa: mediana das variações de cada Ceasa em "
           "relação a ela mesma. Correlação não prova causa.")