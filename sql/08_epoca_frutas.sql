-- Em que meses cada fruta costuma ficar mais barata, por estado e por região (Ceasas)
WITH frutas (fruta, produto) AS (
    VALUES
    ('Abacate', 'ABACATE'), ('Abacaxi', 'ABACAXI'), ('Banana nanica', 'BANANA NANICA'),
    ('Banana prata', 'BANANA PRATA'), ('Coco verde', 'COCO VERDE'), ('Goiaba', 'GOIABA'),
    ('Laranja', 'LARANJA PERA'), ('Limão', 'LIMAO TAHITI'), ('Maçã', 'MACA'),
    ('Mamão', 'MAMAO FORMOSA'), ('Mamão papaia', 'MAMAO HAWAY'), ('Manga', 'MANGA'),
    ('Maracujá', 'MARACUJA AZEDO'), ('Melancia', 'MELANCIA'), ('Melão', 'MELAO AMARELO'),
    ('Morango', 'MORANGO'), ('Pera', 'PERA IMPORTADA'), ('Tangerina', 'TANGERINA'),
    ('Uva Itália', 'UVA ITALIA'), ('Uva Niágara', 'UVA NIAGARA'), ('Uva rubi', 'UVA RUBI')
),
limite AS (
    SELECT CASE WHEN DAY(MAX(data)) >= 25 THEN MAX(data) + 1
                ELSE DATE_TRUNC('month', MAX(data)) END AS fim
    FROM stg_preco_atacado
),
mensal AS (
    SELECT f.fruta, p.uf, p.ceasa, DATE_TRUNC('month', p.data)::DATE AS mes,
           AVG(CAST(p.preco AS DECIMAL(12, 4))) AS preco
    FROM stg_preco_atacado AS p
    JOIN frutas AS f ON f.produto = p.produto
    CROSS JOIN limite
    WHERE p.data < limite.fim
    GROUP BY ALL
),
comparado AS (
    -- cada mês comparado com a média dos 12 meses em volta, para não confundir época com inflação
    SELECT *,
           preco / AVG(preco) OVER em_volta AS indice,
           COUNT(*) OVER em_volta           AS meses_em_volta
    FROM mensal
    WINDOW em_volta AS (PARTITION BY fruta, ceasa ORDER BY mes
                        RANGE BETWEEN INTERVAL 5 MONTH PRECEDING AND INTERVAL 6 MONTH FOLLOWING)
),
com_regiao AS (
    SELECT *, CASE WHEN uf IN ('AC', 'AM', 'AP', 'PA', 'RO', 'RR', 'TO') THEN 'Norte'
                   WHEN uf IN ('AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE') THEN 'Nordeste'
                   WHEN uf IN ('DF', 'GO', 'MS', 'MT') THEN 'Centro-Oeste'
                   WHEN uf IN ('ES', 'MG', 'RJ', 'SP') THEN 'Sudeste'
                   ELSE 'Sul' END AS regiao
    FROM comparado
    WHERE meses_em_volta >= 10
)
SELECT 'estado' AS nivel, uf AS local, fruta, MONTH(mes) AS mes,
       ROUND(MEDIAN(indice), 2) AS indice, COUNT(DISTINCT YEAR(mes)) AS anos
FROM com_regiao GROUP BY ALL HAVING COUNT(DISTINCT YEAR(mes)) >= 3
UNION ALL
SELECT 'regiao', regiao, fruta, MONTH(mes),
       ROUND(MEDIAN(indice), 2), COUNT(DISTINCT YEAR(mes))
FROM com_regiao GROUP BY ALL HAVING COUNT(DISTINCT YEAR(mes)) >= 3
ORDER BY nivel, local, fruta, mes;