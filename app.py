import json
from html import escape
from urllib.parse import quote

import altair as alt
import pandas as pd
import streamlit as st

from epoca import pagina_epoca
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


# Tela inicial: botões grandes, um para cada página
ESTILO_MENU = """<style>
.st-key-menu button { justify-content: flex-start; text-align: left; padding: 12px 16px; border-radius: 16px;
                      border: 2px solid #1a7f37; background: #f1f8f2; }
.st-key-menu button > div { justify-content: flex-start; }
.st-key-menu button p { font-size: 1rem; line-height: 1.45; text-align: left; }
.st-key-menu button strong { font-size: 1.25rem; color: #14612a; }
</style>"""
# Dentro de uma página, o topo fica menor para sobrar espaço
ESTILO_PAGINA = """<style>
.feira .frutas, .feira p { display: none; }
.feira h1 { font-size: 1.7rem; }
</style>"""


dados = carregar()
ultimo_mes = dados.loc[dados["origem"] == "mercado", "mes"].max()

aplicar_visual()

# Cada página do site: endereço, ícone, nome e para que serve. Uma página nova entra no menu por aqui
PAGINAS = {
    "precos": ("💰", "Preços", "Veja o que ficou caro e o que ficou barato"),
    "frutas": ("🍓", "Frutas da época", "Veja as frutas de cada estação do ano"),
    "lista": ("🛒", "Lista de mercado", "Monte a sua lista e mande no WhatsApp"),
    "mes": ("📊", "Preço mês a mês", "Escolha um alimento e veja se ele subiu"),
}


def abrir(pagina):
    st.query_params["pagina"] = pagina


uf = st.query_params.get("uf", "MG")
if uf not in ESTADOS:
    uf = "MG"
pagina = st.query_params.get("pagina", "inicio")

if pagina not in PAGINAS:
    st.html(ESTILO_MENU)
    siglas = sorted(ESTADOS, key=ESTADOS.get)
    uf = st.selectbox("**Onde você mora?**", siglas, format_func=ESTADOS.get, index=siglas.index(uf))
    st.query_params["uf"] = uf
    st.markdown("**O que você quer ver?**")
    with st.container(key="menu"):
        for endereco, (icone, nome, descricao) in PAGINAS.items():
            st.button(f"{icone} **{nome}**  \n{descricao}", key=f"abrir_{endereco}",
                      on_click=abrir, args=(endereco,), width="stretch")
else:
    st.html(ESTILO_PAGINA)
    # Abre a página pelo começo, mesmo que a tela inicial estivesse rolada para baixo
    st.html(f"""<script>/* {pagina} */
        document.querySelector('[data-testid="stMain"]').scrollTo(0, 0);
        </script>""", unsafe_allow_javascript=True)
    st.button("⬅️ Voltar ao início", on_click=abrir, args=("inicio",))
    st.header(" ".join(PAGINAS[pagina][:2]))
    st.markdown(f"📍 {ESTADOS[uf]}")

do_estado = dados[dados["uf"] == uf]
resumo = resumir(do_estado, ultimo_mes)
icones = resumo.set_index("alimento")["icone"].to_dict()
nomes = sorted(resumo["alimento"])


def com_icone(nome):
    return f"{icones[nome]} {nome}"


# De um mês para o outro, a Conab demora um pouco. Depois disso, avisa que o preço está velho
if pd.Timestamp.today() >= ultimo_mes + pd.DateOffset(months=3):
    st.warning(f"⚠️ **Atenção: preços antigos.** Os últimos que temos são de {nome_mes(ultimo_mes)}.")

