from pathlib import Path

import duckdb
import pandas as pd

DESTINO = Path("painel/precos_varejo.csv")
CHAVE = ["alimento", "uf", "mes"]

consulta = Path("sql/07_varejo_painel.sql").read_text(encoding="utf-8")

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    novos = con.sql(consulta).df()

alimentos, estados = novos["alimento"].nunique(), novos["uf"].nunique()
if alimentos < 56 or estados < 27:
    raise SystemExit(f"Só {alimentos} alimentos e {estados} estados. O arquivo antigo foi mantido.")

# Junta com o que já estava publicado: o preço novo vale, e os meses antigos continuam
novos["mes"] = pd.to_datetime(novos["mes"])
if DESTINO.exists():
    antigos = pd.read_csv(DESTINO, parse_dates=["mes"])
    dados = pd.concat([antigos, novos]).drop_duplicates(CHAVE, keep="last")
else:
    dados = novos

dados = dados.sort_values(["grupo", "alimento", "uf", "mes"])
DESTINO.parent.mkdir(exist_ok=True)
dados.to_csv(DESTINO, index=False, encoding="utf-8", date_format="%Y-%m-%d")
print(f"{alimentos} alimentos, {estados} estados, de {dados['mes'].min():%m/%Y} a {dados['mes'].max():%m/%Y}")
print(f"{len(dados)} preços salvos em {DESTINO}")