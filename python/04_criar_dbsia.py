"""Monta o banco "dbsia" no padrão do professor (Aulas 13 e 14 do Classroom).

- Tabelas auxiliares com os NOMES ORIGINAIS dos arquivos/colunas do DATASUS, como na view.sql:
    cadgerrs (CADGERRS.dbf), procedimentos (TB_SIGTAW.dbf), cbo (CBO.dbf), cid (S_CID.DBF),
    tb_municip (tb_municip.dbf), tb_micibge + rl_municip_micibge (microrregião IBGE).
- pars: copiada do banco antigo "siasus" (bem mais rápido que recarregar os CSVs).
  Se o "siasus" não existir, carrega dos CSVs em dados/csv/ (LOAD DATA, demora).
- DIMTEMPO: script original do professor (sql/dbsia/04-gera-dimtempo-mysql.sql).
- VIEW pa_ijui: view.sql do professor (sql/dbsia/05_view_pa_ijui.sql).

O banco "siasus" NÃO é alterado.

Uso:
  python python/04_criar_dbsia.py            # gera os .sql e cria o banco
  python python/04_criar_dbsia.py --so-gerar # só gera os .sql (para rodar no DBeaver)
  python python/04_criar_dbsia.py --continuar     # retoma depois da cópia da pars
  python python/04_criar_dbsia.py --so-auxiliares # recarrega só as tabelas auxiliares
"""
import argparse
import csv
import importlib.util
import re
import sys
import time

import config as cfg

DBSIA = cfg.SQL / "dbsia"
CSV_DBSIA = cfg.CSV / "dbsia"

# tabela no MySQL: (arquivo DBF relativo a dados/brutos, chave primária)
AUXILIARES = {
    "cadgerrs": ("tab_sia/DBF/CADGERRS.dbf", "cnes"),
    "procedimentos": ("tab_sia/DBF/TB_SIGTAW.dbf", "ip_cod"),
    "cbo": ("tab_sia/DBF/CBO.dbf", "cbo"),
    "cid": ("tab_sia/DBF/S_CID.DBF", "cd_cod"),
    "tb_municip": ("base/tb_municip.dbf", "co_municip"),
    "tb_micibge": ("base/tb_micibge.dbf", "co_micibge", "cp850"),  # acentos em cp850 (DOS)
    "rl_municip_micibge": ("base/rl_municip_micibge.dbf", "co_municip"),
}

# Leitor de DBF já usado no projeto
_spec = importlib.util.spec_from_file_location("prep", cfg.RAIZ / "python" / "01_preparar_dados.py")
prep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prep)


def tipo_mysql(tipo, tam, dec):
    if tipo == "D":
        return "DATE"
    if tipo == "N":
        return f"DECIMAL({tam},{dec})" if dec else ("INT" if tam < 10 else "BIGINT")
    return f"VARCHAR({max(tam, 1)})"


def valor(tipo, v):
    if v == "":
        return r"\N"
    if tipo == "D":
        return f"{v[:4]}-{v[4:6]}-{v[6:8]}" if re.fullmatch(r"\d{8}", v) else r"\N"
    return v


