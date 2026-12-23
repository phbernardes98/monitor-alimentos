from pathlib import Path

import duckdb
import pandas as pd

DESTINO = Path("painel/precos_varejo.csv")
CHAVE = ["origem", "alimento", "uf", "mes"]

consulta = Path("sql/07_varejo_painel.sql").read_text(encoding="utf-8")

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    tabelas = {t[0] for t in con.execute("SELECT table_name FROM duckdb_tables()").fetchall()}
    for tabela, script in {"stg_preco_varejo": "conab_varejo.py", "stg_preco_atacado": "conab_precos.py"}.items():
        if tabela not in tabelas:
            raise SystemExit(f"Faltam dados neste computador. Rode antes: python {script}")
    novos = con.sql(consulta).df()

mercado = novos.loc[novos["origem"] == "mercado", "alimento"].nunique()
ceasa = novos.loc[novos["origem"] == "ceasa", "alimento"].nunique()
estados = novos["uf"].nunique()
if mercado < 60 or ceasa < 40 or estados < 27:
    raise SystemExit(f"Só {mercado} alimentos de mercado, {ceasa} da Ceasa e {estados} estados. "
                     "O arquivo antigo foi mantido.")

# Junta com o que já estava publicado: o preço novo vale, e os meses antigos continuam
novos["mes"] = pd.to_datetime(novos["mes"])
dados = novos
if DESTINO.exists():
    antigos = pd.read_csv(DESTINO, parse_dates=["mes"])
    if "origem" not in antigos:
        antigos["origem"] = "mercado"
    dados = pd.concat([antigos, novos]).drop_duplicates(CHAVE, keep="last")

dados = dados[list(novos.columns)].sort_values(["origem", "grupo", "alimento", "uf", "mes"])
dados.to_csv(DESTINO, index=False, encoding="utf-8", date_format="%Y-%m-%d")

print(f"{dados['alimento'].nunique()} alimentos, {estados} estados")
for origem, g in dados.groupby("origem"):
    print(f"  {origem}: {g['alimento'].nunique()} alimentos, até {g['mes'].max():%m/%Y}")