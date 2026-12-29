from pathlib import Path

import duckdb

DESTINO = Path("painel/epoca_frutas.csv")

consulta = Path("sql/08_epoca_frutas.sql").read_text(encoding="utf-8")

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    tabelas = {t[0] for t in con.execute("SELECT table_name FROM duckdb_tables()").fetchall()}
    if "stg_preco_atacado" not in tabelas:
        raise SystemExit("Faltam dados neste computador. Rode antes: python conab_precos.py")
    dados = con.sql(consulta).df()

estados = dados.loc[dados["nivel"] == "estado", "local"].nunique()
regioes = dados.loc[dados["nivel"] == "regiao", "local"].nunique()
frutas = dados["fruta"].nunique()
if frutas < 18 or regioes < 5:
    raise SystemExit(f"Só {frutas} frutas e {regioes} regiões. O arquivo antigo foi mantido.")

dados.to_csv(DESTINO, index=False, encoding="utf-8")
print(f"{frutas} frutas, {estados} estados e {regioes} regiões salvos em {DESTINO}")