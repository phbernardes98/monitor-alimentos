import json
from html import escape
from urllib.parse import quote

import altair as alt
import pandas as pd
import streamlit as st

from visual import aplicar_visual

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

st.set_page_config(page_title="Alimente-se: preço dos alimentos", page_icon="🛒", layout="centered")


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
    """Preço mais recente de cada alimento, comparado com o do mês anterior.

    Vale o preço de mercado. O da Ceasa só entra quando não há preço de mercado no estado.
    """
    limite = ultimo_mes - pd.DateOffset(months=2)  # mais antigo que isso não aparece
    linhas = []
    for _, g in tabela.sort_values("mes").groupby("alimento"):
        for origem in ["mercado", "ceasa"]:
            h = g[g["origem"] == origem]
            if len(h) and h["mes"].iloc[-1] >= limite:
                break
        else:
            continue
        atual = h.iloc[-1]
        antes = h.loc[h["mes"] == atual["mes"] - pd.DateOffset(months=1), "preco"]
        anterior = antes.iloc[0] if len(antes) else None
        razao = atual["preco"] / anterior if anterior else None
        if razao is None:
            situacao = "sem comparação"
        else:
            situacao = "caro" if razao > 1.05 else "barato" if razao < 0.95 else "normal"
        linhas.append({**atual.to_dict(), "anterior": anterior, "razao": razao, "situacao": situacao})
    return pd.DataFrame(linhas)


ESTILO_LINHAS = """<style>
.linha { display: flex; align-items: center; gap: 12px; padding: 10px 4px; border-bottom: 1px solid #e6e3da; }
.linha .icone { font-size: 1.7rem; width: 2.2rem; text-align: center; }
.linha .nome { flex: 1; line-height: 1.3; }
.linha .preco { text-align: right; line-height: 1.3; }
.linha .preco b { font-size: 1.3rem; white-space: nowrap; }
.linha small { color: #5c5a55; font-size: .85rem; }
.linha .subiu { color: #b3261e; font-weight: 600; }
.linha .baixou { color: #1a7f37; font-weight: 600; }
.tag { display: inline-block; font-size: .75rem; font-weight: 600; line-height: 1.5; padding: 0 8px;
       border-radius: 99px; white-space: nowrap; }
.tag.mercado { background: #dcefe1; color: #14612a; }
.tag.ceasa { background: #ffe9b8; color: #6b4700; }
</style>"""
GRUPOS = {"Básicos": "🍚", "Carnes, ovos e leite": "🥩", "Legumes e verduras": "🥕", "Frutas": "🍌"}


def etiqueta(item):
    """Diz de onde é o preço e de que mês."""
    nome = "Mercado" if item["origem"] == "mercado" else "Ceasa"
    return f'<span class="tag {item["origem"]}">{nome} · {MESES[item["mes"].month - 1][:3]}/{item["mes"]:%y}</span>'


def mostrar(itens):
    """Um alimento por linha, separados por tipo."""
    for grupo, icone in GRUPOS.items():
        do_grupo = itens[itens["grupo"] == grupo]
        if not len(do_grupo):
            continue
        linhas = []
        for item in do_grupo.to_dict("records"):
            detalhe = ""
            if item["situacao"] in ("caro", "barato"):
                classe, seta = ("subiu", "▲ subiu") if item["situacao"] == "caro" else ("baixou", "▼ baixou")
                diferenca = reais(abs(item["preco"] - item["anterior"]))
                detalhe = f'<br><small class="{classe}">{seta} {diferenca}</small>'
            linhas.append(
                f'<div class="linha"><div class="icone">{item["icone"]}</div>'
                f'<div class="nome"><b>{escape(item["alimento"])}</b><br><small>{escape(item["unidade"])}</small></div>'
                f'<div class="preco"><b>{reais(item["preco"])}</b>{detalhe}<br>{etiqueta(item)}</div></div>')
        st.markdown(f"#### {icone} {grupo}")
        st.html(ESTILO_LINHAS + "".join(linhas))


dados = carregar()
ultimo_mes = dados.loc[dados["origem"] == "mercado", "mes"].max()

aplicar_visual()

siglas = sorted(ESTADOS, key=ESTADOS.get)
inicial = st.query_params.get("uf", "MG")
uf = st.selectbox("**1. Onde você mora?**", siglas, format_func=ESTADOS.get,
                  index=siglas.index(inicial if inicial in ESTADOS else "MG"))
st.query_params["uf"] = uf

PRECOS, LISTA, ALIMENTO = "💰 Preços", "📝 Minha lista", "🔎 Alimento"
opcao = st.segmented_control("**2. O que você quer ver?**", [PRECOS, LISTA, ALIMENTO],
                             default=PRECOS, required=True, width="stretch")

do_estado = dados[dados["uf"] == uf]
resumo = resumir(do_estado, ultimo_mes)
icones = resumo.set_index("alimento")["icone"].to_dict()
nomes = sorted(resumo["alimento"])


def com_icone(nome):
    return f"{icones[nome]} {nome}"


