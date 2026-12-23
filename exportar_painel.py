from pathlib import Path

import duckdb

DESTINO = Path("painel/dados_painel.csv")

consulta = Path("sql/06_painel.sql").read_text(encoding="utf-8")
DESTINO.parent.mkdir(exist_ok=True)

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    dados = con.sql(consulta).df()

if dados["produto"].nunique() != 7:
    raise SystemExit("Faltam produtos no resultado. O arquivo antigo foi mantido.")

dados.to_csv(DESTINO, index=False, encoding="utf-8")
print(f"{len(dados)} linhas salvas em {DESTINO}")