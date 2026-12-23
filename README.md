# Monitor de Preços de Alimentos

Pipeline em Python e SQL que acompanha a inflação dos alimentos no Brasil com dados do IBGE (IPCA, tabela 7060).

## Primeiros achados (novembro de 2026)
- O tomate subiu 161% em 12 meses, e a cebola, 139%.
- No mês, o tomate subiu em todas as 16 regiões pesquisadas: de 27% em Curitiba a 61% em Aracaju.

## Como rodar (Windows, Prompt de Comando)
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python ipca_alimentos.py --inicio 202401 --fim 202611
    python rodar_sql.py sql/02_acumulado_12_meses.sql

## Próximos passos
- Preços no atacado (Conab/Prohort)
- Painel em Streamlit
- Atualização automática