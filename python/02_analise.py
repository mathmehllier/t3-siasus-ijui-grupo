"""Exploração, limpeza e análises (Pandas) da produção ambulatorial de Ijuí — banco dbsia.

Segue a Estratégia A do professor (Aula 14): os dados vêm de uma VIEW que já faz as junções
com as tabelas descritivas e filtra Ijuí. Usa a pa_ijui_analise (= pa_ijui + códigos da pars),
criada por sql/dbsia/07_view_pa_ijui_analise.sql. Período = mês de movimento (pa_mvm), como na view.

Saídas: saida/dbsia/tabelas/*.csv e saida/dbsia/exploracao.txt
Opção:  --remover-duplicados   (por padrão mantém, como no notebook: "sem exclusão automática")
"""
import re
import sys

import numpy as np
import pandas as pd

import config as cfg

NI = "Não informado"
SOMAS = ["pa_qtdpro", "pa_qtdapr", "pa_valpro", "pa_valapr"]
SUBGRUPOS = {
    "0101": "Promoção e prevenção", "0102": "Vigilância em saúde", "0201": "Coleta de material",
    "0202": "Exames laboratoriais", "0203": "Anatomia patológica", "0204": "Imagem: radiologia",
    "0205": "Imagem: ultrassonografia", "0206": "Imagem: tomografia", "0207": "Imagem: ressonância",
    "0208": "Medicina nuclear", "0209": "Endoscopia", "0210": "Radiologia intervencionista",
    "0211": "Diagnóstico em especialidades", "0214": "Testes rápidos",
    "0301": "Consultas e atendimentos", "0302": "Fisioterapia", "0303": "Tratamentos clínicos",
    "0304": "Oncologia", "0305": "Nefrologia", "0306": "Hemoterapia", "0307": "Odontologia",
    "0309": "Terapias especializadas",
}
GRUPOS = {"01": "Outras ações de prevenção", "02": "Outros diagnósticos", "03": "Outros tratamentos clínicos",
          "04": "Cirurgias", "05": "Transplantes", "06": "Medicamentos", "07": "Órteses e próteses",
          "08": "Ações complementares"}

relatorio = []


def log(titulo, conteudo=""):
    texto = f"\n=== {titulo} ===\n{conteudo}"
    print(texto)
    relatorio.append(texto)


def salvar(df, nome):
    df.to_csv(cfg.TABELAS / f"{nome}.csv", index=False, encoding="utf-8-sig")
    return df


def resumir(df, por):
    """Soma quantidades e valores por grupo e calcula diferenças."""
    r = df.groupby(por, dropna=False)[SOMAS].sum().reset_index()
    r["registros"] = df.groupby(por, dropna=False).size().values
    r["perc_aprovado"] = (100 * r.pa_qtdapr / r.pa_qtdpro.replace(0, np.nan)).round(2)
    r["diferenca_qtd"] = r.pa_qtdpro - r.pa_qtdapr
    r["diferenca_valor"] = (r.pa_valpro - r.pa_valapr).round(2)
    return r.sort_values("pa_qtdapr", ascending=False)


def nomear(descricao, codigo):
    """Usa a descrição da VIEW; sem cadastro, mostra o próprio código."""
    return descricao.fillna("Código " + codigo.astype(str)).where(codigo != NI, NI)


def criar_view(eng):
    """Garante a VIEW ampliada (CREATE OR REPLACE: pode rodar sempre)."""
    from sqlalchemy import text
    sql = (cfg.SQL / "dbsia" / "07_view_pa_ijui_analise.sql").read_text(encoding="utf-8")
    sql = re.sub(r"--[^\n]*", "", sql)
    with eng.begin() as con:
        for c in (x.strip() for x in sql.split(";")):
            if c.upper().startswith("CREATE"):
                con.execute(text(c))