if pagina == "precos":
    agora = MESES[ultimo_mes.month - 1]
    antes = MESES[(ultimo_mes - pd.DateOffset(months=1)).month - 1]
    no_mercado = resumo[(resumo["origem"] == "mercado") & (resumo["mes"] == ultimo_mes)]
    da_ceasa = resumo[resumo["origem"] == "ceasa"].sort_values("alimento")
    atrasados = resumo[(resumo["origem"] == "mercado") & (resumo["mes"] < ultimo_mes)].sort_values("alimento")
    partes = {
        "caro": no_mercado[no_mercado["situacao"] == "caro"].sort_values("razao", ascending=False),
        "barato": no_mercado[no_mercado["situacao"] == "barato"].sort_values("razao"),
        "normal": no_mercado[~no_mercado["situacao"].isin(["caro", "barato"])].sort_values("alimento"),
        "ceasa": da_ceasa,
        "antigo": atrasados,
    }
    partes = {chave: itens for chave, itens in partes.items() if len(itens) or chave in ("caro", "barato")}
    nomes_partes = {"caro": "👎 Caro", "barato": "👍 Barato", "normal": "👌 Quase igual",
                    "ceasa": "🚚 Preço da Ceasa", "antigo": "📅 Preço mais antigo"}
    explicacao = {
        "caro": f"Em {agora}, estes alimentos ficaram **mais caros** do que em {antes}.",
        "barato": f"Em {agora}, estes alimentos ficaram **mais baratos** do que em {antes}.",
        "normal": f"Em {agora}, estes alimentos custam **quase o mesmo** que em {antes}.",
        "ceasa": "Destes alimentos, só temos o **preço da Ceasa**. É onde as feiras e os mercados compram. "
                 "**No mercado, você paga mais.**",
        "antigo": f"O preço de {agora} destes alimentos ainda não saiu. Este é o **último que temos**.",
    }
    parte = st.segmented_control("**Escolha quais preços ver**", list(partes), default="caro", required=True,
                                 format_func=lambda p: f"{nomes_partes[p]} ({len(partes[p])})", width="stretch")
    itens = partes[parte]

    st.markdown(explicacao[parte])
    if len(itens):
        lidos = ". ".join(f"{i.alimento}, {i.unidade}, {reais(i.preco)}" for i in itens.itertuples())
        ouvir(f"{ESTADOS[uf]}. {explicacao[parte].replace('**', '')} {lidos}.")

    if not len(itens):
        st.info("Nenhum alimento aqui neste mês.")
    else:
        mostrar(itens)

elif pagina == "frutas":
    pagina_epoca(uf, resumo, reais, etiqueta, ouvir, ESTILO_LINHAS)

elif pagina == "lista":
    lista = st.session_state.setdefault("lista", {})  # começa vazia: {alimento: quantidade}
    # Todos os alimentos do painel, mesmo os que não têm preço neste estado
    catalogo = dados.drop_duplicates("alimento").set_index("alimento")["icone"].to_dict()
    precos = resumo.set_index("alimento")

    def mostrar_nome(nome):
        return f"{catalogo.get(nome, '🛒')} {nome}"

    def adicionar():
        escolhido = (st.session_state["novo_item"] or "").strip()
        if escolhido:
            lista.setdefault(escolhido, 1)
        st.session_state["novo_item"] = None

    def mudar(nome, quanto):
        lista[nome] = min(99, max(1, lista[nome] + quanto))

    st.subheader("Monte a sua lista de compras")
    st.selectbox("**Escolha um produto ou escreva o nome dele**", [n for n in sorted(catalogo) if n not in lista],
                 index=None, format_func=mostrar_nome, placeholder="Toque aqui para escolher",
                 key="novo_item", on_change=adicionar, accept_new_options=True)

    if not lista:
        st.info("Sua lista está vazia. Escolha o primeiro produto.")
    else:
        texto = []
        for nome, quantidade in lista.items():
            if nome in precos.index:
                item = precos.loc[nome]
                unidade, preco, tag = item["unidade"], reais(item["preco"]), etiqueta(item)
                onde = " na Ceasa" if item["origem"] == "ceasa" else ""
                texto.append(f"☐ {quantidade} x {nome} ({unidade}): {preco} cada{onde}")
            else:
                unidade, preco, tag = "sem preço no painel", "", ""
                texto.append(f"☐ {quantidade} x {nome}")
            with st.container(border=True):
                st.html(f'{ESTILO_LINHAS}<div class="linha" style="border:0;padding:0">'
                        f'<div class="icone">{catalogo.get(nome, "🛒")}</div>'
                        f'<div class="nome"><b>{escape(nome)}</b><br><small>{escape(unidade)}</small></div>'
                        f'<div class="preco"><b>{preco}</b><br>{tag}</div></div>')
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.button("➖", key=f"menos_{nome}", on_click=mudar, args=(nome, -1), disabled=quantidade == 1)
                    st.text(str(quantidade), width="content")
                    st.button("➕", key=f"mais_{nome}", on_click=mudar, args=(nome, 1), disabled=quantidade == 99)
                    st.button("🗑️ Tirar", key=f"tirar_{nome}", on_click=lista.pop, args=(nome, None))
        if any(precos.loc[n, "origem"] == "ceasa" for n in lista if n in precos.index):
            st.caption("🚚 Preço com a etiqueta **Ceasa** é o que as feiras e os mercados pagam. No mercado, é mais caro.")

        ouvir("Sua lista. " + ". ".join(f"{quantidade} {nome}" for nome, quantidade in lista.items()) + ".")
        mensagem = "🛒 Minha lista de compras\n" + "\n".join(texto)
        st.link_button("💬 Mandar a lista no WhatsApp", f"https://wa.me/?text={quote(mensagem)}", width="stretch")
        st.button("🗑️ Limpar a lista toda", on_click=lista.clear, width="stretch")

elif pagina == "mes":
    nome = st.selectbox("**Escolha o alimento**", nomes, format_func=com_icone,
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