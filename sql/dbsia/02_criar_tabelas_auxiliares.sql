USE dbsia;

DROP TABLE IF EXISTS cadgerrs;
CREATE TABLE cadgerrs (
  `cnes` VARCHAR(7),
  `cpf_cnpj` VARCHAR(14),
  `fantasia` VARCHAR(60),
  `raz_soci` VARCHAR(85),
  `rsoc_man` VARCHAR(60),
  `logradou` VARCHAR(40),
  `num_end` VARCHAR(10),
  `compleme` VARCHAR(20),
  `bairro` VARCHAR(20),
  `cod_cep` VARCHAR(8),
  `telefone` VARCHAR(13),
  `fax` VARCHAR(13),
  `email` VARCHAR(30),
  `regsaude` VARCHAR(4),
  `micr_reg` VARCHAR(6),
  `distrsan` VARCHAR(4),
  `distradm` VARCHAR(4),
  `codufmun` VARCHAR(6),
  `excluido` VARCHAR(1),
  `dataincl` DATE,
  `dataexcl` DATE,
  `natureza` VARCHAR(2),
  PRIMARY KEY (`cnes`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS procedimentos;
CREATE TABLE procedimentos (
  `ip_cod` VARCHAR(10),
  `ip_dscr` VARCHAR(150),
  PRIMARY KEY (`ip_cod`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS cbo;
CREATE TABLE cbo (
  `cbo` VARCHAR(6),
  `ds_cbo` VARCHAR(150),
  PRIMARY KEY (`cbo`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS cid;
CREATE TABLE cid (
  `cd_cod` VARCHAR(4),
  `opc` VARCHAR(1),
  `cat` VARCHAR(1),
  `subcat` VARCHAR(1),
  `cd_descr` VARCHAR(50),
  `restrsexo` VARCHAR(1),
  `campos_rad` VARCHAR(3),
  `estadio` VARCHAR(1),
  `repete_rad` VARCHAR(1),
  PRIMARY KEY (`cd_cod`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS tb_municip;
CREATE TABLE tb_municip (
  `co_municip` VARCHAR(6),
  `co_municdv` VARCHAR(7),
  `co_status` VARCHAR(7),
  `co_tipo` VARCHAR(7),
  `ds_nome` VARCHAR(48),
  `uf` VARCHAR(2),
  `macrorregi` VARCHAR(4),
  `ds_nomepad` VARCHAR(48),
  `ds_observ` VARCHAR(1),
  `co_regiao` VARCHAR(1),
  `co_uf` VARCHAR(2),
  `co_alter` VARCHAR(1),
  `co_alterdv` VARCHAR(1),
  `in_capital` VARCHAR(1),
  `in_amazleg` VARCHAR(1),
  `in_semiar` VARCHAR(1),
  `in_frontzn` VARCHAR(1),
  `dt_instal` VARCHAR(4),
  `dt_extin` VARCHAR(4),
  `co_sucess` VARCHAR(6),
  `nu_ordem` VARCHAR(1),
  `nu_ordmap` VARCHAR(1),
  `nu_latitud` VARCHAR(19),
  `nu_longit` VARCHAR(18),
  `nu_altitud` VARCHAR(4),
  `nu_area` VARCHAR(10),
  PRIMARY KEY (`co_municip`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS tb_micibge;
CREATE TABLE tb_micibge (
  `co_micibge` VARCHAR(5),
  `co_status` VARCHAR(1),
  `ds_nome` VARCHAR(41),
  `ds_nomepad` VARCHAR(41),
  `ds_abrev` VARCHAR(21),
  `nu_ordem` VARCHAR(1),
  PRIMARY KEY (`co_micibge`)
) ENGINE=InnoDB;

DROP TABLE IF EXISTS rl_municip_micibge;
CREATE TABLE rl_municip_micibge (
  `co_municip` VARCHAR(6),
  `co_micibge` VARCHAR(5),
  PRIMARY KEY (`co_municip`)
) ENGINE=InnoDB;
