SELECT localidade, variacao_mensal_pct
FROM fato_ipca_alimentos
WHERE produto = 'Tomate'
  AND mes = (SELECT MAX(mes) FROM fato_ipca_alimentos)
ORDER BY variacao_mensal_pct DESC;