"""Preços diários no atacado (Conab/Prohort): arquivo original -> tabela SQL limpa.

Uso:
    python conab_precos.py            usa o arquivo já baixado (baixa se não existir)
    python conab_precos.py --baixar   baixa a versão mais recente antes de carregar
"""
import argparse
from pathlib import Path

import duckdb
import requests

URL = "https://portaldeinformacoes.conab.gov.br/downloads/arquivos/ProhortDiario.txt"
ARQUIVO = Path("data/raw/conab/ProhortDiario.txt")
BANCO = Path("data/alimentos.duckdb")

# 1) Lê tudo como texto, para nenhum valor estranho ser descartado sem aviso
LER_BRUTO = f"""
CREATE OR REPLACE TEMP TABLE bruto AS
SELECT * FROM read_csv('{ARQUIVO.as_posix()}',
    delim = ';', header = true, all_varchar = true, quote = '', encoding = 'latin-1')
"""

# 2) Tira espaços sobrando e converte data e preço
LIMPAR = """
CREATE OR REPLACE TABLE stg_preco_atacado AS
SELECT DISTINCT TRY_CAST(REPLACE(LEFT(TRIM(data_preco), 10), '/', '-') AS DATE) AS data,
       TRIM(cod_ibge_municipio)        AS municipio_id,
       TRIM(municipio_ceasa)           AS municipio,
       TRIM(uf_ceasa)                  AS uf,
       TRIM(dsc_ceasa)                 AS ceasa,
       TRIM(dsc_produto)               AS produto,
       TRIM(sig_unidade_medida)        AS unidade,
       TRY_CAST(REPLACE(TRIM(preco_diario), ',', '.') AS DOUBLE) AS preco
FROM bruto
"""

RESUMO = """
SELECT COUNT(*)                                       AS linhas,
       COUNT(DISTINCT ceasa)                          AS ceasas,
       COUNT(DISTINCT produto)                        AS produtos,
       MIN(data)                                      AS primeira_data,
       MAX(data)                                      AS ultima_data,
       COUNT(*) FILTER (data IS NULL)                 AS sem_data,
       COUNT(*) FILTER (preco IS NULL OR preco <= 0)  AS preco_invalido,
       COUNT(*) - (SELECT COUNT(*) FROM (
           SELECT DISTINCT data, ceasa, produto, unidade FROM stg_preco_atacado
       ))                                             AS repetidas
FROM stg_preco_atacado
"""

PRODUTOS = """
SELECT produto, unidade,
       COUNT(*)                AS linhas,
       COUNT(DISTINCT ceasa)   AS ceasas,
       MAX(data)               AS ultima_data,
       MIN(preco)              AS minimo,
       ROUND(MEDIAN(preco), 2) AS mediana,
       MAX(preco)              AS maximo
FROM stg_preco_atacado
WHERE regexp_matches(produto, 'TOMATE|BATATA|CEBOLA|CENOURA|BANANA')
GROUP BY produto, unidade
ORDER BY produto, unidade
"""


def baixar() -> None:
    print("Baixando o arquivo da Conab (cerca de 190 MB)...")
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    temporario = ARQUIVO.with_suffix(".tmp")
    with requests.get(URL, stream=True, timeout=120) as resposta:
        resposta.raise_for_status()
        with open(temporario, "wb") as f:
            for pedaco in resposta.iter_content(chunk_size=1024 * 1024):
                f.write(pedaco)
    with open(temporario, encoding="latin-1") as f:
        if not f.readline().startswith("municipio_ceasa;"):
            raise SystemExit("O arquivo baixado não tem o cabeçalho esperado. O antigo foi mantido.")
    temporario.replace(ARQUIVO)  # só troca o antigo se o novo estiver certo


def main() -> None:
    parser = argparse.ArgumentParser(description="Carrega os preços das Ceasas")
    parser.add_argument("--baixar", action="store_true", help="baixa a versão mais recente")
    args = parser.parse_args()

    if args.baixar or not ARQUIVO.exists():
        baixar()

    BANCO.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(BANCO)) as con:
        print("Lendo e limpando...")
        con.execute(LER_BRUTO)
        con.execute(LIMPAR)
        print("\nRESUMO")
        resultado = con.execute(RESUMO)
        colunas = [c[0] for c in resultado.description]
        for coluna, valor in zip(colunas, resultado.fetchall()[0]):
            print(f"  {coluna}: {valor}")
        print("\nPRODUTOS")
        con.sql(PRODUTOS).show(max_rows=60, max_width=200)


if __name__ == "__main__":
    main()