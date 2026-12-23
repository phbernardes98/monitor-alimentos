# Monitor de Preços de Alimentos

Pipeline em Python e SQL que acompanha a inflação dos alimentos no Brasil com dados do IBGE (IPCA, tabela 7060).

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