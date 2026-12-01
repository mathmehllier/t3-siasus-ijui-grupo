USE dbsia;
-- Índice para a junção da VIEW com DIMTEMPO (pa_mvm = anomes)
CREATE INDEX idx_pars_mvm ON pars (pa_mvm);
