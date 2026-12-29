"""Página "Frutas da época": as frutas de cada estação e quando costumam ficar mais baratas."""
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
REGIOES = {
    "Norte": ["AC", "AM", "AP", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MS", "MT"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"],
}

# estação: (ícone, quando é, meses)
ESTACOES = {
    "Verão": ("☀️", "do fim de dezembro até março", [12, 1, 2, 3]),
    "Outono": ("🍂", "de março até junho", [3, 4, 5, 6]),
    "Inverno": ("❄️", "de junho até setembro", [6, 7, 8, 9]),
    "Primavera": ("🌸", "de setembro até dezembro", [9, 10, 11, 12]),
}

# fruta: (ícone, estações, nome dela na lista de preços)
# V = verão, O = outono, I = inverno, P = primavera
# Fonte das estações: Organis, "As frutas de cada estação"
FRUTAS = {
    "Abacate": ("🥑", "VO", "Abacate"),
    "Abacaxi": ("🍍", "VP", "Abacaxi"),
    "Acerola": ("🍒", "VP", None),
    "Ameixa": ("🟣", "V", None),
    "Amora": ("🫐", "P", None),
    "Banana": ("🍌", "VOIP", "Banana prata"),
    "Caju": ("🌰", "VIP", None),
    "Caqui": ("🍅", "OI", None),
    "Carambola": ("⭐", "VI", None),
    "Coco": ("🥥", "VOIP", "Coco verde"),
    "Cupuaçu": ("🟤", "VP", None),
    "Figo": ("🟣", "VO", None),
    "Goiaba": ("🍐", "VO", "Goiaba"),
    "Graviola": ("🍈", "VO", None),
    "Jabuticaba": ("⚫", "P", None),
    "Jaca": ("🍈", "VP", None),
    "Kiwi": ("🥝", "OI", None),
    "Laranja": ("🍊", "VOIP", "Laranja"),
    "Lichia": ("🔴", "V", None),
    "Limão": ("🍋", "VO", "Limão"),
    "Maçã": ("🍎", "VOI", "Maçã"),
    "Mamão": ("🍈", "VOP", "Mamão"),
    "Manga": ("🥭", "VOP", "Manga"),
    "Maracujá": ("🟡", "VP", "Maracujá"),
    "Melancia": ("🍉", "VP", "Melancia"),
    "Melão": ("🍈", "VP", "Melão"),
    "Mexerica": ("🍊", "IP", "Tangerina"),
    "Morango": ("🍓", "I", "Morango"),
    "Pera": ("🍐", "VO", "Pera"),
    "Pêssego": ("🍑", "VP", None),
    "Pitanga": ("🍒", "VP", None),
    "Uva": ("🍇", "VOI", "Uva Itália"),
}

ESTILO = """<style>
.st-key-trocar_visao button { justify-content: flex-start; padding: 12px 16px; border-radius: 16px;
                              border: 2px solid #e0ac00; background: #fff3c4; }
.st-key-trocar_visao button > div { justify-content: flex-start; }
.st-key-trocar_visao button p { font-size: 1rem; line-height: 1.45; text-align: left; }
.st-key-trocar_visao button strong { font-size: 1.2rem; }
.barata { display: inline-block; font-size: .8rem; font-weight: 600; line-height: 1.6; padding: 0 8px;
          margin-top: 3px; border-radius: 12px; background: #dbe9ff; color: #174a8c; }
.calendario { width: 100%; border-collapse: separate; border-spacing: 3px; table-layout: fixed; }
.calendario thead th { position: sticky; top: 0; z-index: 1; background: #fff; }
.calendario th { font-size: .75rem; font-weight: 600; padding: 4px 0; text-align: center; }
.calendario th.fruta, .calendario td.fruta { width: 34%; text-align: left; font-size: .95rem; }
.calendario td { height: 30px; border-radius: 6px; background: #eeece6; text-align: center; }
.calendario td.fruta { background: none; }
.calendario td.tem { background: #1a7f37; color: white; font-weight: 700; }
.calendario thead th.agora { background: #ffcf33; border-radius: 6px; }
</style>"""


@st.cache_data(ttl=600)
def carregar_indices():
    return pd.read_csv("painel/epoca_frutas.csv")


def estacao_de_hoje():
    hoje = datetime.now(ZoneInfo("America/Sao_Paulo"))
    dia = (hoje.month, hoje.day)
    if dia >= (12, 21) or dia < (3, 20):
        return "Verão"
    if dia < (6, 21):
        return "Outono"
    if dia < (9, 22):
        return "Inverno"
    return "Primavera"


def meses_baratos(uf):
    """Frutas e meses com preço pelo menos 10% abaixo do normal. Usa o estado ou, se faltar, a região."""
    regiao = next(nome for nome, ufs in REGIOES.items() if uf in ufs)
    indices = carregar_indices()
    do_estado = indices[(indices["nivel"] == "estado") & (indices["local"] == uf)]
    da_regiao = indices[(indices["nivel"] == "regiao") & (indices["local"] == regiao)]
    da_regiao = da_regiao[~da_regiao["fruta"].isin(do_estado["fruta"])]
    juntos = pd.concat([do_estado, da_regiao])
    baratos = juntos[juntos["indice"] <= 0.90]
    return set(zip(baratos["fruta"], baratos["mes"])), bool(len(do_estado)), regiao


