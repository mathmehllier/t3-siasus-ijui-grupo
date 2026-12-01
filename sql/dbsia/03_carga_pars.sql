USE dbsia;
-- PARS: mesmas colunas do arquivo DATASUS (PARSaamm), copiadas do banco siasus.
DROP TABLE IF EXISTS pars;
CREATE TABLE pars LIKE siasus.pars;
INSERT INTO pars SELECT * FROM siasus.pars;
-- O LIKE já copia o índice idx_pars_ufmun (filtro de Ijuí) do siasus.
