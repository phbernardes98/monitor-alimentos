### 👉 [Abrir o painel](https://preco-dos-alimentos.streamlit.app)

# Alimente-se: preço dos alimentos

**Painel simples que mostra o que está caro e o que está barato em cada estado do Brasil.**

Feito para qualquer pessoa usar, inclusive quem tem pouca leitura: frases curtas, letras grandes, preços em reais e um botão que lê as informações em voz alta.

![Painel](painel/painel.png)

## O que dá para fazer
- Ver quais alimentos subiram ou baixaram de preço em relação ao mês anterior
- Montar uma lista de compras com os preços e mandar pelo WhatsApp
- Ver o preço de um alimento mês a mês

São 95 alimentos: 69 com preço de mercado e os demais com preço da Ceasa.
## Como funciona
```
Conab (varejo) ──┐
Conab (Ceasas) ──┼─> dados brutos ─> DuckDB (limpeza e SQL) ─> CSV ─> Streamlit
IBGE (IPCA) ─────┘
```
O painel usa os preços de varejo. As outras duas fontes alimentam o estudo abaixo.

## Estudo: a alta na Ceasa chega rápido ao consumidor?
**Sim, no mesmo mês.** Comparei a variação mensal dos preços nas Ceasas com a do IPCA, de janeiro de 2024 a outubro de 2026, para 7 alimentos. A correlação no mesmo mês foi de 0,71 (batata-doce) a 0,97 (cenoura), e caiu no mês seguinte em todos.

A consulta está em [`sql/05_defasagem.sql`](sql/05_defasagem.sql).

## Decisões de tratamento
- "Caro" e "barato" significam mais de 5% acima ou abaixo do mês anterior, no mesmo estado.
- Os preços por kg foram convertidos para a embalagem comum: arroz de 5 kg, café de 500 g, dúzia de ovos.
- A Conab informa o óleo por kg. A garrafa de 900 ml foi calculada como 0,9 do valor, conta que ficou próxima dos preços de mercado em Belo Horizonte.
- 67.255 linhas repetidas da base das Ceasas, todas com o mesmo preço, foram removidas.

## Limitações
- São médias mensais por estado: o preço em um mercado específico pode ser diferente.
- O arquivo de varejo da Conab traz só os últimos 12 meses.
- Os dados das Ceasas usados aqui vão até 4 de novembro de 2026.
- Correlação não prova causa.

## Como rodar (Windows, Prompt de Comando)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Para refazer os dados desde a origem:
```
python ipca_alimentos.py --inicio 202401 --fim 202611
python conab_precos.py
python conab_varejo.py
python exportar_painel.py
python exportar_varejo.py
```

## Fontes
- Conab: preços agropecuários (varejo) e Prohort (Ceasas)
- IBGE: IPCA, tabela 7060

Este projeto não tem vínculo com o governo.

## Sobre o projeto
Este é um projeto antigo que eu queria tirar do papel: usar dados públicos para ajudar as pessoas no dia a dia.

## Agradecimentos
À minha amiga Amanda, que me ajudou neste projeto. 💚