"""Preços mensais de varejo por estado (Conab): arquivo original -> tabela SQL limpa.

O arquivo da Conab só traz os últimos meses. Por isso cada download é guardado
com a data no nome, e os meses antigos continuam na tabela.
"""
from datetime import date
from pathlib import Path

import duckdb
import requests

URL = "https://portaldeinformacoes.conab.gov.br/downloads/arquivos/PrecosMensalUF.txt"
PASTA = Path("data/raw/conab")
LIMPO = Path("data/raw/conab/precos_mensal_uf_utf8.txt")
BANCO = Path("data/alimentos.duckdb")

CRIAR = """
CREATE TABLE IF NOT EXISTS stg_preco_varejo (
    mes DATE, uf VARCHAR, produto VARCHAR, tipo VARCHAR, preco_kg DOUBLE,
    PRIMARY KEY (mes, uf, produto, tipo)
)
"""

CARREGAR = f"""
INSERT OR REPLACE INTO stg_preco_varejo
SELECT MAKE_DATE(TRY_CAST(TRIM(ano) AS INTEGER), TRY_CAST(TRIM(mes) AS INTEGER), 1) AS mes,
       TRIM(uf), TRIM(produto), TRIM(classificao_produto),
       MEDIAN(TRY_CAST(REPLACE(TRIM(valor_produto_kg), ',', '.') AS DOUBLE)) AS preco_kg
FROM read_csv('{LIMPO.as_posix()}', delim = ';', header = true, all_varchar = true, quote = '')
WHERE UPPER(dsc_nivel_comercializacao) LIKE '%VAREJO%'
GROUP BY ALL
HAVING preco_kg > 0
"""

LISTA = """
SELECT produto, tipo, COUNT(DISTINCT uf) AS ufs, COUNT(DISTINCT mes) AS meses,
       STRFTIME(MAX(mes), '%m/%Y') AS ultimo,
       ROUND(MIN(preco_kg), 2), ROUND(MEDIAN(preco_kg), 2), ROUND(MAX(preco_kg), 2)
FROM stg_preco_varejo
GROUP BY produto, tipo
HAVING ufs >= 5
ORDER BY produto, tipo
"""


def decodificar(linha: bytes) -> str:
    """O arquivo pode misturar duas codificações, então cada linha é testada."""
    try:
        return linha.decode("utf-8")
    except UnicodeDecodeError:
        return linha.decode("latin-1")


def main() -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    print("Baixando preços de varejo da Conab...")
    resposta = requests.get(URL, timeout=120)
    resposta.raise_for_status()
    linhas = [decodificar(x) for x in resposta.content.splitlines()]
    if not linhas or "valor_produto_kg" not in linhas[0]:
        raise SystemExit("O arquivo não tem o cabeçalho esperado. Nada foi alterado.")

    (PASTA / f"PrecosMensalUF_{date.today():%Y%m%d}.txt").write_bytes(resposta.content)
    LIMPO.write_text("\n".join(linhas).lstrip("\ufeff"), encoding="utf-8")

    with duckdb.connect(str(BANCO)) as con:
        con.execute(CRIAR)
        con.execute(CARREGAR)
        total, ufs, inicio, fim = con.execute(
            "SELECT COUNT(*), COUNT(DISTINCT uf), MIN(mes), MAX(mes) FROM stg_preco_varejo"
        ).fetchall()[0]
        print(f"\n{total} preços, {ufs} estados, de {inicio} a {fim}\n")
        print("produto;tipo;ufs;meses;ultimo;minimo;mediana;maximo")
        for linha in con.execute(LISTA).fetchall():
            print(*linha, sep=";")


if __name__ == "__main__":
    main()