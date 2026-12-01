-- VIEW ampliada para a análise em Python (python/02_analise.py).
-- Mesmas junções da pa_ijui do professor + todas as colunas da pars (códigos
-- de procedimento, CBO, tipo de unidade etc.) + microrregião do paciente.
-- A pa_ijui original do professor não é alterada.
USE dbsia;

CREATE OR REPLACE VIEW pa_ijui_analise AS
SELECT
    -- Dimensão temporal (mês de movimento, como na pa_ijui)
    dt.ano       AS Ano,
    dt.mes       AS Mes,
    dt.bimestre  AS Bimestre,
    dt.trimestre AS Trimestre,
    dt.anobi     AS AnoBimestre,
    dt.anotri    AS AnoTrimestre,
    -- Descrições
    ca.fantasia      AS Estabelecimento,
    pro.ip_dscr      AS Procedimento,
    cb.ds_cbo        AS Ocupacao,
    cid.cd_descr     AS Diagnostico,
    mun_est.ds_nome  AS MunicipioEstabelecimento,
    mun_pac.ds_nome  AS MunicipioPaciente,
    mic.ds_nome      AS MicrorregiaoPaciente,
    -- Todas as colunas originais da PARS
    pa.*
FROM pars AS pa
LEFT JOIN cadgerrs AS ca            ON pa.pa_coduni = ca.cnes
LEFT JOIN procedimentos AS pro      ON pa.pa_proc_id = pro.ip_cod
LEFT JOIN cbo AS cb                 ON pa.pa_cbocod = cb.cbo
LEFT JOIN cid                       ON pa.pa_cidpri = cid.cd_cod
LEFT JOIN tb_municip AS mun_est     ON pa.pa_ufmun = mun_est.co_municip
LEFT JOIN tb_municip AS mun_pac     ON pa.pa_munpcn = mun_pac.co_municip
LEFT JOIN rl_municip_micibge AS rl  ON pa.pa_munpcn = rl.co_municip
LEFT JOIN tb_micibge AS mic         ON rl.co_micibge = mic.co_micibge
LEFT JOIN DIMTEMPO AS dt            ON pa.pa_mvm = dt.anomes
WHERE pa.pa_ufmun = '431020';

SELECT COUNT(*) FROM pa_ijui_analise;
