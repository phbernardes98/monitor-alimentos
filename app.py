import json
from urllib.parse import quote

import altair as alt
import pandas as pd
import streamlit as st

ESTADOS = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
    "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará",
    "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte", "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins",
}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]
LISTA_INICIAL = ["Arroz", "Feijão carioca", "Café", "Leite", "Ovos", "Tomate"]

st.set_page_config(page_title="Preço dos Alimentos", page_icon="🛒", layout="centered")


@st.cache_data(ttl=600)
def carregar():
    return pd.read_csv("painel/precos_varejo.csv", parse_dates=["mes"])


def reais(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tela(texto):
    """O cifrão tem outro sentido nos textos do Streamlit, então precisa da barra."""
    return texto.replace("$", "\\$")


def nome_mes(data):
    return f"{MESES[data.month - 1]} de {data.year}"


def ouvir(texto):
    """Botão que lê o texto em voz alta com a voz do próprio celular ou computador."""
    fala = json.dumps(texto.replace("R$ ", "R$"), ensure_ascii=False).replace("<", "\\u003c")
    st.iframe(f"""
        <button id="b" style="font:600 18px sans-serif;padding:12px 20px;border-radius:12px;cursor:pointer;
            border:2px solid #1a7f37;background:#fff;color:#1a7f37">🔊 Ouvir</button>
        <script>
        const b = document.getElementById("b"), voz = window.speechSynthesis;
        if (!voz) b.style.display = "none";
        b.onclick = () => {{
            if (voz.speaking) {{ voz.cancel(); b.textContent = "🔊 Ouvir"; return; }}
            const f = new SpeechSynthesisUtterance({fala});
            f.lang = "pt-BR"; f.rate = 0.9;
            f.onend = () => b.textContent = "🔊 Ouvir";
            b.textContent = "⏹ Parar"; voz.speak(f);
        }};
        </script>""", height=70)


def resumir(tabela, ultimo_mes):
    """Preço mais recente de cada alimento, comparado com o do mês anterior."""
    mes_anterior = ultimo_mes - pd.DateOffset(months=1)
    linhas = []
    for _, g in tabela.sort_values("mes").groupby("alimento"):
        atual = g.iloc[-1]
        if atual["mes"] < ultimo_mes - pd.DateOffset(months=2):
            continue  # preço antigo demais
        antes = g.loc[g["mes"] == mes_anterior, "preco"]
        if atual["mes"] == ultimo_mes and len(antes):
            anterior = antes.iloc[0]
            razao = atual["preco"] / anterior
            situacao = "caro" if razao > 1.05 else "barato" if razao < 0.95 else "normal"
        else:
            anterior, razao, situacao = None, None, "sem comparação"
        linhas.append({**atual.to_dict(), "anterior": anterior, "razao": razao, "situacao": situacao})
    return pd.DataFrame(linhas)


def cartoes(itens, mes_anterior):
    itens = itens.to_dict("records")
    for i in range(0, len(itens), 2):
        for coluna, item in zip(st.columns(2), itens[i:i + 2]):
            with coluna.container(border=True):
                st.markdown(f"**{item['icone']} {item['alimento']}**  \n{item['unidade']}")
                st.markdown(tela(f"## {reais(item['preco'])}"))
                st.markdown(tela(f"Em {mes_anterior} custava **{reais(item['anterior'])}**"))
                if item["situacao"] != "normal":
                    mudou = "Subiu" if item["situacao"] == "caro" else "Baixou"
                    st.markdown(tela(f"**{mudou} {reais(abs(item['preco'] - item['anterior']))}**"))


dados = carregar()
ultimo_mes = dados["mes"].max()

st.title("Preço dos Alimentos")
st.markdown("Veja o que está **caro** e o que está **barato** no seu estado.")

siglas = sorted(ESTADOS, key=ESTADOS.get)
inicial = st.query_params.get("uf", "MG")
uf = st.selectbox("**1. Onde você mora?**", siglas, format_func=ESTADOS.get,
                  index=siglas.index(inicial if inicial in ESTADOS else "MG"))
st.query_params["uf"] = uf

CARO_BARATO, LISTA, ALIMENTO = "👍 Caro ou barato?", "📝 Minha lista", "🔎 Ver um alimento"
opcao = st.segmented_control("**2. O que você quer ver?**", [CARO_BARATO, LISTA, ALIMENTO],
                             default=CARO_BARATO, required=True, width="stretch")

do_estado = dados[dados["uf"] == uf]
resumo = resumir(do_estado, ultimo_mes)
icones = resumo.set_index("alimento")["icone"].to_dict()
nomes = sorted(resumo["alimento"])


def com_icone(nome):
    return f"{icones[nome]} {nome}"


st.divider()

if opcao == CARO_BARATO:
    agora = MESES[ultimo_mes.month - 1]
    antes = MESES[(ultimo_mes - pd.DateOffset(months=1)).month - 1]
    baratos = resumo[resumo["situacao"] == "barato"].sort_values("razao")
    caros = resumo[resumo["situacao"] == "caro"].sort_values("razao", ascending=False)
    normais = resumo[resumo["situacao"] == "normal"].sort_values("alimento")

    with st.container(border=True):
        st.markdown(f"**❓ Por que está caro ou barato?**\n\n"
                    f"Comparamos o preço de **{agora}** com o do mês anterior, **{antes}**.\n\n"
                    "👍 **Barato:** o preço baixou.\n\n"
                    "👎 **Caro:** o preço subiu.\n\n"
                    "👌 **Normal:** quase não mudou.")

    def falar(itens):
        return ". ".join(f"{i.alimento}, {i.unidade}, {reais(i.preco)}" for i in itens.itertuples())

    ouvir(f"Preços em {ESTADOS[uf]}. Comparamos o preço de {agora} com o de {antes}. "
          + (f"Ficou mais barato: {falar(baratos)}. " if len(baratos) else "Nenhum alimento ficou mais barato. ")
          + (f"Ficou mais caro: {falar(caros)}." if len(caros) else "Nenhum alimento ficou mais caro."))

    st.success(f"### 👍 Está barato\nO preço baixou depois de {antes}.")
    if len(baratos):
        cartoes(baratos, antes)
    else:
        st.write("Neste mês, nenhum alimento ficou mais barato.")

    st.error(f"### 👎 Está caro\nO preço subiu depois de {antes}.")
    if len(caros):
        cartoes(caros, antes)
    else:
        st.write("Neste mês, nenhum alimento ficou mais caro.")

    st.info(f"### 👌 Preço normal\nCusta quase o mesmo que em {antes}.")
    cartoes(normais, antes)

elif opcao == LISTA:
    st.subheader("Toque no que você vai comprar")
    escolhidos = st.pills("Alimentos", nomes, selection_mode="multi", format_func=com_icone,
                          default=[n for n in LISTA_INICIAL if n in nomes], label_visibility="collapsed",
                          key=f"itens_{uf}")
    if not escolhidos:
        st.info("Toque em um alimento para começar a sua lista.")
    else:
        st.subheader("Quantos você vai levar?")
        itens = resumo.set_index("alimento")
        total, texto = 0.0, []
        for nome in escolhidos:
            item = itens.loc[nome]
            quantidade = st.number_input(tela(f"**{com_icone(nome)}** ({item['unidade']}): {reais(item['preco'])}"),
                                         min_value=1, max_value=99, value=1, step=1, key=f"q_{uf}_{nome}")
            total += quantidade * item["preco"]
            texto.append(f"{quantidade} x {nome} ({item['unidade']}): {reais(quantidade * item['preco'])}")

        with st.container(border=True):
            st.markdown("**Sua compra vai dar mais ou menos:**")
            st.markdown(tela(f"# {reais(total)}"))
        ouvir(f"Sua compra vai dar mais ou menos {reais(total)}.")
        mensagem = "🛒 Minha lista\n" + "\n".join(texto) + f"\n\nTotal, mais ou menos: {reais(total)}"
        st.link_button("💬 Mandar a lista no WhatsApp", f"https://wa.me/?text={quote(mensagem)}", width="stretch")

else:
    nome = st.selectbox("**Qual alimento?**", nomes, format_func=com_icone,
                        index=nomes.index("Tomate") if "Tomate" in nomes else 0)
    historico = do_estado[do_estado["alimento"] == nome].sort_values("mes")
    primeiro, atual = historico.iloc[0], historico.iloc[-1]
    diferenca = atual["preco"] - primeiro["preco"]

    if abs(diferenca) < 0.05:
        mudou = "O preço quase não mudou."
    else:
        mudou = f"{'Subiu' if diferenca > 0 else 'Baixou'} {reais(abs(diferenca))}."

    with st.container(border=True):
        st.markdown(f"**{com_icone(nome)}** ({atual['unidade']})")
        st.markdown(tela(f"# {reais(atual['preco'])}"))
        st.markdown(tela(f"Em {nome_mes(primeiro['mes'])} custava **{reais(primeiro['preco'])}**. **{mudou}**"))
    ouvir(f"{nome}, {atual['unidade']}. Em {nome_mes(atual['mes'])}, {reais(atual['preco'])}. "
          f"Em {nome_mes(primeiro['mes'])}, custava {reais(primeiro['preco'])}. {mudou}")

    st.subheader("Preço em cada mês")
    historico = historico.assign(
        nome_mes=[f"{MESES[m.month - 1][:3]}/{m:%y}" for m in historico["mes"]],
        texto=historico["preco"].map(reais), agora=historico["mes"] == atual["mes"])
    base = alt.Chart(historico).encode(
        y=alt.Y("nome_mes:N", title=None, sort=None, axis=alt.Axis(labelFontSize=16, ticks=False, domain=False)),
        x=alt.X("preco:Q", axis=None, scale=alt.Scale(domain=[0, historico["preco"].max() * 1.25])))
    barras = base.mark_bar(height=24, cornerRadiusEnd=4).encode(
        color=alt.condition("datum.agora", alt.value("#1a7f37"), alt.value("#a3a19b")),
        tooltip=[alt.Tooltip("nome_mes:N", title="Mês"), alt.Tooltip("texto:N", title="Preço")])
    valores = base.mark_text(align="left", dx=6, fontSize=16, color="#333333").encode(text="texto:N")
    st.altair_chart((barras + valores).properties(height=alt.Step(36)), width="stretch")

    outros = dados[(dados["alimento"] == nome) & (dados["mes"] == atual["mes"])].sort_values("preco")
    if len(outros) > 1:
        menor, maior = outros.iloc[0], outros.iloc[-1]
        st.subheader("No Brasil")
        st.markdown(tela(f"👍 Mais barato: **{ESTADOS[menor['uf']]}**, {reais(menor['preco'])}\n\n"
                         f"👎 Mais caro: **{ESTADOS[maior['uf']]}**, {reais(maior['preco'])}"))

st.divider()
st.markdown(f"📅 Preços de **{nome_mes(ultimo_mes)}**. No seu mercado, o preço pode ser um pouco diferente.")
st.caption("Fonte: Conab, órgão do governo federal. Este site não é do governo.")
