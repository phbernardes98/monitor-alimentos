# Monitor de Preços de Alimentos

**Quando o preço sobe na Ceasa, em quanto tempo o consumidor sente?**

Pipeline em Python e SQL que compara os preços no atacado (Conab/Prohort) com a inflação ao consumidor (IPCA/IBGE) para 7 alimentos.

![Painel](painel/painel.png)

## Principais achados
- **A variação aparece já no mesmo mês.** Entre janeiro de 2024 e outubro de 2026, a correlação entre Ceasa e IPCA foi de 0,71 (batata-doce) a 0,97 (cenoura), e caiu no mês seguinte em todos os produtos.
- **O tomate subiu 161% em 12 meses**, e a cebola, 139% (até novembro de 2026).
- **A alta do tomate foi nacional:** em novembro, de 27% em Curitiba a 61% em Aracaju.

## Como funciona
```
API do IBGE ───┐
               ├─> dados brutos ─> DuckDB (limpeza e SQL) ─> CSV ─> Streamlit
Arquivo Conab ─┘
```

## Decisões de tratamento
- 67.255 linhas repetidas da Conab, todas com o mesmo preço, foram removidas.
- Cada Ceasa é comparada com ela mesma no mês anterior, porque nem todas informam preços todos os meses.
- Usei a mediana entre as Ceasas para reduzir o efeito de valores extremos.
- Produtos das duas fontes são ligados pelo código do IPCA, não pelo nome.

## Limitações
- Correlação não prova causa.
- Os dados da Conab usados aqui vão até 4 de novembro de 2026, então a comparação termina em outubro.
- As Ceasas e as regiões do IPCA não cobrem exatamente os mesmos lugares.

## Como rodar (Windows, Prompt de Comando)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python ipca_alimentos.py --inicio 202401 --fim 202611
python conab_precos.py
python exportar_painel.py
streamlit run app.py
```

## Fontes
- IBGE: IPCA, tabela 7060
- Conab: Programa Brasileiro de Modernização do Mercado Hortigranjeiro (Prohort)