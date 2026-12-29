### 👉 [Abrir o site](https://preco-dos-alimentos.streamlit.app)

# Alimente-se: preço dos alimentos

**Site gratuito que mostra o que está caro, o que está barato e quais são as frutas da época em cada estado do Brasil.**

Feito para qualquer pessoa usar, inclusive quem tem pouca leitura: frases curtas, letras grandes, preços em reais e um botão que lê as informações em voz alta.

![Telas do site no celular: menu, preços e calendário das frutas](painel/painel.png)

## O que dá para fazer
- **Preços:** ver quais alimentos subiram ou baixaram em relação ao mês anterior
- **Frutas da época:** ver as frutas de cada estação, com o preço e os meses em que costumam ficar mais baratas
- **Calendário das frutas:** ver a época de cada fruta em uma única tabela
- **Lista de mercado:** montar uma lista de compras com os preços e mandar pelo WhatsApp
- **Preço mês a mês:** acompanhar o preço de um alimento

São 95 alimentos: 69 com preço de mercado e 26 só com preço da Ceasa.

## Como funciona
```
Conab (varejo) ──┐
Conab (Ceasas) ──┼─> dados brutos ─> DuckDB (limpeza e SQL) ─> CSV ─> Streamlit
IBGE (IPCA) ─────┘
```
O site usa os preços de varejo e das Ceasas. O IPCA entra só no estudo abaixo.

**Atualização automática:** toda terça-feira, o GitHub Actions baixa os dados da Conab, refaz os arquivos, testa as páginas e publica os preços novos.

## Como descobri quando cada fruta fica mais barata
1. Usei os preços das Ceasas desde junho de 2022.
2. Comparei o preço de cada mês com a média dos 12 meses em volta dele. Assim, a inflação não se confunde com a época da fruta.
3. Para cada mês do ano, peguei a mediana dessas comparações, com pelo menos 3 anos de dados.
4. Se o preço costuma ficar 10% ou mais abaixo da média, a fruta ganha o selo "Costuma baixar".

Quando faltam dados do estado, o site usa os da região. A consulta está em [`sql/08_epoca_frutas.sql`](sql/08_epoca_frutas.sql).

## Estudo: a alta na Ceasa chega rápido ao consumidor?
**Sim, no mesmo mês.** Comparei a variação mensal dos preços nas Ceasas com a do IPCA, de janeiro de 2024 a outubro de 2026, para 7 alimentos. A correlação no mesmo mês foi de 0,71 (batata-doce) a 0,97 (cenoura), e caiu no mês seguinte em todos.

A consulta está em [`sql/05_defasagem.sql`](sql/05_defasagem.sql).

## Decisões de tratamento
- "Caro" e "barato" significam mais de 5% acima ou abaixo do mês anterior, no mesmo estado.
- Os preços por kg foram convertidos para a embalagem comum: arroz de 5 kg, café de 500 g, dúzia de ovos.
- A Conab informa o óleo por kg. A garrafa de 900 ml foi calculada como 0,9 do valor, conta que ficou próxima dos preços de mercado em Belo Horizonte.
- As linhas repetidas da base das Ceasas são removidas. Na primeira carga, foram 67.255, todas com o mesmo preço.

## Limitações
- São médias mensais por estado: o preço em um mercado específico pode ser diferente.
- O preço da Ceasa é de atacado. No mercado, o consumidor paga mais.
- O arquivo de varejo da Conab traz só os últimos 12 meses.
- A lista de frutas por estação vale para o Brasil todo. Em cada região, a época pode mudar.
- O selo "Costuma baixar" mostra o que aconteceu nos anos anteriores. Não é uma previsão.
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
python exportar_epoca.py
```

## Próximo passo
Um mapa das feiras livres.

## Fontes
- Conab: preços agropecuários (varejo) e Prohort (Ceasas)
- IBGE: IPCA, tabela 7060
- Organis: [as frutas de cada estação](https://organis.org.br/as-frutas-de-cada-estacao/)

Este projeto não tem vínculo com o governo.

## Sobre o projeto
Este é um projeto antigo que eu queria tirar do papel: usar dados públicos para ajudar as pessoas no dia a dia.

## Agradecimentos
À minha amiga Amanda, que me ajudou neste projeto, e a todos que testaram o site e mandaram sugestões. 💚