def juntar(nomes):
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]


def trocar_visao():
    st.session_state["calendario"] = not st.session_state.get("calendario", False)


def pagina_epoca(uf, resumo, reais, etiqueta, ouvir, estilo_linhas):
    st.html(ESTILO)
    no_calendario = st.session_state.get("calendario", False)
    if no_calendario:
        texto = "🍓 **Ver a lista de frutas**  \nFrutas de cada estação, com o preço"
    else:
        texto = "📅 **Ver o calendário das frutas**  \nTodas as frutas e a época de cada uma"
    st.button(texto, key="trocar_visao", on_click=trocar_visao, width="stretch")

    if no_calendario:
        mostrar_calendario()
    else:
        mostrar_lista(uf, resumo, reais, etiqueta, ouvir, estilo_linhas)
    st.caption("Frutas de cada estação: [Organis](https://organis.org.br/as-frutas-de-cada-estacao/). "
               "A lista vale para o Brasil todo. **Na sua região, a época pode mudar.**")


def mostrar_lista(uf, resumo, reais, etiqueta, ouvir, estilo_linhas):
    """As frutas de uma estação, com o preço no estado."""
    agora = estacao_de_hoje()
    estacao = st.segmented_control("**Escolha a estação do ano**", list(ESTACOES), default=agora, required=True,
                                   format_func=lambda e: f"{ESTACOES[e][0]} {e}", width="stretch")
    icone_estacao, quando, meses = ESTACOES[estacao]
    baratos, tem_estado, regiao = meses_baratos(uf)
    precos = resumo.set_index("alimento")

    st.subheader(f"{icone_estacao} Frutas {'da' if estacao == 'Primavera' else 'do'} {estacao.lower()}")
    st.markdown(("**É a estação de agora.** " if estacao == agora else "") + f"Vai {quando}.")

    da_estacao = [f for f, (_, estacoes, _) in FRUTAS.items() if estacao[0] in estacoes]
    ouvir(f"Frutas {'da' if estacao == 'Primavera' else 'do'} {estacao.lower()}: {juntar(da_estacao)}.")

    linhas = []
    for fruta in da_estacao:
        icone, _, nome_preco = FRUTAS[fruta]
        em_baixa = [MESES[m - 1] for m in meses if (nome_preco, m) in baratos]
        selo = f'<br><span class="barata">💰 Costuma baixar: {juntar(em_baixa)}</span>' if em_baixa else ""
        preco = ""
        if nome_preco in precos.index:
            item = precos.loc[nome_preco]
            tipo = f"{escape(nome_preco)}<br>" if nome_preco != fruta else ""
            preco = f'<b>{reais(item["preco"])}</b><br><small>{tipo}{escape(item["unidade"])}</small><br>{etiqueta(item)}'
        linhas.append(f'<div class="linha"><div class="icone">{icone}</div><div class="nome"><b>{escape(fruta)}</b>'
                      f'{selo}</div><div class="preco">{preco}</div></div>')
    st.html(estilo_linhas + "".join(linhas))

    explicar(tem_estado, regiao)


def explicar(tem_estado, regiao):
    """Conta, em palavras simples, de onde vem o selo de preço baixo."""
    if tem_estado:
        onde = f"do seu estado. Se faltar preço de uma fruta, usamos as Ceasas da região {regiao}"
    else:
        onde = f"da região {regiao}, porque faltam preços do seu estado"
    with st.container(border=True):
        st.markdown("#### 💡 Como sabemos quando a fruta fica mais barata?")
        st.markdown(
            f"1. Olhamos os preços desde junho de 2022 nas Ceasas {onde}.\n"
            "2. Comparamos o preço de cada mês com o preço médio de um ano.\n"
            "3. Se a fruta costuma custar **pelo menos 10% menos** em um mês, esse mês aparece no selo azul.")
        st.markdown("**Exemplo:** uma fruta custa R\\$ 10,00 em média. No mês do selo, ela costuma custar "
                    "R\\$ 9,00 ou menos.")
        st.markdown("Isso é o que **costuma** acontecer. Chuva, seca ou frio podem mudar o preço.")
    st.caption("Preços: Conab, órgão do governo federal.")


def mostrar_calendario():
    """Todas as frutas, com um ✓ nas estações de cada uma."""
    agora = estacao_de_hoje()
    st.subheader("📅 Calendário das frutas")
    st.markdown(f"O **✓** mostra a época de cada fruta. Em amarelo, a estação de agora: **{agora.lower()}**.")
    cabecalho = "".join(f'<th class="{"agora" if e == agora else ""}">{dados[0]}<br>{e}</th>'
                        for e, dados in ESTACOES.items())
    corpo = "".join(
        f'<tr><td class="fruta">{icone} {escape(fruta)}</td>'
        + "".join('<td class="tem">✓</td>' if e[0] in estacoes else "<td></td>" for e in ESTACOES) + "</tr>"
        for fruta, (icone, estacoes, _) in FRUTAS.items())
    st.html('<table class="calendario"><thead><tr><th class="fruta">Fruta</th>'
            f'{cabecalho}</tr></thead><tbody>{corpo}</tbody></table>')