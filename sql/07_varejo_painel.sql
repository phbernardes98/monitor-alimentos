WITH alimentos (alimento, grupo, icone, produto, tipo, unidade, fator) AS (
    VALUES
    ('Arroz',              'Básicos',          '🍚', 'ARROZ', 'LONGO FINO TIPO 1 BE', 'pacote de 5 kg', 5),
    ('Feijão carioca',     'Básicos',          '🫘', 'FEIJAO', 'COMUM CORES TIPO 1', 'pacote de 1 kg', 1),
    ('Feijão preto',       'Básicos',          '🫘', 'FEIJAO', 'COMUM PRETO TIPO 1', 'pacote de 1 kg', 1),
    ('Açúcar',             'Básicos',          '🍬', 'ACUCAR', 'CRISTAL', 'pacote de 1 kg', 1),
    ('Café',               'Básicos',          '☕', 'CAFE', 'MOÍDO E TORRADO', 'pacote de 500 g', 0.5),
    ('Macarrão',           'Básicos',          '🍝', 'MACARRAO', 'ESPAGUETE SÊMOLA', 'pacote de 500 g', 0.5),
    ('Farinha de trigo',   'Básicos',          '🌾', 'FARINHA DE TRIGO', 'NÃO INFORMADO', 'pacote de 1 kg', 1),
    ('Farinha de mandioca','Básicos',          '🥣', 'FARINHA DE MANDIOCA', 'CRUA BRANCA', 'pacote de 1 kg', 1),
    ('Flocão de milho',    'Básicos',          '🌽', 'FLOCOS DE MILHO', 'FLOCÃO', 'pacote de 500 g', 0.5),
    ('Sal',                'Básicos',          '🧂', 'SAL', 'NÃO INFORMADO', 'pacote de 1 kg', 1),
    ('Pão francês',        'Básicos',          '🥖', 'PAO', 'FRANCÊS', '10 pãezinhos', 0.5),
    ('Leite',              'Carnes, ovos e leite', '🥛', 'LEITE DE VACA', 'LONGA VIDA INTEGRAL', 'caixa de 1 litro', 1),
    ('Ovos',               'Carnes, ovos e leite', '🥚', 'OVOS DE GALINHA', 'GRANDE BRANCO', 'dúzia', 12),
    ('Frango inteiro',     'Carnes, ovos e leite', '🍗', 'CARNE DE FRANGO', 'INTEIRO DE GRANJA', '1 kg', 1),
    ('Peito de frango',    'Carnes, ovos e leite', '🍗', 'CARNE DE FRANGO', 'FILÉ DE PEITO', '1 kg', 1),
    ('Costela bovina',     'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'COSTELA', '1 kg', 1),
    ('Coxão mole',         'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'COXÃO MOLE S/OSSO', '1 kg', 1),
    ('Contrafilé',         'Carnes, ovos e leite', '🥩', 'CARNE BOVINA', 'CONTRAFILÉ S/OSSO', '1 kg', 1),
    ('Tomate',             'Legumes e verduras', '🍅', 'TOMATE', 'NÃO INFORMADO', '1 kg', 1),
    ('Batata',             'Legumes e verduras', '🥔', 'BATATA', 'NÃO INFORMADO', '1 kg', 1),
    ('Cebola',             'Legumes e verduras', '🧅', 'CEBOLA', 'AMARELA', '1 kg', 1),
    ('Cenoura',            'Legumes e verduras', '🥕', 'CENOURA', 'NÃO INFORMADO', '1 kg', 1),
    ('Alho',               'Legumes e verduras', '🧄', 'ALHO', 'NÃO INFORMADO', '100 gramas', 0.1),
    ('Abóbora',            'Legumes e verduras', '🎃', 'ABOBORA', 'CABOTIÁ', '1 kg', 1),
    ('Mandioca',           'Legumes e verduras', '🍠', 'RAIZ DE MANDIOCA', 'IN NATURA', '1 kg', 1),
    ('Repolho',            'Legumes e verduras', '🥬', 'REPOLHO', 'VERDE', '1 kg', 1),
    ('Couve',              'Legumes e verduras', '🥬', 'COUVE', 'MANTEIGA', '1 kg', 1),
    ('Banana prata',       'Frutas',           '🍌', 'BANANA', 'PRATA', '1 kg', 1),
    ('Banana nanica',      'Frutas',           '🍌', 'BANANA', 'NANICA', '1 kg', 1),
    ('Laranja',            'Frutas',           '🍊', 'LARANJA', 'PERA', '1 kg', 1),
    ('Melancia',           'Frutas',           '🍉', 'MELANCIA', 'NÃO INFORMADO', '1 kg', 1),
    ('Abacaxi',            'Frutas',           '🍍', 'ABACAXI', 'PÉROLA', '1 kg', 1),
    ('Manga',              'Frutas',           '🥭', 'MANGA', 'NÃO INFORMADO', '1 kg', 1),
    ('Mamão',              'Frutas',           '🍈', 'MAMAO', 'FORMOSA', '1 kg', 1),
    ('Maçã',               'Frutas',           '🍎', 'MACA', 'NÃO INFORMADO', '1 kg', 1)
)
SELECT a.alimento, a.grupo, a.icone, a.unidade, v.uf, v.mes,
       ROUND(v.preco_kg * a.fator, 2) AS preco
FROM alimentos AS a
JOIN stg_preco_varejo AS v ON v.produto = a.produto AND v.tipo = a.tipo
ORDER BY a.grupo, a.alimento, v.uf, v.mes;