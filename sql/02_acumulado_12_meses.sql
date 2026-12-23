WITH ultimos_12_meses AS (
    SELECT produto, variacao_mensal_pct
    FROM fato_ipca_alimentos
    WHERE localidade = 'Brasil'
      AND LENGTH(produto_codigo) = 7
      AND mes > (SELECT MAX(mes) FROM fato_ipca_alimentos) - INTERVAL 12 MONTH
)
SELECT produto,
       COUNT(variacao_mensal_pct) AS meses,
       ROUND((PRODUCT(1 + variacao_mensal_pct / 100) - 1) * 100, 2) AS acumulado_pct
FROM ultimos_12_meses
GROUP BY produto
HAVING COUNT(variacao_mensal_pct) = 12
ORDER BY acumulado_pct DESC
LIMIT 15;