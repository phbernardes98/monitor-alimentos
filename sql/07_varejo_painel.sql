-- Preços de mercado: o que o consumidor paga
WITH mercado (alimento, grupo, icone, produto, tipo, unidade, fator) AS (
    VALUES
    ('Feijão-de-corda', 'Básicos', '🫘', 'FEIJAO', 'CAUPI', 'pacote de 1 kg', 1),
    ('Farinha d''água', 'Básicos', '🥣', 'FARINHA DE MANDIOCA', 'D''ÁGUA AMARELA', 'pacote de 1 kg', 1),
    ('Farinha de mandioca amarela', 'Básicos', '🥣', 'FARINHA DE MANDIOCA', 'SECA AMARELA', 'pacote de 1 kg', 1),
    ('Lombo de porco', 'Carnes, ovos e leite', '🥓', 'CARNE SUINA', 'LOMBO', '1 kg', 1),
    ('Abobrinha', 'Legumes e verduras', '🥒', 'ABOBRINHA', 'ITALIANA', '1 kg', 1),
    ('Abobrinha brasileira', 'Legumes e verduras', '🥒', 'ABOBRINHA', 'MENINA BRASILEIRA', '1 kg', 1),
    ('Abóbora jacarezinho', 'Legumes e verduras', '🎃', 'ABOBORA', 'JACAREZINHO', '1 kg', 1),
    ('Abóbora de leite', 'Legumes e verduras', '🎃', 'ABOBORA', 'LEITE', '1 kg', 1),
    ('Beterraba', 'Legumes e verduras', '🥗', 'BETERRABA', 'NÃO INFORMADO', '1 kg', 1),
    ('Chuchu', 'Legumes e verduras', '🥒', 'CHUCHU', 'NÃO INFORMADO', '1 kg', 1),
    ('Abacaxi imperial', 'Frutas', '🍍', 'ABACAXI', 'IMPERIAL', '1 kg', 1),
    ('Polpa de açaí', 'Frutas', '🫐', 'POLPA DE ACAI', 'NÃO INFORMADO', '1 kg', 1),
    ('Uva roxa', 'Frutas', '🍇', 'UVA', 'ROXA', '1 kg', 1),
    ('Óleo de soja', 'Básicos', '🛢️', 'OLEO DE SOJA', 'REFINADO', 'garrafa de 900 ml', 0.9),
    ('Açúcar refinado', 'Básicos', '🍬', 'ACUCAR', 'REFINADO', 'pacote de 1 kg', 1),
    ('Farinha de mandioca torrada', 'Básicos', '🥣', 'FARINHA DE MANDIOCA', 'TORRADA BRANCA', 'pacote de 1 kg', 1),
    ('Fubá', 'Básicos', '🌽', 'FUBA DE MILHO', 'COMUM AMARELO', 'pacote de 1 kg', 1),
    ('Biscoito cream cracker', 'Básicos', '🍪', 'BISCOITO', 'CREAM CRACKER', 'pacote de 350 g', 0.35),
    ('Biscoito maisena', 'Básicos', '🍪', 'BISCOITO', 'MAISENA', 'pacote de 350 g', 0.35),
    ('Margarina', 'Básicos', '🧈', 'MARGARINA', 'NÃO INFORMADO', 'pote de 500 g', 0.5),
    ('Refrigerante de cola', 'Básicos', '🥤', 'REFRIGERANTE', 'TIPO COLA', 'garrafa de 2 litros', 2),
    ('Acém', 'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'ACÉM', '1 kg', 1),
    ('Carne seca', 'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'JERKED BEEF', '1 kg', 1),
    ('Coxa e sobrecoxa', 'Carnes, ovos e leite', '🍗', 'CARNE DE FRANGO', 'COXA E SOBRECOXA', '1 kg', 1),
    ('Bisteca de porco', 'Carnes, ovos e leite', '🥓', 'CARNE SUINA', 'BISTECA', '1 kg', 1),
    ('Costela de porco', 'Carnes, ovos e leite', '🥓', 'CARNE SUINA', 'COSTELA', '1 kg', 1),
    ('Linguiça toscana', 'Carnes, ovos e leite', '🌭', 'CARNE SUINA', 'LINGÜIÇA TOSCANA', '1 kg', 1),
    ('Tambaqui', 'Carnes, ovos e leite', '🐟', 'TAMBAQUI', 'INTEIRO OU POSTA', '1 kg', 1),
    ('Filé de tilápia', 'Carnes, ovos e leite', '🐟', 'TILAPIA', 'FILÉ', '1 kg', 1),
    ('Queijo mussarela', 'Carnes, ovos e leite', '🧀', 'QUEIJO', 'MUSSARELA FATIADO', '100 gramas', 0.1),
    ('Leite em pó', 'Carnes, ovos e leite', '🥛', 'LEITE DE VACA', 'EM PÓ INTEGRAL', 'pacote de 400 g', 0.4),
    ('Pimentão', 'Legumes e verduras', '🫑', 'PIMENTAO', 'VERDE', '1 kg', 1),
    ('Coentro', 'Legumes e verduras', '🌿', 'COENTRO', 'NÃO INFORMADO', '100 gramas', 0.1),
    ('Mandioca descascada', 'Legumes e verduras', '🍠', 'RAIZ DE MANDIOCA', 'DESCASCADA A VÁCUO', '1 kg', 1),
    ('Arroz', 'Básicos', '🍚', 'ARROZ', 'LONGO FINO TIPO 1 BE', 'pacote de 5 kg', 5),
    ('Feijão carioca', 'Básicos', '🫘', 'FEIJAO', 'COMUM CORES TIPO 1', 'pacote de 1 kg', 1),
    ('Feijão preto', 'Básicos', '🫘', 'FEIJAO', 'COMUM PRETO TIPO 1', 'pacote de 1 kg', 1),
    ('Açúcar', 'Básicos', '🍬', 'ACUCAR', 'CRISTAL', 'pacote de 1 kg', 1),
    ('Café', 'Básicos', '☕️', 'CAFE', 'MOÍDO E TORRADO', 'pacote de 500 g', 0.5),
    ('Macarrão', 'Básicos', '🍝', 'MACARRAO', 'ESPAGUETE SÊMOLA', 'pacote de 500 g', 0.5),
    ('Farinha de trigo', 'Básicos', '🌾', 'FARINHA DE TRIGO', 'NÃO INFORMADO', 'pacote de 1 kg', 1),
    ('Farinha de mandioca', 'Básicos', '🥣', 'FARINHA DE MANDIOCA', 'CRUA BRANCA', 'pacote de 1 kg', 1),
    ('Flocão de milho', 'Básicos', '🌽', 'FLOCOS DE MILHO', 'FLOCÃO', 'pacote de 500 g', 0.5),
    ('Sal', 'Básicos', '🧂', 'SAL', 'NÃO INFORMADO', 'pacote de 1 kg', 1),
    ('Pão francês', 'Básicos', '🥖', 'PAO', 'FRANCÊS', '10 pãezinhos', 0.5),
    ('Leite', 'Carnes, ovos e leite', '🥛', 'LEITE DE VACA', 'LONGA VIDA INTEGRAL', 'caixa de 1 litro', 1),
    ('Ovos', 'Carnes, ovos e leite', '🥚', 'OVOS DE GALINHA', 'GRANDE BRANCO', 'dúzia', 12),
    ('Frango inteiro', 'Carnes, ovos e leite', '🍗', 'CARNE DE FRANGO', 'INTEIRO DE GRANJA', '1 kg', 1),
    ('Peito de frango', 'Carnes, ovos e leite', '🍗', 'CARNE DE FRANGO', 'FILÉ DE PEITO', '1 kg', 1),
    ('Costela bovina', 'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'COSTELA', '1 kg', 1),
    ('Coxão mole', 'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'COXÃO MOLE S/OSSO', '1 kg', 1),
    ('Contrafilé', 'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'CONTRAFILÉ S/OSSO', '1 kg', 1),
    ('Tomate', 'Legumes e verduras', '🍅', 'TOMATE', 'NÃO INFORMADO', '1 kg', 1),
    ('Batata', 'Legumes e verduras', '🥔', 'BATATA', 'NÃO INFORMADO', '1 kg', 1),
    ('Cebola', 'Legumes e verduras', '🧅', 'CEBOLA', 'AMARELA', '1 kg', 1),
    ('Cenoura', 'Legumes e verduras', '🥕', 'CENOURA', 'NÃO INFORMADO', '1 kg', 1),
    ('Alho', 'Legumes e verduras', '🧄', 'ALHO', 'NÃO INFORMADO', '100 gramas', 0.1),
    ('Abóbora', 'Legumes e verduras', '🎃', 'ABOBORA', 'CABOTIÁ', '1 kg', 1),
    ('Mandioca', 'Legumes e verduras', '🍠', 'RAIZ DE MANDIOCA', 'IN NATURA', '1 kg', 1),
    ('Repolho', 'Legumes e verduras', '🥬', 'REPOLHO', 'VERDE', '1 kg', 1),
    ('Couve', 'Legumes e verduras', '🥬', 'COUVE', 'MANTEIGA', '1 kg', 1),
    ('Banana prata', 'Frutas', '🍌', 'BANANA', 'PRATA', '1 kg', 1),
    ('Banana nanica', 'Frutas', '🍌', 'BANANA', 'NANICA', '1 kg', 1),
    ('Laranja', 'Frutas', '🍊', 'LARANJA', 'PERA', '1 kg', 1),
    ('Melancia', 'Frutas', '🍉', 'MELANCIA', 'NÃO INFORMADO', '1 kg', 1),
    ('Abacaxi', 'Frutas', '🍍', 'ABACAXI', 'PÉROLA', '1 kg', 1),
    ('Manga', 'Frutas', '🥭', 'MANGA', 'NÃO INFORMADO', '1 kg', 1),
    ('Mamão', 'Frutas', '🍈', 'MAMAO', 'FORMOSA', '1 kg', 1),
    ('Maçã', 'Frutas', '🍎', 'MACA', 'NÃO INFORMADO', '1 kg', 1)
),
-- Preços da Ceasa: onde feiras e mercados compram
ceasa (alimento, grupo, icone, produto, unidade, fator) AS (
    VALUES
    ('Abacate', 'Frutas', '🥑', 'ABACATE', '1 kg', 1),
    ('Abacaxi', 'Frutas', '🍍', 'ABACAXI', '1 abacaxi', 1),
    ('Abóbora', 'Legumes e verduras', '🎃', 'ABOBORA', '1 kg', 1),
    ('Abobrinha', 'Legumes e verduras', '🥒', 'ABOBRINHA', '1 kg', 1),
    ('Alface', 'Legumes e verduras', '🥬', 'ALFACE', '1 pé', 1.0 / 12),
    ('Alho', 'Legumes e verduras', '🧄', 'ALHO', '100 gramas', 0.1),
    ('Banana nanica', 'Frutas', '🍌', 'BANANA NANICA', '1 kg', 1),
    ('Banana prata', 'Frutas', '🍌', 'BANANA PRATA', '1 kg', 1),
    ('Batata', 'Legumes e verduras', '🥔', 'BATATA', '1 kg', 1),
    ('Batata-doce', 'Legumes e verduras', '🍠', 'BATATA DOCE', '1 kg', 1),
    ('Berinjela', 'Legumes e verduras', '🍆', 'BERINJELA', '1 kg', 1),
    ('Beterraba', 'Legumes e verduras', '🥗', 'BETERRABA', '1 kg', 1),
    ('Brócolis', 'Legumes e verduras', '🥦', 'BROCOLO', '1 kg', 1),
    ('Cará', 'Legumes e verduras', '🍠', 'CARA', '1 kg', 1),
    ('Cebola', 'Legumes e verduras', '🧅', 'CEBOLA', '1 kg', 1),
    ('Cenoura', 'Legumes e verduras', '🥕', 'CENOURA', '1 kg', 1),
    ('Chuchu', 'Legumes e verduras', '🥒', 'CHUCHU', '1 kg', 1),
    ('Coco verde', 'Frutas', '🥥', 'COCO VERDE', '1 coco', 1),
    ('Couve', 'Legumes e verduras', '🥬', 'COUVE', '1 kg', 1),
    ('Couve-flor', 'Legumes e verduras', '🥦', 'COUVE-FLOR', '1 unidade', 1),
    ('Goiaba', 'Frutas', '🍈', 'GOIABA', '1 kg', 1),
    ('Inhame', 'Legumes e verduras', '🍠', 'INHAME', '1 kg', 1),
    ('Jiló', 'Legumes e verduras', '🥗', 'JILO', '1 kg', 1),
    ('Laranja', 'Frutas', '🍊', 'LARANJA PERA', '1 kg', 1),
    ('Limão', 'Frutas', '🍋', 'LIMAO TAHITI', '1 kg', 1),
    ('Maçã', 'Frutas', '🍎', 'MACA', '1 kg', 1),
    ('Mamão', 'Frutas', '🍈', 'MAMAO FORMOSA', '1 kg', 1),
    ('Mamão papaia', 'Frutas', '🍈', 'MAMAO HAWAY', '1 kg', 1),
    ('Mandioca', 'Legumes e verduras', '🍠', 'MANDIOCA', '1 kg', 1),
    ('Mandioquinha', 'Legumes e verduras', '🥕', 'MANDIOQUINHA', '1 kg', 1),
    ('Manga', 'Frutas', '🥭', 'MANGA', '1 kg', 1),
    ('Maracujá', 'Frutas', '🍈', 'MARACUJA AZEDO', '1 kg', 1),
    ('Melancia', 'Frutas', '🍉', 'MELANCIA', '1 kg', 1),
    ('Melão', 'Frutas', '🍈', 'MELAO AMARELO', '1 kg', 1),
    ('Milho verde', 'Legumes e verduras', '🌽', 'MILHO VERDE', '1 kg', 1),
    ('Morango', 'Frutas', '🍓', 'MORANGO', 'bandeja de 250 g', 0.25),
    ('Ovos', 'Carnes, ovos e leite', '🥚', 'OVOS', 'dúzia', 1),
    ('Pepino', 'Legumes e verduras', '🥒', 'PEPINO', '1 kg', 1),
    ('Pera', 'Frutas', '🍐', 'PERA IMPORTADA', '1 kg', 1),
    ('Pimentão', 'Legumes e verduras', '🫑', 'PIMENTAO VERDE', '1 kg', 1),
    ('Quiabo', 'Legumes e verduras', '🥗', 'QUIABO', '1 kg', 1),
    ('Repolho', 'Legumes e verduras', '🥬', 'REPOLHO', '1 kg', 1),
    ('Tangerina', 'Frutas', '🍊', 'TANGERINA', '1 kg', 1),
    ('Tomate', 'Legumes e verduras', '🍅', 'TOMATE', '1 kg', 1),
    ('Uva Itália', 'Frutas', '🍇', 'UVA ITALIA', '1 kg', 1),
    ('Uva Niágara', 'Frutas', '🍇', 'UVA NIAGARA', '1 kg', 1),
    ('Uva rubi', 'Frutas', '🍇', 'UVA RUBI', '1 kg', 1),
    ('Vagem', 'Legumes e verduras', '🫘', 'VAGEM', '1 kg', 1)
),
-- O último mês só entra se já estiver quase completo
limite AS (
    SELECT CASE WHEN DAY(MAX(data)) >= 25 THEN MAX(data) + 1
                ELSE DATE_TRUNC('month', MAX(data)) END AS fim
    FROM stg_preco_atacado
),
ceasa_mes AS (
    SELECT DATE_TRUNC('month', data)::DATE AS mes, uf, ceasa, produto, AVG(CAST(preco AS DECIMAL(12, 4))) AS preco
    FROM stg_preco_atacado, limite
    WHERE data < fim AND data >= fim - INTERVAL 13 MONTH
    GROUP BY ALL
)
SELECT 'mercado' AS origem, m.alimento, m.grupo, m.icone, m.unidade, v.uf, v.mes,
       ROUND(v.preco_kg * m.fator, 2) AS preco
FROM mercado AS m
JOIN stg_preco_varejo AS v ON v.produto = m.produto AND v.tipo = m.tipo
-- há um registro de leite em pó a mais de R$ 100 o kg, fora do padrão dos outros estados
WHERE NOT (m.alimento = 'Leite em pó' AND v.preco_kg > 80)
UNION ALL
SELECT 'ceasa', c.alimento, c.grupo, c.icone, c.unidade, p.uf, p.mes,
       ROUND(MEDIAN(p.preco) * c.fator, 2)
FROM ceasa AS c
JOIN ceasa_mes AS p ON p.produto = c.produto
GROUP BY c.alimento, c.grupo, c.icone, c.unidade, c.fator, p.uf, p.mes
ORDER BY origem, grupo, alimento, uf, mes;