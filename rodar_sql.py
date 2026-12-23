import sys
from pathlib import Path

import duckdb

consulta = Path(sys.argv[1]).read_text(encoding="utf-8")

with duckdb.connect("data/alimentos.duckdb", read_only=True) as con:
    con.sql(consulta).show(max_rows=50)
    