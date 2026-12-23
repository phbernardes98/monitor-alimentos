WITH por_dia AS (
    SELECT data, ceasa, produto,
           MIN(preco) AS menor,
           MAX(preco) AS maior
    FROM stg_preco_atacado
    GROUP BY data, ceasa, produto
    HAVING COUNT(*) > 1
)
SELECT CASE WHEN menor = maior THEN 'igual' ELSE 'diferente' END AS preco,
       COUNT(*)                                     AS casos,
       COUNT(DISTINCT ceasa)                        AS ceasas,
       ROUND(MEDIAN((maior / menor - 1) * 100), 1)  AS dif_mediana,
       ROUND(MAX((maior / menor - 1) * 100), 1)     AS dif_maxima,
       MAX(data)                                    AS ultima_data
FROM por_dia
GROUP BY ALL
ORDER BY casos DESC;