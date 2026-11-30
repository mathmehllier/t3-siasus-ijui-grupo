-- Consultas de demonstração (431020 = Ijuí)
USE siasus;

-- 1) Produção mensal em Ijuí
SELECT t.ano, t.mes, SUM(p.pa_qtdpro) AS produzidos, SUM(p.pa_qtdapr) AS aprovados,
       SUM(p.pa_valpro) AS valor_produzido, SUM(p.pa_valapr) AS valor_aprovado
FROM pars p JOIN dimtempo t ON t.competencia = p.pa_cmp
WHERE p.pa_ufmun = '431020'
GROUP BY t.ano, t.mes ORDER BY t.ano, t.mes;

-- 2) Dez estabelecimentos com maior produção
SELECT p.pa_coduni AS cnes, COALESCE(c.nome, 'Não cadastrado') AS estabelecimento,
       SUM(p.pa_qtdapr) AS aprovados
FROM pars p LEFT JOIN cadgerrs c ON c.codigo = p.pa_coduni
WHERE p.pa_ufmun = '431020'
GROUP BY p.pa_coduni, c.nome ORDER BY aprovados DESC LIMIT 10;

-- 3) Dez procedimentos mais realizados
SELECT p.pa_proc_id, x.nome AS procedimento, SUM(p.pa_qtdapr) AS aprovados
FROM pars p LEFT JOIN procedimento x ON x.codigo = p.pa_proc_id
WHERE p.pa_ufmun = '431020'
GROUP BY p.pa_proc_id, x.nome ORDER BY aprovados DESC LIMIT 10;

-- 4) Municípios de origem dos pacientes
SELECT p.pa_munpcn, m.nome AS municipio, SUM(p.pa_qtdapr) AS aprovados
FROM pars p LEFT JOIN municipio m ON m.codigo = p.pa_munpcn
WHERE p.pa_ufmun = '431020'
GROUP BY p.pa_munpcn, m.nome ORDER BY aprovados DESC LIMIT 10;

-- 5) Principais diagnósticos (CID)
SELECT p.pa_cidpri, d.nome AS diagnostico, SUM(p.pa_qtdapr) AS aprovados
FROM pars p LEFT JOIN cid10 d ON d.codigo = p.pa_cidpri
WHERE p.pa_ufmun = '431020' AND p.pa_cidpri <> '0000'
GROUP BY p.pa_cidpri, d.nome ORDER BY aprovados DESC LIMIT 10;
