-- Conferência do banco dbsia
USE dbsia;
SHOW FULL TABLES;

SELECT 'pars' AS tabela, COUNT(*) AS registros FROM pars
UNION ALL SELECT 'cadgerrs', COUNT(*) FROM cadgerrs
UNION ALL SELECT 'procedimentos', COUNT(*) FROM procedimentos
UNION ALL SELECT 'cbo', COUNT(*) FROM cbo
UNION ALL SELECT 'cid', COUNT(*) FROM cid
UNION ALL SELECT 'tb_municip', COUNT(*) FROM tb_municip
UNION ALL SELECT 'tb_micibge', COUNT(*) FROM tb_micibge
UNION ALL SELECT 'rl_municip_micibge', COUNT(*) FROM rl_municip_micibge
UNION ALL SELECT 'DIMTEMPO', COUNT(*) FROM DIMTEMPO
UNION ALL SELECT 'pa_ijui (view)', COUNT(*) FROM pa_ijui;

-- Registros de Ijuí por mês de movimento (pa_mvm) e de competência (pa_cmp)
SELECT pa_mvm, pa_cmp, COUNT(*) AS registros, SUM(pa_qtdapr) AS aprovados
FROM pars WHERE pa_ufmun = '431020'
GROUP BY pa_mvm, pa_cmp ORDER BY pa_mvm, pa_cmp;

-- Junções da VIEW sem correspondência (descrição nula)
SELECT SUM(Estabelecimento IS NULL) AS sem_estab,
       SUM(Procedimento IS NULL)    AS sem_proc,
       SUM(Ocupacao IS NULL)        AS sem_cbo,
       SUM(Diagnostico IS NULL)     AS sem_cid,
       SUM(MunicipioPaciente IS NULL) AS sem_mun_pac,
       SUM(Ano IS NULL)             AS sem_tempo
FROM pa_ijui;
