-- Dimensão de tempo (granularidade mensal), a partir das competências carregadas.
-- Se o professor forneceu o 04-gera-dimtempo-mysql.sql, apresentem o dele também.
USE siasus;
DROP TABLE IF EXISTS dimtempo;
CREATE TABLE dimtempo (
  competencia CHAR(6)    NOT NULL PRIMARY KEY,  -- AAAAMM
  data_ref    DATE       NOT NULL,
  ano         SMALLINT   NOT NULL,
  mes         TINYINT    NOT NULL,
  bimestre    TINYINT    NOT NULL,
  trimestre   TINYINT    NOT NULL,
  semestre    TINYINT    NOT NULL
);
INSERT INTO dimtempo
SELECT c,
       STR_TO_DATE(CONCAT(c, '01'), '%Y%m%d'),
       CAST(LEFT(c, 4) AS UNSIGNED),
       CAST(RIGHT(c, 2) AS UNSIGNED),
       CEIL(CAST(RIGHT(c, 2) AS UNSIGNED) / 2),
       CEIL(CAST(RIGHT(c, 2) AS UNSIGNED) / 3),
       CEIL(CAST(RIGHT(c, 2) AS UNSIGNED) / 6)
FROM (SELECT DISTINCT pa_cmp AS c FROM pars WHERE pa_cmp IS NOT NULL) t;
SELECT * FROM dimtempo ORDER BY competencia;