def explorar(eng, df):
    total = pd.read_sql("SELECT COUNT(*) AS n FROM pars", eng).n[0]
    colunas = pd.read_sql("SELECT column_name AS coluna, data_type AS tipo FROM information_schema.columns "
                          f"WHERE table_schema='{cfg.DB_NAME}' AND table_name='pars' "
                          "ORDER BY ordinal_position", eng)
    log("Dimensões", f"Base completa ({cfg.DB_NAME}.pars): {total:,} linhas x {len(colunas)} colunas\n"
                     f"VIEW pa_ijui_analise (pa_ufmun={cfg.IJUI}): {len(df):,} linhas x {df.shape[1]} colunas")
    tipos = colunas.copy()
    num = {"int", "bigint", "decimal"}
    tipos["classe"] = ["numérica" if t in num else "categórica (código textual)"
                       for t in tipos.tipo]
    log("Tipos de variáveis", tipos.to_string(index=False))
    salvar(tipos, "00_tipos_variaveis")

    idade = pd.to_numeric(df.pa_idade, errors="coerce")
    base = df[SOMAS].astype(float).assign(idade=idade.where(idade.between(0, 120)))
    est = base.agg(["count", "mean", "median", "min", "max"]).T.round(2).reset_index()
    est.columns = ["variavel", "contagem", "media", "mediana", "minimo", "maximo"]
    log("Estatísticas descritivas", est.to_string(index=False))
    salvar(est, "00_estatisticas")

    for col in ("pa_sexo", "pa_docorig", "pa_racacor"):
        if col in df:
            f = df[col].fillna("(vazio)").value_counts().rename_axis(col).reset_index(name="registros")
            log(f"Frequência de {col}", f.to_string(index=False))
            salvar(f, f"00_freq_{col}")

    aus = df.isna().sum()
    aus = pd.DataFrame({"coluna": aus.index, "ausentes": aus.values,
                        "percentual": (100 * aus.values / len(df)).round(2)})
    aus = aus[aus.ausentes > 0].sort_values("ausentes", ascending=False)
    log("Valores ausentes", aus.to_string(index=False) if len(aus) else "Nenhum campo vazio")
    salvar(aus, "00_ausentes")


def invalidos(df):
    idade = pd.to_numeric(df.pa_idade, errors="coerce")
    sexo_ok = df.pa_sexo.isin(["M", "F"])
    sem_mun = df.pa_munpcn.isna() | df.pa_munpcn.isin(["000000", "999999"])
    regras = {
        "Sexo diferente de M/F": ~sexo_ok,
        "Idade fora de 0-120 (ex.: 999)": ~idade.between(0, 120),
        "Idade 0 sem sexo (não informada)": (idade == 0) & ~sexo_ok,
        "CID não informado (vazio/0000)": df.pa_cidpri.isna() | (df.pa_cidpri == "0000"),
        "CID inexistente na tabela cid": df.pa_cidpri.notna() & (df.pa_cidpri != "0000") & df.Diagnostico.isna(),
        "Procedimento sem descrição (procedimentos)": df.Procedimento.isna(),
        "Município do paciente não informado": sem_mun,
        "Município inexistente na tb_municip": ~sem_mun & df.MunicipioPaciente.isna(),
        "Aprovado maior que produzido (qtd)": df.pa_qtdapr > df.pa_qtdpro,
        "Quantidade ou valor negativo": (df[SOMAS] < 0).any(axis=1),
    }
    r = pd.DataFrame([(k, int(v.sum()), round(100 * v.mean(), 2)) for k, v in regras.items() if v is not None],
                     columns=["problema", "registros", "percentual"])
    log("Valores inválidos", r.to_string(index=False))
    salvar(r, "00_invalidos")


def limpar(df, remover_duplicados):
    antes = df[SOMAS].sum()
    n = len(df)
    dup = df.duplicated()
    dup_qtd, dup_val = df.loc[dup, "pa_qtdapr"].sum(), df.loc[dup, "pa_valapr"].sum()
    if remover_duplicados:
        df = df[~dup].copy()
    log("Duplicados", f"Linhas idênticas em todas as colunas: {int(dup.sum()):,} de {n:,} "
                      f"(qtd aprovada {dup_qtd:,.0f}; valor R$ {dup_val:,.2f}). "
                      f"{'Removidas.' if remover_duplicados else 'Mantidas.'}")
    salvar(pd.DataFrame({"linhas_antes": [n], "linhas_depois": [len(df)], "duplicadas": [int(dup.sum())],
                         "removidas": [remover_duplicados], "qtd_aprovada_antes": [antes.pa_qtdapr],
                         "qtd_duplicada": [dup_qtd], "valor_duplicado": [dup_val]}), "00_limpeza")

    # Nulos: linhas são mantidas (têm produção e valor); categorias viram "Não informado"
    df[SOMAS] = df[SOMAS].fillna(0)
    idade = pd.to_numeric(df.pa_idade, errors="coerce")
    valida = idade.between(0, 120) & ~((idade == 0) & ~df.pa_sexo.isin(["M", "F"]))
    df["idade"] = idade.where(valida)
    df["faixa_etaria"] = pd.cut(df.idade, [-1, 4, 11, 17, 29, 44, 59, 74, 200],
                                labels=["0-4", "5-11", "12-17", "18-29", "30-44", "45-59", "60-74", "75+"]
                                ).astype(object).fillna(NI)
    df["sexo"] = df.pa_sexo.map({"M": "Masculino", "F": "Feminino"}).fillna(NI)
    df["cid"] = df.pa_cidpri.where(df.pa_cidpri != "0000").fillna(NI)
    df["munpac"] = df.pa_munpcn.where(~df.pa_munpcn.isin(["000000", "999999"])).fillna(NI)
    for c in ("pa_proc_id", "pa_coduni", "pa_cbocod", "pa_tpups"):
        df[c] = df[c].fillna(NI)
    sub = df.pa_proc_id.str[:4].map(SUBGRUPOS)
    df["categoria"] = sub.fillna(df.pa_proc_id.str[:2].map(GRUPOS)).fillna(NI)
    return df


