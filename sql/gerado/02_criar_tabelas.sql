USE siasus;
DROP TABLE IF EXISTS pars;
CREATE TABLE pars (
  `pa_coduni` VARCHAR(7),
  `pa_gestao` VARCHAR(6),
  `pa_condic` VARCHAR(2),
  `pa_ufmun` VARCHAR(6),
  `pa_regct` VARCHAR(4),
  `pa_incout` VARCHAR(4),
  `pa_incurg` VARCHAR(4),
  `pa_tpups` VARCHAR(2),
  `pa_tippre` VARCHAR(2),
  `pa_mn_ind` VARCHAR(1),
  `pa_cnpjcpf` VARCHAR(14),
  `pa_cnpjmnt` VARCHAR(14),
  `pa_cnpj_cc` VARCHAR(14),
  `pa_mvm` VARCHAR(6),
  `pa_cmp` VARCHAR(6),
  `pa_proc_id` VARCHAR(10),
  `pa_tpfin` VARCHAR(2),
  `pa_subfin` VARCHAR(4),
  `pa_nivcpl` VARCHAR(1),
  `pa_docorig` VARCHAR(1),
  `pa_autoriz` VARCHAR(13),
  `pa_cnsmed` VARCHAR(15),
  `pa_cbocod` VARCHAR(6),
  `pa_motsai` VARCHAR(2),
  `pa_obito` VARCHAR(1),
  `pa_encerr` VARCHAR(1),
  `pa_perman` VARCHAR(1),
  `pa_alta` VARCHAR(1),
  `pa_transf` VARCHAR(1),
  `pa_cidpri` VARCHAR(4),
  `pa_cidsec` VARCHAR(4),
  `pa_cidcas` VARCHAR(4),
  `pa_catend` VARCHAR(2),
  `pa_idade` VARCHAR(3),
  `idademin` VARCHAR(3),
  `idademax` VARCHAR(3),
  `pa_flidade` VARCHAR(1),
  `pa_sexo` VARCHAR(1),
  `pa_racacor` VARCHAR(2),
  `pa_munpcn` VARCHAR(6),
  `pa_qtdpro` BIGINT,
  `pa_qtdapr` BIGINT,
  `pa_valpro` DECIMAL(20,2),
  `pa_valapr` DECIMAL(20,2),
  `pa_ufdif` VARCHAR(1),
  `pa_mndif` VARCHAR(1),
  `pa_dif_val` DECIMAL(20,2),
  `nu_vpa_tot` DECIMAL(20,2),
  `nu_pa_tot` DECIMAL(20,2),
  `pa_indica` VARCHAR(1),
  `pa_codoco` VARCHAR(1),
  `pa_flqt` VARCHAR(1),
  `pa_fler` VARCHAR(1),
  `pa_etnia` VARCHAR(4),
  `pa_vl_cf` DECIMAL(20,2),
  `pa_vl_cl` DECIMAL(20,2),
  `pa_vl_inc` DECIMAL(20,2),
  `pa_srv_c` VARCHAR(6),
  `pa_ine` VARCHAR(10),
  `pa_nat_jur` VARCHAR(4),
  `pa_fntorc` VARCHAR(2),
  `pa_vl_crd` DECIMAL(20,2),
  arquivo VARCHAR(20)
);
DROP TABLE IF EXISTS cadgerrs;
CREATE TABLE cadgerrs (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
DROP TABLE IF EXISTS cid10;
CREATE TABLE cid10 (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
DROP TABLE IF EXISTS procedimento;
CREATE TABLE procedimento (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
DROP TABLE IF EXISTS cbo;
CREATE TABLE cbo (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
DROP TABLE IF EXISTS municipio;
CREATE TABLE municipio (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
DROP TABLE IF EXISTS rl;
CREATE TABLE rl (
  cod_municipio VARCHAR(20) NOT NULL PRIMARY KEY,
  cod_micro VARCHAR(255)
);
DROP TABLE IF EXISTS micro;
CREATE TABLE micro (
  codigo VARCHAR(20) NOT NULL PRIMARY KEY,
  nome VARCHAR(255)
);