# De um mês para o outro, a Conab demora um pouco. Depois disso, avisa que o preço está velho
if pd.Timestamp.today() >= ultimo_mes + pd.DateOffset(months=3):
    st.warning(f"⚠️ **Atenção: preços antigos.** Os últimos que temos são de {nome_mes(ultimo_mes)}.")

if opcao == PRECOS:
    agora = MESES[ultimo_mes.month - 1]
    antes = MESES[(ultimo_mes - pd.DateOffset(months=1)).month - 1]
    no_mercado = resumo[(resumo["origem"] == "mercado") & (resumo["mes"] == ultimo_mes)]
    da_ceasa = resumo[resumo["origem"] == "ceasa"].sort_values("alimento")
    atrasados = resumo[(resumo["origem"] == "mercado") & (resumo["mes"] < ultimo_mes)].sort_values("alimento")
    partes = {
        "caro": no_mercado[no_mercado["situacao"] == "caro"].sort_values("razao", ascending=False),
        "barato": no_mercado[no_mercado["situacao"] == "barato"].sort_values("razao"),
        "normal": no_mercado[~no_mercado["situacao"].isin(["caro", "barato"])].sort_values("alimento"),
        "mais": pd.concat([da_ceasa, atrasados]),
    }
    nomes_partes = {"caro": "👎 Caro", "barato": "👍 Barato", "normal": "👌 Normal", "mais": "➕ Outros"}
    explicacao = {
        "caro": f"Em {agora}, estes alimentos ficaram **mais caros** do que em {antes}.",
        "barato": f"Em {agora}, estes alimentos ficaram **mais baratos** do que em {antes}.",
        "normal": f"Em {agora}, estes alimentos custam **quase o mesmo** que em {antes}.",
        "mais": "Alimentos que só têm preço da Ceasa ou preço de um mês antes.",
    }
    parte = st.segmented_control("**3. Escolha quais preços ver**", list(partes), default="caro", required=True,
                                 format_func=lambda p: f"{nomes_partes[p]} ({len(partes[p])})", width="stretch")
    itens = partes[parte]

    st.markdown(explicacao[parte])
    if len(itens):
        lidos = ". ".join(f"{i.alimento}, {i.unidade}, {reais(i.preco)}" for i in itens.itertuples())
        ouvir(f"{ESTADOS[uf]}. {explicacao[parte].replace('**', '')} {lidos}.")

    if not len(itens):
        st.info("Nenhum alimento aqui neste mês.")
    elif parte != "mais":
        mostrar(itens)
    else:
        if len(da_ceasa):
            st.warning(f"🚚 **Preço da Ceasa**, de {nome_mes(da_ceasa['mes'].max())}. É onde as feiras e os mercados "
                       "compram. **No mercado, você paga mais.**")
            mostrar(da_ceasa)
        if len(atrasados):
            st.warning(f"📅 **Preço de {nome_mes(atrasados['mes'].max())}.** Ainda não temos o de {agora}.")
            mostrar(atrasados)

elif opcao == LISTA:
    lista = st.session_state.setdefault("lista", {})  # começa vazia: {alimento: quantidade}
    itens = resumo.set_index("alimento")

    def adicionar():
        escolhido = st.session_state["novo_alimento"]
        if escolhido:
            lista[escolhido] = lista.get(escolhido, 0) + 1
        st.session_state["novo_alimento"] = None

    def mudar(nome, quanto):
        lista[nome] = max(1, lista[nome] + quanto)

    st.subheader("O que você vai comprar?")
    st.selectbox("**Escolha um alimento para colocar na lista**", [n for n in nomes if n not in lista],
                 index=None, format_func=com_icone, placeholder="Toque aqui para escolher",
                 key="novo_alimento", on_change=adicionar)

    if not lista:
        st.info("Sua lista está vazia. Escolha o primeiro alimento.")
    else:
        st.subheader("Sua lista")
        total, texto = 0.0, []
        for nome, quantidade in lista.items():
            with st.container(border=True):
                if nome not in itens.index:
                    st.markdown(f"**{nome}**  \nSem preço neste estado. Não entra na conta.")
                    texto.append(f"{quantidade} x {nome}")
                elif itens.loc[nome, "origem"] == "ceasa":
                    item = itens.loc[nome]
                    st.markdown(tela(f"**{com_icone(nome)}** ({item['unidade']})  \n"
                                     f"Só temos o preço da Ceasa: {reais(item['preco'])}. "
                                     "No mercado é mais caro, por isso **não entra na conta**."))
                    texto.append(f"{quantidade} x {nome} ({item['unidade']}): ver o preço no mercado")
                else:
                    item = itens.loc[nome]
                    valor = quantidade * item["preco"]
                    total += valor
                    texto.append(f"{quantidade} x {nome} ({item['unidade']}): {reais(valor)}")
                    st.markdown(tela(f"**{com_icone(nome)}** ({item['unidade']})  \n"
                                     f"{quantidade} x {reais(item['preco'])} = **{reais(valor)}**"))
                if nome in itens.index:
                    st.html(ESTILO_LINHAS + etiqueta(itens.loc[nome]))
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.button("➖", key=f"menos_{nome}", on_click=mudar, args=(nome, -1), disabled=quantidade == 1)
                    st.markdown(f"**{quantidade}**", width="content")
                    st.button("➕", key=f"mais_{nome}", on_click=mudar, args=(nome, 1), disabled=quantidade >= 99)
                    st.button("🗑️ Tirar", key=f"tirar_{nome}", on_click=lista.pop, args=(nome, None))

        with st.container(border=True):
            st.markdown("**Sua compra vai dar mais ou menos:**")
            st.markdown(tela(f"# {reais(total)}"))
        ouvir(f"Sua compra vai dar mais ou menos {reais(total)}.")
        if texto:
            mensagem = "🛒 Minha lista\n" + "\n".join(texto) + f"\n\nTotal, mais ou menos: {reais(total)}"
            st.link_button("💬 Mandar a lista no WhatsApp", f"https://wa.me/?text={quote(mensagem)}", width="stretch")
        st.button("🗑️ Limpar a lista toda", on_click=lista.clear, width="stretch")

