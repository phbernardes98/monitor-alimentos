import altair as alt
import pandas as pd
import streamlit as st

AZUL, LARANJA = "#257de0", "#df6230"

st.set_page_config(page_title="Monitor de Preços de Alimentos", layout="wide")


@st.cache_data(ttl=600)
def carregar():
    return pd.read_csv("painel/dados_painel.csv", parse_dates=["mes"])
    consulta = Path("sql/06_painel.sql").read_text(encoding="utf-8")
    with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
        return con.sql(consulta).df()


def pct(valor, sinal=True):
    texto = f"{valor:+.1f}%" if sinal else f"{valor:.2f}"
    return texto.replace(".", ",")


dados = carregar()

st.title("Monitor de Preços de Alimentos")
st.write("Quando o preço sobe na Ceasa, em quanto tempo o consumidor sente?")

produtos = sorted(dados["produto"].unique())
produto = st.selectbox("Produto", produtos, index=produtos.index("Tomate"))

do_produto = dados[dados["produto"] == produto]
brasil = do_produto[do_produto["localidade"] == "Brasil"].sort_values("mes")
ultimo_mes = brasil["mes"].max()
acumulado = ((1 + brasil["varejo"].tail(12) / 100).prod() - 1) * 100

c1, c2, c3 = st.columns(3)
c1.metric(f"Ao consumidor em {ultimo_mes:%m/%Y}", pct(brasil["varejo"].iloc[-1]))
c2.metric("Ao consumidor em 12 meses", pct(acumulado))
c3.metric("Correlação Ceasa x consumidor", pct(brasil["atacado"].corr(brasil["varejo"]), sinal=False),
          help="Vai de -1 a 1. Perto de 1, os dois preços variam juntos no mesmo mês.")

st.subheader("Variação mensal: Ceasa x consumidor")
series = brasil.rename(columns={"atacado": "Ceasa (atacado)", "varejo": "Consumidor (IPCA)"}).melt(
    id_vars="mes", value_vars=["Ceasa (atacado)", "Consumidor (IPCA)"],
    var_name="Preço", value_name="variacao").dropna()
zero = alt.Chart(series).mark_rule(color="#898781").encode(y=alt.datum(0))
linhas = alt.Chart(series).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=50)).encode(
    x=alt.X("mes:T", title=None, axis=alt.Axis(format="%m/%Y", grid=False)),
    y=alt.Y("variacao:Q", title="Variação no mês (%)"),
    color=alt.Color("Preço:N", title=None, legend=alt.Legend(orient="top"),
                    scale=alt.Scale(domain=["Ceasa (atacado)", "Consumidor (IPCA)"], range=[AZUL, LARANJA])),
    tooltip=[alt.Tooltip("mes:T", title="Mês", format="%m/%Y"), "Preço:N",
             alt.Tooltip("variacao:Q", title="Variação (%)", format=".1f")],
)
st.altair_chart(zero + linhas, width="stretch")

st.subheader(f"Ao consumidor, por região, em {ultimo_mes:%m/%Y}")
regioes = do_produto[(do_produto["mes"] == ultimo_mes) & (do_produto["localidade"] != "Brasil")].dropna(subset=["varejo"])
if regioes.empty:
    st.info("Sem dados regionais para este produto no mês.")
else:
    barras = alt.Chart(regioes).mark_bar(color=LARANJA, height=16, cornerRadiusEnd=4).encode(
        x=alt.X("varejo:Q", title="Variação no mês (%)", axis=alt.Axis(tickCount=8)),
        y=alt.Y("localidade:N", title=None, sort="-x", axis=alt.Axis(labelLimit=220)),
        tooltip=[alt.Tooltip("localidade:N", title="Região"),
                 alt.Tooltip("varejo:Q", title="Variação (%)", format=".1f")],
    ).properties(height=alt.Step(24))
    st.altair_chart(barras, width="stretch")

with st.expander("Ver os números"):
    tabela = brasil[["mes", "atacado", "varejo"]].round({"atacado": 1, "varejo": 1})
    tabela["mes"] = tabela["mes"].dt.strftime("%m/%Y")
    st.dataframe(tabela, hide_index=True)

st.caption("Fontes: IBGE (IPCA, tabela 7060) e Conab/Prohort. Ceasa: mediana das variações de cada "
           "Ceasa em relação a ela mesma. Correlação não prova causa.")