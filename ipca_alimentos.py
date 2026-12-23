"""Primeira fatia do pipeline: IPCA de alimentos (IBGE, tabela 7060) -> JSON bruto -> DuckDB.

Uso:
    pip install requests duckdb
    python ipca_alimentos.py --inicio 202401 --fim 202611

Rodar de novo é seguro: meses já baixados não são baixados outra vez
(use --forcar para isso) e a carga substitui linhas em vez de duplicar.
"""
import argparse
import json
import logging
import time
from pathlib import Path

import duckdb
import requests

API = "https://servicodados.ibge.gov.br/api/v3/agregados/7060"
VARIAVEIS = {"63": "variacao_mensal_pct", "66": "peso_mensal_pct"}
PASTA_RAW = Path("data/raw/ipca")
BANCO = Path("data/alimentos.duckdb")

log = logging.getLogger("ipca")


def buscar_json(url: str, tentativas: int = 5):
    """GET com espera crescente. Se esgotar as tentativas, levanta o erro."""
    for i in range(1, tentativas + 1):
        try:
            resposta = requests.get(url, timeout=60)
            resposta.raise_for_status()
            return resposta.json()
        except (requests.RequestException, ValueError) as erro:
            if i == tentativas:
                raise
            espera = 2**i
            log.warning("Falha %s/%s (%s). Nova tentativa em %ss", i, tentativas, erro, espera)
            time.sleep(espera)


def separar_codigo(nome: str) -> tuple[str, str]:
    """'1103028.Tomate' -> ('1103028', 'Tomate')"""
    codigo, ponto, descricao = nome.partition(".")
    return (codigo, descricao) if ponto and codigo.isdigit() else ("", nome)


def ids_de_alimentos(metadados: dict) -> list[str]:
    """Categorias do grupo 1 (Alimentação e bebidas), do grupo ao subitem."""
    classificacao = next(c for c in metadados["classificacoes"] if str(c["id"]) == "315")
    return [
        str(c["id"])
        for c in classificacao["categorias"]
        if separar_codigo(c["nome"])[0].startswith("1")
    ]


def meses(inicio: str, fim: str) -> list[str]:
    ano, mes = int(inicio[:4]), int(inicio[4:])
    saida = []
    while f"{ano}{mes:02d}" <= fim:
        saida.append(f"{ano}{mes:02d}")
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return saida


def extrair(periodo: str, ids: list[str], forcar: bool = False) -> Path:
    """Baixa um mês e guarda a resposta original, sem tratamento."""
    destino = PASTA_RAW / f"{periodo}.json"
    if destino.exists() and not forcar:
        log.info("%s já baixado", periodo)
        return destino
    url = (
        f"{API}/periodos/{periodo}/variaveis/{'|'.join(VARIAVEIS)}"
        f"?localidades=N1[all]|N6[all]|N7[all]&classificacao=315[{','.join(ids)}]"
    )
    dados = buscar_json(url)
    if not dados:
        raise ValueError(f"IBGE não devolveu dados para {periodo} (mês ainda não publicado?)")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    temporario.replace(destino)  # evita deixar arquivo pela metade
    log.info("%s baixado", periodo)
    return destino


def para_numero(valor: str):
    """O IBGE usa '-', '..' e '...' para valores ausentes."""
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def transformar(dados: list[dict]) -> list[tuple]:
    """JSON aninhado -> uma linha por mês, localidade e produto."""
    linhas: dict[tuple, dict] = {}
    for variavel in dados:
        coluna = VARIAVEIS[str(variavel["id"])]
        for resultado in variavel["resultados"]:
            (nome,) = resultado["classificacoes"][0]["categoria"].values()
            codigo, produto = separar_codigo(nome)
            for serie in resultado["series"]:
                local = serie["localidade"]
                for periodo, valor in serie["serie"].items():
                    chave = (periodo, str(local["id"]), local["nome"], codigo, produto)
                    linhas.setdefault(chave, {})[coluna] = para_numero(valor)
    return [
        (f"{p[:4]}-{p[4:]}-01", loc_id, loc, cod, prod, *(v.get(c) for c in VARIAVEIS.values()))
        for (p, loc_id, loc, cod, prod), v in linhas.items()
        if any(x is not None for x in v.values())
    ]


def carregar(con: duckdb.DuckDBPyConnection, linhas: list[tuple]) -> None:
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS fato_ipca_alimentos (
            mes DATE, localidade_id VARCHAR, localidade VARCHAR,
            produto_codigo VARCHAR, produto VARCHAR,
            variacao_mensal_pct DOUBLE, peso_mensal_pct DOUBLE,
            PRIMARY KEY (mes, localidade_id, produto_codigo)
        )
        """
    )
    if linhas:
        con.executemany("INSERT OR REPLACE INTO fato_ipca_alimentos VALUES (?,?,?,?,?,?,?)", linhas)


CONSULTA = """
-- O que mais pesou na inflação de alimentos do último mês (Brasil, só subitens)
SELECT produto,
       variacao_mensal_pct AS variacao_pct,
       ROUND(variacao_mensal_pct * peso_mensal_pct / 100, 3) AS impacto_pp
FROM fato_ipca_alimentos
WHERE mes = (SELECT MAX(mes) FROM fato_ipca_alimentos)
  AND localidade = 'Brasil'
  AND LENGTH(produto_codigo) = 7
ORDER BY impacto_pp DESC NULLS LAST
LIMIT 10
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--inicio", required=True, help="AAAAMM, a partir de 202001")
    parser.add_argument("--fim", required=True, help="AAAAMM")
    parser.add_argument("--forcar", action="store_true", help="baixa de novo meses já salvos")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    ids = ids_de_alimentos(buscar_json(f"{API}/metadados"))
    log.info("%s categorias de alimentos", len(ids))

    BANCO.parent.mkdir(parents=True, exist_ok=True)
    falhas = []
    with duckdb.connect(str(BANCO)) as con:
        for periodo in meses(args.inicio, args.fim):
            try:
                arquivo = extrair(periodo, ids, args.forcar)
                linhas = transformar(json.loads(arquivo.read_text(encoding="utf-8")))
                carregar(con, linhas)
                log.info("%s: %s linhas carregadas", periodo, len(linhas))
            except (requests.RequestException, ValueError) as erro:
                log.error("%s falhou: %s", periodo, erro)
                falhas.append(periodo)
        if con.execute("SELECT COUNT(*) FROM duckdb_tables() WHERE table_name = 'fato_ipca_alimentos'").fetchone()[0]:
            for linha in con.execute(CONSULTA).fetchall():
                print(*linha, sep=" | ")
    if falhas:  # termina com erro para a automação perceber
        raise SystemExit(f"Meses com falha: {', '.join(falhas)}")


if __name__ == "__main__":
    main()