def main():
    cfg.TABELAS.mkdir(parents=True, exist_ok=True)
    eng = cfg.engine()
    criar_view(eng)
    print("Lendo a VIEW pa_ijui_analise (Ijuí) no MySQL...")
    df = pd.read_sql("SELECT * FROM pa_ijui_analise", eng)
    if df.empty:
        sys.exit("A VIEW pa_ijui_analise não retornou registros.")
    df[SOMAS] = df[SOMAS].astype(float)
    df = df.rename(columns={"Ano": "ano", "Mes": "mes", "Bimestre": "bimestre", "Trimestre": "trimestre"})

    explorar(eng, df)
    invalidos(df)
    df = limpar(df, "--remover-duplicados" in sys.argv)

    # Período: mês de movimento (pa_mvm), o mesmo da DIMTEMPO na VIEW do professor.
    # Registros com competência (pa_cmp) anterior são apresentações atrasadas: ficam no mês em que entraram.
    meses = sorted(df.pa_mvm.dropna().unique())
    atrasados = df[df.pa_cmp != df.pa_mvm]
    log("Período analisado", f"Meses de movimento (pa_mvm): {', '.join(meses)}\n"
        f"Registros com competência anterior ao movimento (apresentação atrasada), mantidos: "
        f"{len(atrasados):,} ({atrasados.pa_qtdapr.sum():,.0f} aprovados; R$ {atrasados.pa_valapr.sum():,.2f})")

    df["estabelecimento"] = nomear(df.Estabelecimento, df.pa_coduni)
    df["procedimento"] = nomear(df.Procedimento, df.pa_proc_id)

    # 1. Volume e perfil
    janelas = []
    for nome, k in (("Último mês", 1), ("Último bimestre", 2), ("Último trimestre", 3)):
        sel = meses[-k:]
        s = df[df.pa_mvm.isin(sel)][SOMAS].sum()
        janelas.append({"janela": nome, "meses_mvm": f"{sel[0]} a {sel[-1]}", "meses_disponiveis": len(sel),
                        "meses_pedidos": k, **s.to_dict()})
    log("1. Volume por janela", salvar(pd.DataFrame(janelas), "1_janelas").to_string(index=False))
    mensal = resumir(df, ["pa_mvm"]).sort_values("pa_mvm")
    mensal["variacao_perc"] = (mensal.pa_qtdapr.pct_change() * 100).round(2)
    mensal["gasto_medio"] = (mensal.pa_valapr / mensal.pa_qtdapr.replace(0, np.nan)).round(2)
    log("1. Evolução mensal", salvar(mensal, "1_evolucao_mensal").to_string(index=False))
    salvar(resumir(df, ["ano", "bimestre"]).sort_values(["ano", "bimestre"]), "1_por_bimestre_calendario")
    salvar(resumir(df, ["ano", "trimestre"]).sort_values(["ano", "trimestre"]), "1_por_trimestre_calendario")
    salvar(resumir(df, ["categoria"]), "1_categorias")
    salvar(resumir(df, ["pa_proc_id", "procedimento"]).head(20), "1_top_procedimentos")

    # 2. Estabelecimentos
    e = salvar(resumir(df, ["pa_coduni", "estabelecimento"]), "2_estabelecimentos")
    log("2. Ranking de estabelecimentos", e.head(10).to_string(index=False))

    # 3. Perfil demográfico e epidemiológico
    salvar(resumir(df, ["sexo"]), "3_sexo")
    salvar(resumir(df, ["faixa_etaria", "sexo"]), "3_faixa_sexo")
    com_cid = df[df.cid != NI].assign(diagnostico=lambda d: nomear(d.Diagnostico, d.cid))
    salvar(resumir(com_cid, ["cid", "diagnostico"]).head(20), "3_top_cid")
    salvar(pd.DataFrame({"registros_total": [len(df)], "registros_com_cid": [len(com_cid)],
                         "registros_com_sexo": [int((df.sexo != NI).sum())],
                         "registros_com_idade": [int(df.idade.notna().sum())]}), "3_cobertura")
    cronicos = np.select(
        [df.cid.str.match(r"I1[0-5]"), df.cid.str.match(r"E1[0-4]"), df.cid.str.match(r"C")],
        ["Hipertensão (I10-I15)", "Diabetes (E10-E14)", "Câncer (C00-C97)"], default="")
    df["grupo_cid"] = cronicos
    salvar(resumir(df[df.grupo_cid != ""], ["grupo_cid"]), "3_grupos_cid")

    # 4. Fluxos regionais
    df["origem"] = np.select([df.munpac == NI, df.munpac == cfg.IJUI], [NI, "Ijuí"], default="Outros municípios")
    o = salvar(resumir(df, ["origem"]), "4_origem")
    log("4. Origem dos pacientes", o.to_string(index=False))
    conhecidos = df[df.munpac != NI].assign(municipio=lambda d: nomear(d.MunicipioPaciente, d.munpac))
    salvar(resumir(conhecidos, ["munpac", "municipio"]), "4_municipios")
    reg = conhecidos.assign(microrregiao=conhecidos.MicrorregiaoPaciente.fillna(NI))
    salvar(resumir(reg, ["microrregiao"]), "4_microrregioes")

    # 5. Financeiro
    t = df[SOMAS].sum()
    fin = pd.DataFrame({"valor_produzido": [t.pa_valpro], "valor_aprovado": [t.pa_valapr],
                        "diferenca": [t.pa_valpro - t.pa_valapr], "qtd_aprovada": [t.pa_qtdapr],
                        "gasto_medio": [t.pa_valapr / t.pa_qtdapr if t.pa_qtdapr else 0]}).round(2)
    log("5. Financeiro", salvar(fin, "5_financeiro").to_string(index=False))
    salvar(resumir(df, ["categoria"]).sort_values("diferenca_valor", ascending=False), "5_diferenca_categoria")

    # 6. Áreas críticas
    p6 = df.pa_proc_id.str[:6]
    onco = df.assign(modalidade=np.select(
        [p6 == "030401", p6.isin([f"03040{i}" for i in range(2, 9)])],
        ["Radioterapia", "Quimioterapia"], default=""))
    onco = onco[onco.modalidade != ""]
    log("6. Oncologia", salvar(resumir(onco, ["modalidade"]), "6_oncologia").to_string(index=False)
        if len(onco) else "Sem quimio/radioterapia no recorte")
    if onco.empty:
        salvar(resumir(onco, ["modalidade"]), "6_oncologia")
    salvar(resumir(onco, ["pa_mvm", "modalidade"]).sort_values("pa_mvm"), "6_oncologia_mensal")

    # Categorias exclusivas, nesta ordem de prioridade (evita contar duas vezes)
    mental = df.assign(tipo=np.select(
        [df.pa_cbocod == "225133", df.pa_cbocod.str.startswith("2515"), p6 == "030108", df.cid.str.startswith("F")],
        ["Médico psiquiatra", "Psicólogo", "Atenção psicossocial (CAPS)", "Outros com CID F"], default=""))
    mental = mental[mental.tipo != ""]
    salvar(resumir(mental, ["tipo"]), "6_saude_mental")
    salvar(resumir(mental, ["pa_mvm", "tipo"]).sort_values("pa_mvm"), "6_saude_mental_mensal")

    ubs = df[df.pa_tpups.str.zfill(2).isin(["01", "02"])]
    salvar(resumir(ubs, ["pa_coduni", "estabelecimento"]), "6_ubs")
    salvar(resumir(ubs, ["categoria"]), "6_ubs_categorias")
    salvar(resumir(ubs, ["pa_mvm"]).sort_values("pa_mvm"), "6_ubs_mensal")
    cr = df[df.grupo_cid.str.startswith(("Hipertensão", "Diabetes"))]
    cr = cr.assign(local=np.where(cr.pa_coduni.isin(ubs.pa_coduni.unique()), "UBS/posto", "Outros serviços"))
    salvar(resumir(cr, ["grupo_cid", "local"]), "6_cronicos")

    (cfg.SAIDA / "exploracao.txt").write_text("\n".join(relatorio), encoding="utf-8")
    print(f"\nPronto. Tabelas em {cfg.TABELAS}")


if __name__ == "__main__":
    main()