else:
    nome = st.selectbox("**Qual alimento?**", nomes, format_func=com_icone,
                        index=nomes.index("Tomate") if "Tomate" in nomes else 0)
    origem = resumo.set_index("alimento").loc[nome, "origem"]
    da_origem = dados[(dados["alimento"] == nome) & (dados["origem"] == origem)]
    historico = da_origem[da_origem["uf"] == uf].set_index("mes").sort_index()
    atual, mes_atual = historico.iloc[-1], historico.index[-1]
    mes_antes = mes_atual - pd.DateOffset(months=1)
    quando = f"Em {nome_mes(mes_atual)}"

    if mes_antes in historico.index:
        preco_antes = historico.loc[mes_antes, "preco"]
        diferenca = atual["preco"] - preco_antes
        if abs(diferenca) < 0.05:
            mudou = "O preço quase não mudou."
        else:
            mudou = f"{'Subiu' if diferenca > 0 else 'Baixou'} {reais(abs(diferenca))}."
        comparacao = f"No mês anterior, {MESES[mes_antes.month - 1]}, custava {reais(preco_antes)}. {mudou}"
    else:
        comparacao = "Não temos o preço do mês anterior para comparar."

    with st.container(border=True):
        st.markdown(tela(f"**{com_icone(nome)}** ({atual['unidade']})  \n{quando}"))
        st.markdown(tela(f"# {reais(atual['preco'])}"))
        st.html(ESTILO_LINHAS + etiqueta({"origem": origem, "mes": mes_atual}))
        st.markdown(tela(comparacao))
        if origem == "ceasa":
            aviso = "Este é o preço na Ceasa, onde as feiras e os mercados compram. No mercado, você paga mais."
            st.markdown(f"🚚 **{aviso}**")
            comparacao += f" {aviso}"
    ouvir(f"{nome}, {atual['unidade']}. {quando}, {reais(atual['preco'])}. {comparacao}")

    st.subheader("Preço em cada mês")
    # Todos os meses em ordem, mesmo os que ficaram sem pesquisa
    meses = pd.date_range(mes_atual - pd.DateOffset(months=11), mes_atual, freq="MS")
    meses = meses[meses >= da_origem["mes"].min()]
    historico = historico["preco"].reindex(meses).rename_axis("mes").reset_index()
    historico = historico.assign(
        nome_mes=[f"{MESES[m.month - 1][:3]}/{m:%y}" for m in historico["mes"]],
        texto=[reais(p) if pd.notna(p) else "sem preço" for p in historico["preco"]],
        agora=historico["mes"] == mes_atual, preco=historico["preco"].fillna(0))
    base = alt.Chart(historico).encode(
        y=alt.Y("nome_mes:N", title=None, sort=None, axis=alt.Axis(labelFontSize=16, ticks=False, domain=False)),
        x=alt.X("preco:Q", axis=None, scale=alt.Scale(domain=[0, historico["preco"].max() * 1.25])))
    barras = base.mark_bar(height=24, cornerRadiusEnd=4).encode(
        color=alt.condition("datum.agora", alt.value("#1a7f37"), alt.value("#a3a19b")),
        tooltip=[alt.Tooltip("nome_mes:N", title="Mês"), alt.Tooltip("texto:N", title="Preço")])
    valores = base.mark_text(align="left", dx=6, fontSize=16, color="#333333").encode(text="texto:N")
    st.altair_chart((barras + valores).properties(height=alt.Step(36)), width="stretch")

    outros = da_origem[da_origem["mes"] == mes_atual].sort_values("preco")
    if len(outros) > 1:
        menor, maior = outros.iloc[0], outros.iloc[-1]
        st.subheader("No Brasil")
        st.markdown(tela(f"👍 Mais barato: **{ESTADOS[menor['uf']]}**, {reais(menor['preco'])}\n\n"
                         f"👎 Mais caro: **{ESTADOS[maior['uf']]}**, {reais(maior['preco'])}"))

st.divider()
st.markdown(f"📅 Preços de mercado de **{nome_mes(ultimo_mes)}**. No seu mercado, o preço pode ser um pouco diferente.")
st.caption("Fonte: Conab, órgão do governo federal. Este site não é do governo.")