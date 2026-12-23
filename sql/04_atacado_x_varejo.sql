WITH atacado_mes AS (
    -- preço médio do mês em cada Ceasa
    SELECT DATE_TRUNC('month', data)::DATE AS mes, ceasa, AVG(preco) AS preco
    FROM stg_preco_atacado
    WHERE produto = 'TOMATE'
    GROUP BY ALL
),
variacao_ceasa AS (
    -- cada Ceasa comparada com ela mesma no mês anterior
    SELECT atual.mes, atual.preco,
           (atual.preco / anterior.preco - 1) * 100 AS variacao
    FROM atacado_mes AS atual
    JOIN atacado_mes AS anterior
      ON anterior.ceasa = atual.ceasa
     AND anterior.mes = atual.mes - INTERVAL 1 MONTH
),
atacado AS (
    SELECT mes,
           COUNT(*)                   AS ceasas,
           ROUND(MEDIAN(preco), 2)    AS preco_kg,
           ROUND(MEDIAN(variacao), 1) AS atacado_pct
    FROM variacao_ceasa
    GROUP BY mes
)
SELECT a.mes, a.ceasas, a.preco_kg, a.atacado_pct,
       ROUND(i.variacao_mensal_pct, 1) AS ipca_pct
FROM atacado AS a
JOIN fato_ipca_alimentos AS i
  ON i.mes = a.mes
 AND i.produto_codigo = '1103028'
 AND i.localidade = 'Brasil'
WHERE a.mes BETWEEN DATE '2025-11-01' AND DATE '2026-10-01'
ORDER BY a.mes;