import duckdb

CONSULTAS = {
    "VAREJO": ("stg_preco_varejo", """
        SELECT produto, tipo, COUNT(DISTINCT uf), MAX(mes), ROUND(MEDIAN(preco_kg), 2)
        FROM stg_preco_varejo GROUP BY ALL ORDER BY ALL"""),
    "CEASA": ("stg_preco_atacado", """
        SELECT produto, unidade, COUNT(DISTINCT uf), MAX(data), ROUND(MEDIAN(preco), 2)
        FROM stg_preco_atacado WHERE data >= DATE '2026-09-01' GROUP BY ALL ORDER BY ALL"""),
}

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    tabelas = {t[0] for t in con.execute("SELECT table_name FROM duckdb_tables()").fetchall()}
    for nome, (tabela, consulta) in CONSULTAS.items():
        print(f"\n=== {nome}")
        if tabela not in tabelas:
            print("tabela não encontrada")
            continue
        for linha in con.execute(consulta).fetchall():
            print(*linha, sep=";")
        