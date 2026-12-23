WITH de_para (produto_conab, produto_codigo) AS (
    VALUES ('TOMATE',        '1103028'),
           ('BATATA',        '1103003'),
           ('BATATA DOCE',   '1103002'),
           ('CEBOLA',        '1103043'),
           ('CENOURA',       '1103044'),
           ('BANANA NANICA', '1106005'),
           ('BANANA PRATA',  '1106008')
),
atacado_mes AS (
    SELECT DATE_TRUNC('month', data)::DATE AS mes, ceasa, produto, AVG(preco) AS preco
    FROM stg_preco_atacado
    WHERE data < DATE '2026-11-01'
    GROUP BY ALL
),
atacado AS (
    SELECT atual.mes, atual.produto,
           MEDIAN((atual.preco / anterior.preco - 1) * 100) AS variacao
    FROM atacado_mes AS atual
    JOIN atacado_mes AS anterior
      ON anterior.ceasa = atual.ceasa
     AND anterior.produto = atual.produto
     AND anterior.mes = atual.mes - INTERVAL 1 MONTH
    GROUP BY ALL
),
pares AS (
    -- cada mês do IPCA ao lado do atacado de 0, 1, 2 e 3 meses antes
    SELECT d.produto_conab AS produto, a.mes AS mes_atacado,
           DATE_DIFF('month', a.mes, i.mes) AS defasagem,
           a.variacao AS atacado, i.variacao_mensal_pct AS ipca
    FROM de_para AS d
    JOIN fato_ipca_alimentos AS i
      ON i.produto_codigo = d.produto_codigo AND i.localidade = 'Brasil'
    JOIN atacado AS a
      ON a.produto = d.produto_conab
     AND a.mes BETWEEN i.mes - INTERVAL 3 MONTH AND i.mes
)
SELECT produto,
       COUNT(*) FILTER (defasagem = 0)                      AS meses,
       ROUND(CORR(atacado, ipca) FILTER (defasagem = 0), 2) AS mesmo_mes,
       ROUND(CORR(atacado, ipca) FILTER (defasagem = 1), 2) AS um_mes,
       ROUND(CORR(atacado, ipca) FILTER (defasagem = 2), 2) AS dois_meses,
       ROUND(CORR(atacado, ipca) FILTER (defasagem = 3), 2) AS tres_meses
FROM pares
GROUP BY produto
ORDER BY mesmo_mes DESC;