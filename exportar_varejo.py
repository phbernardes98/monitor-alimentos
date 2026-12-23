from pathlib import Path

import duckdb

DESTINO = Path("painel/precos_varejo.csv")

consulta = Path("sql/07_varejo_painel.sql").read_text(encoding="utf-8")
DESTINO.parent.mkdir(exist_ok=True)

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    dados = con.sql(consulta).df()

alimentos, estados = dados["alimento"].nunique(), dados["uf"].nunique()
if alimentos < 35 or estados < 27:
    raise SystemExit(f"Só {alimentos} alimentos e {estados} estados. O arquivo antigo foi mantido.")

dados.to_csv(DESTINO, index=False, encoding="utf-8")
print(f"{alimentos} alimentos, {estados} estados, {len(dados)} preços salvos em {DESTINO}")