def gerar_auxiliares():
    """Converte os DBFs em CSV (colunas originais) e devolve (DDL, carga)."""
    CSV_DBSIA.mkdir(parents=True, exist_ok=True)
    ddl, carga = ["USE dbsia;"], ["USE dbsia;"]
    for tabela, (rel, chave, *enc) in AUXILIARES.items():
        caminho = cfg.BRUTOS / rel
        campos, linhas = prep.ler_dbf(caminho, encoding=enc[0] if enc else "latin-1")
        nomes = [c[0].lower() for c in campos]
        destino = CSV_DBSIA / f"{tabela}.csv"
        vistos, repetidas, n = set(), 0, 0
        with open(destino, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(nomes)
            for r in linhas:
                k = r[nomes.index(chave)]
                if k in vistos:
                    repetidas += 1
                    continue
                vistos.add(k)
                w.writerow([valor(c[1], v) for c, v in zip(campos, r)])
                n += 1
        print(f"  {tabela:20s} {n:>7} linhas  ({rel}; {repetidas} chaves repetidas ignoradas)")
        # Obs.: S_CID.DBF tem 14 códigos em minúsculo ("j450"...) = "CID NÃO IDENTIFICADO".
        # A chave do MySQL não diferencia maiúsc./minúsc.: ficam os maiúsculos (14.691 linhas).
        cols = ",\n".join(f"  `{nm}` {tipo_mysql(c[1], c[2], c[3])}" for nm, c in zip(nomes, campos))
        ddl.append(f"DROP TABLE IF EXISTS {tabela};\nCREATE TABLE {tabela} (\n{cols},\n"
                   f"  PRIMARY KEY (`{chave}`)\n) ENGINE=InnoDB;")
        carga.append(  # caminho relativo à pasta do projeto (rodar o cliente MySQL a partir dela)
            f"LOAD DATA LOCAL INFILE '{destino.relative_to(cfg.RAIZ).as_posix()}'\n"
            f"INTO TABLE {tabela} CHARACTER SET utf8mb4\n"
            "FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"' ESCAPED BY '\\\\'\n"
            "LINES TERMINATED BY '\\n' IGNORE 1 LINES;")
    return "\n\n".join(ddl) + "\n", "\n\n".join(carga) + "\n"


def gerar_pars():
    """Cópia da PARS do banco siasus (mesmas 62 colunas originais + 'arquivo')."""
    return """USE dbsia;
-- PARS: mesmas colunas do arquivo DATASUS (PARSaamm), copiadas do banco siasus.
DROP TABLE IF EXISTS pars;
CREATE TABLE pars LIKE siasus.pars;
INSERT INTO pars SELECT * FROM siasus.pars;
-- O LIKE já copia o índice idx_pars_ufmun (filtro de Ijuí) do siasus.
"""


INDICE_MVM = """USE dbsia;
-- Índice para a junção da VIEW com DIMTEMPO (pa_mvm = anomes)
CREATE INDEX idx_pars_mvm ON pars (pa_mvm);
"""


def gerar_pars_csv():
    """Alternativa se o banco siasus não existir: recarrega dos CSVs (usa sql/gerado)."""
    base = (cfg.SQL / "gerado" / "02_criar_tabelas.sql").read_text(encoding="utf-8")
    ddl = re.search(r"DROP TABLE IF EXISTS pars;.*?\);", base, re.S).group(0)
    carga = (cfg.SQL / "gerado" / "03_carga.sql").read_text(encoding="utf-8")
    loads = [b for b in re.split(r"(?=LOAD DATA)", carga) if "INTO TABLE pars" in b]
    loads = [b.replace(cfg.RAIZ.as_posix() + "/", "") for b in loads]  # caminhos relativos
    return ("USE dbsia;\n" + ddl + "\n\n" + "".join(loads).strip() + "\n\n"
            "CREATE INDEX idx_pars_ufmun ON pars (pa_ufmun);\n")


def comandos(sql):
    sql = re.sub(r"--[^\n]*", "", sql)
    return [c.strip() for c in sql.split(";") if c.strip()]


def executar(arquivos):
    import os
    import pymysql
    os.chdir(cfg.RAIZ)  # os LOAD DATA usam caminhos relativos à pasta do projeto
    con = pymysql.connect(host=cfg.DB_HOST, port=cfg.DB_PORT, user=cfg.DB_USER, password=cfg.senha(),
                          local_infile=True, autocommit=True, charset="utf8mb4",
                          read_timeout=None, write_timeout=None)
    with con.cursor() as cur:
        try:
            cur.execute("SET GLOBAL local_infile = 1")
        except pymysql.MySQLError as e:
            print("Aviso: não consegui ativar local_infile:", e)
        cur.execute("SHOW DATABASES LIKE 'siasus'")
        tem_siasus = cur.fetchone() is not None
        if tem_siasus:
            cur.execute("SELECT COUNT(*) FROM information_schema.tables "
                        "WHERE table_schema='siasus' AND table_name='pars'")
            tem_siasus = cur.fetchone()[0] == 1
        for arq in arquivos:
            if arq.name == "03_carga_pars.sql" and not tem_siasus:
                arq = DBSIA / "03_carga_pars_csv.sql"
                print("Banco siasus não encontrado: carregando a PARS dos CSVs (demora).")
            print(f"\n>> {arq.name}")
            for c in comandos(arq.read_text(encoding="utf-8")):
                t = time.time()
                cur.execute(c)
                linhas = cur.fetchall() if cur.description else None
                resumo = c.splitlines()[0][:70]
                print(f"   {time.time() - t:7.1f}s  {resumo}")
                if linhas and len(linhas) <= 40:
                    for l in linhas:
                        print("          ", l)
    con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so-gerar", action="store_true")
    ap.add_argument("--continuar", action="store_true",
                    help="pula banco/auxiliares/pars (já carregados) e segue do índice pa_mvm")
    ap.add_argument("--so-auxiliares", action="store_true",
                    help="recria só as tabelas auxiliares (rápido; não mexe na pars)")
    args = ap.parse_args()

    DBSIA.mkdir(parents=True, exist_ok=True)
    print("Convertendo tabelas auxiliares (DBF -> CSV com colunas originais):")
    ddl, carga = gerar_auxiliares()
    (DBSIA / "02_criar_tabelas_auxiliares.sql").write_text(ddl, encoding="utf-8")
    (DBSIA / "03_carga_auxiliares.sql").write_text(carga, encoding="utf-8")
    (DBSIA / "03_carga_pars.sql").write_text(gerar_pars(), encoding="utf-8")
    (DBSIA / "03_carga_pars_csv.sql").write_text(gerar_pars_csv(), encoding="utf-8")
    (DBSIA / "03b_indice_pa_mvm.sql").write_text(INDICE_MVM, encoding="utf-8")
    print(f"Scripts gerados em {DBSIA}")
    if args.so_gerar:
        return

    etapas = ["01_criar_banco.sql", "02_criar_tabelas_auxiliares.sql", "03_carga_auxiliares.sql",
              "03_carga_pars.sql", "03b_indice_pa_mvm.sql", "04-gera-dimtempo-mysql.sql",
              "05_view_pa_ijui.sql", "07_view_pa_ijui_analise.sql", "06_validacao.sql"]
    if args.continuar:
        etapas = etapas[etapas.index("03b_indice_pa_mvm.sql"):]
    if args.so_auxiliares:
        etapas = ["02_criar_tabelas_auxiliares.sql", "03_carga_auxiliares.sql", "06_validacao.sql"]
    executar([DBSIA / n for n in etapas])
    print("\nBanco dbsia pronto.")


if __name__ == "__main__":
    sys.exit(main())
