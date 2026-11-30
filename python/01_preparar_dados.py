"""Converte .dbc/.dbf do DATASUS em CSV, gera os scripts SQL e (opcional) carrega no MySQL.

Uso:
  python python/01_preparar_dados.py              # só converte e gera sql/gerado/
  python python/01_preparar_dados.py --carregar   # converte e carrega no MySQL
"""
import argparse
import csv
import re
import sys

import config as cfg

# tabela: (padrões de nome de arquivo, colunas candidatas p/ 1º campo, p/ 2º campo, nomes no MySQL)
AUXILIARES = {
    "cadgerrs": (["cadgerrs"], ["CNES", "CO_CNES"],
                 ["FANTASIA", "NO_FANTASIA", "NOME", "RAZ_SOCI", "DS_NOME"], ("codigo", "nome")),
    "cid10": (["s_cid", "cid10"], ["CD_COD", "CID10", "CO_CID", "CODIGO"],
              ["CD_DESCR", "DESCR", "NO_CID", "DS_CID", "DESCRICAO", "DS_NOME"], ("codigo", "nome")),
    "procedimento": (["tb_sigtap", "tb_sigtaw", "s_proced", "procedimento"],
                     ["CHAVE", "IP_COD", "CO_PROCEDIMENTO", "PA_ID", "CODIGO"],
                     ["DS_REGRA", "IP_DSCR", "NO_PROCEDIMENTO", "PA_DC", "DESCRICAO", "DS_NOME"], ("codigo", "nome")),
    "cbo": (["cbo", "s_cbo", "tb_cbo"], ["CBO", "CO_CBO", "CD_CBO", "CODIGO", "CHAVE"],
            ["DS_CBO", "NO_CBO", "DESCRICAO", "DS_REGRA", "DS_NOME", "NOME"], ("codigo", "nome")),
    "municipio": (["tb_municip", "municip", "cadmun"], ["CO_MUNICIP", "MUNCOD", "CODMUNIC", "CODIGO"],
                  ["DS_NOME", "MUNNOME", "NOMEMUNIC", "NOME"], ("codigo", "nome")),
    "rl": (["rl_municip_micibge", "rl_municip_micro", "rl"], ["CO_MUNICIP", "CODMUNIC", "MUNCOD"],
           ["CO_MICIBGE", "CO_MICRO", "MICROCOD"], ("cod_municipio", "cod_micro")),
    "micro": (["tb_micibge", "tb_micro", "micro"], ["CO_MICIBGE", "CO_MICRO", "MICROCOD", "CODIGO"],
              ["DS_NOME", "MICRONOME", "NOME"], ("codigo", "nome")),
}


def campos_dbf(f):
    """Lê o cabeçalho de um DBF: (nº de registros, tam. cabeçalho, tam. registro, campos)."""
    cab = f.read(32)
    n = int.from_bytes(cab[4:8], "little")
    tam_cab = int.from_bytes(cab[8:10], "little")
    tam_reg = int.from_bytes(cab[10:12], "little")
    campos, pos = [], 1  # byte 0 = marca de registro apagado
    while True:
        d = f.read(32)
        if not d or d[0] == 0x0D:
            break
        nome = d[:11].split(b"\0")[0].decode("ascii").strip()
        tipo, tam, dec = chr(d[11]), d[16], d[17]
        campos.append((nome, tipo, tam, dec, pos))
        pos += tam
    return n, tam_cab, tam_reg, campos


def ler_dbf(caminho, encoding="latin-1"):
    """Retorna (campos, gerador de linhas em texto). Rápido o bastante para a PARS."""
    with open(caminho, "rb") as f:
        n, tam_cab, tam_reg, campos = campos_dbf(f)

    def linhas():
        cortes = [(p, p + t) for _, _, t, _, p in campos]
        with open(caminho, "rb") as f:
            f.seek(tam_cab)
            lidos = 0
            while lidos < n:
                bloco = f.read(tam_reg * min(20000, n - lidos))
                if len(bloco) < tam_reg:
                    raise ValueError(f"{caminho.name}: arquivo truncado ({lidos} de {n} registros)")
                for i in range(0, len(bloco) - tam_reg + 1, tam_reg):
                    lidos += 1
                    if bloco[i:i + 1] == b"*":
                        continue
                    r = bloco[i:i + tam_reg]
                    yield [r[a:b].decode(encoding).strip(" \0") for a, b in cortes]

    return campos, linhas()


