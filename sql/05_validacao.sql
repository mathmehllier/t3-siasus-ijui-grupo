-- Validação da carga
USE siasus;
SHOW TABLES;
DESCRIBE pars;

-- Quantidade de registros por tabela
SELECT 'pars' AS tabela, COUNT(*) AS registros FROM pars
UNION ALL SELECT 'cadgerrs', COUNT(*) FROM cadgerrs
UNION ALL SELECT 'cid10', COUNT(*) FROM cid10
UNION ALL SELECT 'procedimento', COUNT(*) FROM procedimento
UNION ALL SELECT 'cbo', COUNT(*) FROM cbo
UNION ALL SELECT 'municipio', COUNT(*) FROM municipio
UNION ALL SELECT 'rl', COUNT(*) FROM rl
UNION ALL SELECT 'micro', COUNT(*) FROM micro;

-- Por arquivo (comparar com a contagem impressa na conversão / TabWin)
SELECT arquivo, COUNT(*) AS registros FROM pars GROUP BY arquivo ORDER BY arquivo;

-- Possíveis erros de conversão
SELECT SUM(pa_coduni IS NULL) AS sem_cnes,
       SUM(pa_proc_id IS NULL) AS sem_procedimento,
       SUM(pa_cmp IS NULL OR pa_cmp NOT REGEXP '^20[0-9]{4}$') AS competencia_invalida,
       SUM(pa_qtdapr < 0 OR pa_valapr < 0) AS valores_negativos
FROM pars;

-- Integridade: códigos da PARS sem correspondência nas tabelas auxiliares
SELECT 'estabelecimento' AS relacao, COUNT(DISTINCT p.pa_coduni) AS codigos_sem_cadastro
FROM pars p LEFT JOIN cadgerrs a ON a.codigo = p.pa_coduni WHERE a.codigo IS NULL
UNION ALL SELECT 'procedimento', COUNT(DISTINCT p.pa_proc_id)
FROM pars p LEFT JOIN procedimento a ON a.codigo = p.pa_proc_id WHERE a.codigo IS NULL
UNION ALL SELECT 'cid', COUNT(DISTINCT p.pa_cidpri)
FROM pars p LEFT JOIN cid10 a ON a.codigo = p.pa_cidpri WHERE a.codigo IS NULL AND p.pa_cidpri <> '0000';
