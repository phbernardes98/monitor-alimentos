WITH de_para (produto, produto_conab, produto_codigo) AS (
    VALUES ('Tomate',        'TOMATE',        '1103028'),
           ('Batata',        'BATATA',        '1103003'),
           ('Batata-doce',   'BATATA DOCE',   '1103002'),
           ('Cebola',        'CEBOLA',        '1103043'),
           ('Cenoura',       'CENOURA',       '1103044'),
           ('Banana nanica', 'BANANA NANICA', '1106005'),
           ('Banana prata',  'BANANA PRATA',  '1106008')
),
atacado_mes AS (
    SELECT DATE_TRUNC('month', data)::DATE AS mes, ceasa, produto, AVG(preco) AS preco
    FROM stg_preco_atacado
    WHERE data < DATE '2026-11-01'  -- novembro ainda está incompleto na Conab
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
)
SELECT d.produto, i.mes, i.localidade,
       i.variacao_mensal_pct AS varejo,
       a.variacao            AS atacado
FROM de_para AS d
JOIN fato_ipca_alimentos AS i ON i.produto_codigo = d.produto_codigo
LEFT JOIN atacado AS a ON a.produto = d.produto_conab AND a.mes = i.mes
ORDER BY d.produto, i.mes, i.localidade;