def ler_cnv(caminho):
    """Tabela de conversão do TabWin (.cnv): descrição nas colunas 10-59, códigos depois."""
    saida = []
    for linha in caminho.read_text(encoding="latin-1").splitlines()[1:]:
        if linha.startswith(";") or len(linha) < 60:
            continue
        nome = linha[9:59].strip()
        for cod in linha[59:].split(","):
            cod = cod.strip()
            if cod and "-" not in cod:
                saida.append([cod, nome])
    return [("CODIGO",), ("NOME",)], saida


def achar_arquivo(padroes):
    arquivos = [p for p in cfg.BRUTOS.rglob("*") if p.suffix.lower() in (".dbf", ".cnv")]
    for padrao in padroes:
        exatos = [p for p in arquivos if p.stem.lower() == padrao]
        if padrao == "rl":
            candidatos = exatos
        else:
            candidatos = exatos or sorted(p for p in arquivos if p.stem.lower().startswith(padrao))
        if candidatos:
            return sorted(candidatos, key=lambda p: p.suffix.lower() != ".dbf")[0]
    return None


def tipo_sql(tipo, tam, dec):
    if tipo in "NF":
        if dec:
            return f"DECIMAL({max(tam, dec + 1)},{dec})"
        return "BIGINT" if tam > 9 else "INT"
    return f"VARCHAR({max(tam, 1)})"


def carga_sql(arquivo_csv, tabela, colunas, extra=""):
    variaveis = ", ".join(f"@v{i}" for i in range(len(colunas)))
    atrib = ",\n  ".join(f"`{c}` = NULLIF(@v{i}, '')" for i, c in enumerate(colunas))
    return (f"LOAD DATA LOCAL INFILE '{arquivo_csv.resolve().as_posix()}'\n"
            f"INTO TABLE {tabela} CHARACTER SET utf8mb4\n"
            "FIELDS TERMINATED BY ',' ENCLOSED BY '\"' ESCAPED BY ''\n"
            "LINES TERMINATED BY '\\n' IGNORE 1 LINES\n"
            f"({variaveis})\nSET {atrib}{extra};\n")


def escrever_csv(destino, cabecalho, linhas):
    total = 0
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cabecalho)
        for linha in linhas:
            w.writerow(linha)
            total += 1
    return total


def preparar_pars(args):
    for dbc in sorted(cfg.BRUTOS.rglob("*")):
        if dbc.suffix.lower() != ".dbc" or not re.match(r"(?i)pars\d{4}", dbc.stem):
            continue
        if not any(p.stem.lower() == dbc.stem.lower() and p.suffix.lower() == ".dbf"
                   for p in cfg.BRUTOS.rglob("*")):
            import datasus_dbc  # alternativa ao TabWin
            print(f"Descompactando {dbc.name}...")
            datasus_dbc.decompress(str(dbc), str(dbc.with_suffix(".dbf")))

    dbfs = sorted(p for p in cfg.BRUTOS.rglob("*")
                  if p.suffix.lower() == ".dbf" and re.match(r"(?i)pars\d{4}", p.stem))
    if not dbfs:
        sys.exit(f"Nenhum arquivo PARSaamm.dbf/.dbc encontrado em {cfg.BRUTOS}")

    esquema, cargas = {}, []
    for dbf in dbfs:
        campos, linhas = ler_dbf(dbf)
        nomes = [c[0].lower() for c in campos]
        for nome, tipo, tam, dec, _ in campos:
            atual = esquema.get(nome.lower())
            if atual is None or tam > atual[1]:
                esquema[nome.lower()] = (tipo, tam, dec)
        if args.somente_municipio:
            i = nomes.index("pa_ufmun")
            linhas = (x for x in linhas if x[i] == args.somente_municipio)
        destino = cfg.CSV / f"{dbf.stem.upper()}.csv"
        print(f"Convertendo {dbf.name}...", flush=True)
        total = escrever_csv(destino, nomes, linhas)
        print(f"  {total:,} registros -> {destino.name}")
        cargas.append(carga_sql(destino, "pars", nomes, f",\n  arquivo = '{dbf.stem.upper()}'"))

    colunas = [f"  `{n}` {tipo_sql(*t)}" for n, t in esquema.items()] + ["  arquivo VARCHAR(20)"]
    ddl = "DROP TABLE IF EXISTS pars;\nCREATE TABLE pars (\n" + ",\n".join(colunas) + "\n);\n"
    indices = ("CREATE INDEX ix_pars_ufmun ON pars (pa_ufmun, pa_cmp);\n")
    return ddl, cargas, indices


def preparar_auxiliares():
    ddls, cargas, faltando = [], [], []
    for tabela, (padroes, c1, c2, finais) in AUXILIARES.items():
        ddls.append(f"DROP TABLE IF EXISTS {tabela};\nCREATE TABLE {tabela} (\n"
                    f"  {finais[0]} VARCHAR(20) NOT NULL PRIMARY KEY,\n  {finais[1]} VARCHAR(255)\n);\n")
        origem = achar_arquivo(padroes)
        if origem is None:
            faltando.append(tabela)
            continue
        if origem.suffix.lower() == ".cnv":
            campos, linhas = ler_cnv(origem)
        else:
            campos, linhas = ler_dbf(origem)
        nomes = [c[0].upper() for c in campos]
        i = next((nomes.index(c) for c in c1 if c in nomes), None)
        j = next((nomes.index(c) for c in c2 if c in nomes), None)
        if i is None or j is None:
            sys.exit(f"{origem.name}: não reconheci as colunas {nomes}.\n"
                     f"Adicione os nomes certos em AUXILIARES['{tabela}'] neste script.")
        dados = {}
        for x in linhas:
            chave = x[i].replace(".", "").strip()
            if tabela == "cadgerrs":
                chave = chave.zfill(7)
            elif tabela in ("municipio", "rl"):
                chave = chave[:6]
            if chave:
                dados.setdefault(chave, x[j])
        destino = cfg.CSV / f"{tabela}.csv"
        total = escrever_csv(destino, finais, dados.items())
        print(f"{tabela}: {total:,} registros (de {origem.name}, colunas {nomes[i]}/{nomes[j]})")
        cargas.append(carga_sql(destino, tabela, list(finais)))
    if faltando:
        print(f"\nATENÇÃO: sem arquivo para {', '.join(faltando)} (tabelas ficarão VAZIAS).")
    return ddls, cargas


def comandos(texto):
    sem_comentarios = "\n".join(re.sub(r"\s*--\s.*$", "", l) for l in texto.splitlines())
    return [c.strip() for c in re.split(r";\s*(?:\n|$)", sem_comentarios) if c.strip()]


def carregar(scripts):
    import pymysql
    con = pymysql.connect(host=cfg.DB_HOST, port=cfg.DB_PORT, user=cfg.DB_USER, password=cfg.senha(),
                          local_infile=True, autocommit=True, charset="utf8mb4")
    with con, con.cursor() as cur:
        try:
            cur.execute("SET GLOBAL local_infile = 1")
        except pymysql.MySQLError as e:
            print("Aviso: não consegui ativar local_infile:", e)
        for script in scripts:
            print(f"Executando {script.name}...", flush=True)
            for comando in comandos(script.read_text(encoding="utf-8")):
                cur.execute(comando)
                if comando.upper().startswith("LOAD DATA"):
                    print(f"  {cur.rowcount:,} registros carregados")
                    cur.execute("SHOW COUNT(*) WARNINGS")
                    avisos = cur.fetchone()[0]
                    if avisos:
                        print(f"  {avisos} avisos na carga (conferir)")
        cur.execute("SELECT COUNT(*) FROM pars")
        print(f"\nTotal na tabela pars: {cur.fetchone()[0]:,}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--carregar", action="store_true", help="executa os scripts no MySQL")
    ap.add_argument("--somente-municipio", metavar="COD",
                    help="emergência: carrega só os atendimentos feitos no município (ex.: 431020)")
    args = ap.parse_args()
    gerado = cfg.SQL / "gerado"
    cfg.CSV.mkdir(parents=True, exist_ok=True)
    gerado.mkdir(parents=True, exist_ok=True)

    ddl_pars, cargas_pars, indices = preparar_pars(args)
    ddl_aux, cargas_aux = preparar_auxiliares()

    s2 = gerado / "02_criar_tabelas.sql"
    s3 = gerado / "03_carga.sql"
    s2.write_text("USE siasus;\n" + ddl_pars + "".join(ddl_aux), encoding="utf-8")
    s3.write_text("USE siasus;\n" + "".join(cargas_aux + cargas_pars) + indices, encoding="utf-8")
    print(f"\nScripts gerados em {gerado}")
    if args.carregar:
        carregar([cfg.SQL / "01_criar_banco.sql", s2, s3, cfg.SQL / "04_dim_tempo.sql"])


if __name__ == "__main__":
    main()
