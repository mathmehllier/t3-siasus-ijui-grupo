"""Gráficos (Matplotlib), interpretação dos resultados e slides da apresentação.

Lê saida/tabelas/*.csv. Gera saida/graficos/*.png, saida/resultados.md e saida/apresentacao.pptx
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter
from pptx import Presentation
from pptx.util import Inches, Pt

import config as cfg

AZUL, LARANJA = "#2a6fbb", "#e8833a"
paginas = []  # (título, imagem, interpretação)


def ler(nome):
    caminho = cfg.TABELAS / f"{nome}.csv"
    if not caminho.exists():
        return pd.DataFrame()
    codigos = {c: str for c in ("pa_mvm", "pa_proc_id", "pa_coduni", "munpac", "cid")}
    return pd.read_csv(caminho, dtype=codigos, encoding="utf-8-sig")


def br(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def reais(v):
    return "R$ " + br(v, 2)


def pct(a, b):
    return br(100 * a / b, 1) + "%" if b else "—"


def mes(c):
    return f"{c[4:]}/{c[:4]}"


def curto(s, n=45):
    s = str(s)
    return s if len(s) <= n else s[:n - 1] + "…"


def figura(nome, titulo, texto, desenhar, eixo_valor="x"):
    fig, ax = plt.subplots(figsize=(11, 5.4))
    desenhar(ax)
    ax.set_title(titulo, fontsize=14, loc="left")
    eixo = ax.xaxis if eixo_valor == "x" else ax.yaxis
    eixo.set_major_formatter(FuncFormatter(lambda v, _: br(v)))
    ax.grid(axis=eixo_valor, alpha=.3)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    destino = cfg.GRAFICOS / f"{nome}.png"
    fig.savefig(destino, dpi=160)
    plt.close(fig)
    paginas.append((titulo, destino, texto))


def barras(df, rotulo, valor, nome, titulo, texto, rotulo_eixo="Quantidade aprovada", n=10):
    d = df.sort_values(valor, ascending=False).head(n).iloc[::-1]
    if d.empty or d[valor].abs().sum() == 0:
        print(f"(sem dados para: {titulo})")
        return

    def desenhar(ax):
        ax.barh([curto(x) for x in d[rotulo]], d[valor], color=AZUL)
        ax.set_xlabel(rotulo_eixo)
    figura(nome, titulo, texto, desenhar)


def comparar(df, rotulo, a, b, nome, titulo, texto, eixo):
    if df.empty or df[[a, b]].sum().sum() == 0:
        print(f"(sem dados para: {titulo})")
        return
    d = df.head(8)

    def desenhar(ax):
        x = range(len(d))
        ax.bar([i - .2 for i in x], d[a], .4, label="Produzido", color=LARANJA)
        ax.bar([i + .2 for i in x], d[b], .4, label="Aprovado", color=AZUL)
        ax.set_xticks(list(x), [curto(v, 22) for v in d[rotulo]], rotation=20, ha="right")
        ax.set_ylabel(eixo)
        ax.legend()
    figura(nome, titulo, texto, desenhar, "y")


def linha(df, valor, nome, titulo, texto, eixo):
    if df.empty:
        return

    def desenhar(ax):
        ax.plot([mes(c) for c in df.pa_mvm], df[valor], marker="o", color=AZUL, linewidth=2)
        ax.set_ylabel(eixo)
        ax.set_ylim(bottom=0, top=df[valor].max() * 1.15 or 1)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    figura(nome, titulo, texto, desenhar, "y")


def main():
    cfg.GRAFICOS.mkdir(parents=True, exist_ok=True)

    m = ler("1_evolucao_mensal")
    j = ler("1_janelas")
    pico, vale = m.loc[m.pa_qtdapr.idxmax()], m.loc[m.pa_qtdapr.idxmin()]
    partes = [f"{r.janela} ({mes(r.meses_mvm[:6])} a {mes(r.meses_mvm[-6:])}): "
              f"{br(r.pa_qtdapr)} procedimentos aprovados." +
              (" Há menos meses carregados que o pedido." if r.meses_disponiveis < r.meses_pedidos else "")
              for r in j.itertuples()]
    linha(m, "pa_qtdapr", "01_evolucao", "Evolução mensal dos procedimentos aprovados em Ijuí",
          partes + [f"Pico em {mes(pico.pa_mvm)} ({br(pico.pa_qtdapr)}) e menor volume em "
                    f"{mes(vale.pa_mvm)} ({br(vale.pa_qtdapr)})."], "Quantidade aprovada")

    c = ler("1_categorias")
    total = c.pa_qtdapr.sum()
    barras(c, "categoria", "pa_qtdapr", "02_categorias", "Distribuição por tipo de procedimento",
           [f"{r.categoria}: {br(r.pa_qtdapr)} ({pct(r.pa_qtdapr, total)})." for r in c.head(3).itertuples()])
    t = ler("1_top_procedimentos")
    barras(t, "procedimento", "pa_qtdapr", "03_procedimentos", "10 procedimentos mais realizados",
           [f"O mais frequente é {t.procedimento.iloc[0]} ({pct(t.pa_qtdapr.iloc[0], total)} do total)."])

    e = ler("2_estabelecimentos")
    barras(e, "estabelecimento", "pa_qtdapr", "04_estabelecimentos", "Ranking de produção por estabelecimento",
           [f"{r.estabelecimento}: {br(r.pa_qtdapr)} ({pct(r.pa_qtdapr, total)})." for r in e.head(3).itertuples()])
    comparar(e, "estabelecimento", "pa_qtdpro", "pa_qtdapr", "05_aprovado_produzido",
             "Produzido x aprovado: 8 maiores estabelecimentos",
             [f"No total, {pct(e.pa_qtdapr.sum(), e.pa_qtdpro.sum())} da quantidade produzida foi aprovada.",
              f"Maior diferença: {e.loc[e.diferenca_qtd.idxmax(), 'estabelecimento']} "
              f"({br(e.diferenca_qtd.max())} procedimentos)."], "Quantidade")

    fx = ler("3_faixa_sexo")
    cob = ler("3_cobertura").iloc[0]
    ordem = ["0-4", "5-11", "12-17", "18-29", "30-44", "45-59", "60-74", "75+", "Não informado"]
    piv = fx.pivot_table(index="faixa_etaria", columns="sexo", values="pa_qtdapr", aggfunc="sum",
                         fill_value=0).reindex(ordem).dropna(how="all")
    sx = fx.groupby("sexo").pa_qtdapr.sum()
    maior = piv.drop(index="Não informado", errors="ignore").sum(axis=1)

    def demog(ax):
        cores = {"Feminino": LARANJA, "Masculino": AZUL, "Não informado": "#999999"}
        piv.plot(kind="bar", stacked=True, ax=ax, color=cores, rot=0)
        ax.set_xlabel("Faixa etária")
        ax.set_ylabel("Quantidade aprovada")
    texto = [f"{s}: {pct(v, sx.sum())} da quantidade aprovada." for s, v in sx.items()]
    if len(maior):
        texto.append(f"Faixa com mais procedimentos (entre as informadas): {maior.idxmax()} anos.")
    texto.append(f"{pct(cob.registros_com_sexo, cob.registros_total)} dos registros informam sexo "
                 "(a produção consolidada não identifica o paciente).")
    figura("06_demografia", "Perfil por faixa etária e sexo", texto, demog, "y")

    cid = ler("3_top_cid")
    if len(cid):
        cid["rotulo"] = cid.diagnostico.str.replace(r"\s+", " ", regex=True)  # cd_descr já traz o código
        barras(cid, "rotulo", "pa_qtdapr", "07_cid", "Principais diagnósticos (CID-10) informados",
               [f"Mais frequente: {cid.rotulo.iloc[0]}.",
                f"Apenas {pct(cob.registros_com_cid, cob.registros_total)} dos registros têm CID: "
                "o ranking não representa todos os atendimentos."])
    g = ler("3_grupos_cid")
    if len(g):
        barras(g, "grupo_cid", "pa_qtdapr", "08_cronicos_cancer", "Hipertensão, diabetes e câncer",
               [f"{r.grupo_cid}: {br(r.pa_qtdapr)} procedimentos." for r in g.itertuples()])

    o = ler("4_origem")
    ot = dict(zip(o.origem, o.pa_qtdapr))
    fora, local = ot.get("Outros municípios", 0), ot.get("Ijuí", 0)
    barras(o, "origem", "pa_qtdapr", "09_origem", "Residência dos pacientes atendidos em Ijuí",
           [f"Com origem conhecida, {pct(fora, fora + local)} dos procedimentos são de moradores de outros "
            f"municípios ({br(fora)}).", f"Sem município informado: {br(ot.get('Não informado', 0))}."])
    mu = ler("4_municipios")
    ext = mu[mu.munpac != cfg.IJUI]
    if len(ext):
        barras(ext, "municipio", "pa_qtdapr", "10_municipios", "Principais municípios de origem (exceto Ijuí)",
               [f"{r.municipio}: {br(r.pa_qtdapr)} procedimentos." for r in ext.head(3).itertuples()])

    f = ler("5_financeiro").iloc[0]
    comparar(m.assign(rotulo=m.pa_mvm.map(mes)).tail(8), "rotulo", "pa_valpro", "pa_valapr", "11_financeiro",
             "Valores produzidos x aprovados por mês",
             [f"Produzido: {reais(f.valor_produzido)}. Aprovado: {reais(f.valor_aprovado)}.",
              f"Diferença: {reais(f.diferenca)} ({pct(f.diferenca, f.valor_produzido)} do produzido)."], "R$")
    linha(m, "gasto_medio", "12_gasto_medio", "Gasto médio por procedimento aprovado",
          [f"Média do período: {reais(f.gasto_medio)}.",
           f"De {reais(m.gasto_medio.iloc[0])} ({mes(m.pa_mvm.iloc[0])}) para "
           f"{reais(m.gasto_medio.iloc[-1])} ({mes(m.pa_mvm.iloc[-1])})."], "R$")

    on = ler("6_oncologia")
    if len(on):
        comparar(on, "modalidade", "pa_qtdpro", "pa_qtdapr", "13_oncologia",
                 "Oncologia: quimioterapia e radioterapia",
                 [f"{r.modalidade}: {br(r.pa_qtdpro)} produzidos, {br(r.pa_qtdapr)} aprovados; "
                  f"valor aprovado {reais(r.pa_valapr)}." for r in on.itertuples()], "Quantidade")
    sm = ler("6_saude_mental")
    if len(sm):
        barras(sm, "tipo", "pa_qtdapr", "14_saude_mental", "Saúde mental",
               [f"{r.tipo}: {br(r.pa_qtdapr)}." for r in sm.itertuples()])
    u = ler("6_ubs")
    if len(u):
        barras(u, "estabelecimento", "pa_qtdapr", "15_ubs", "Atenção básica: produção das UBS/postos",
               [f"UBS/postos somam {br(u.pa_qtdapr.sum())} procedimentos ({pct(u.pa_qtdapr.sum(), total)}).",
                "Atenção: grande parte da atenção básica é registrada no SISAB/e-SUS, fora do SIASUS."])
    cr = ler("6_cronicos")
    if len(cr):
        cr["rotulo"] = cr.grupo_cid + " - " + cr.local
        barras(cr, "rotulo", "pa_qtdapr", "16_acompanhamento", "Doenças crônicas por local de atendimento",
               [f"{r.rotulo}: {br(r.pa_qtdapr)}." for r in cr.itertuples()])

    # Relatório em Markdown
    md = ["# Resultados e interpretação\n"]
    for titulo, img, texto in paginas:
        md.append(f"## {titulo}\n\n![{titulo}](graficos/{img.name})\n\n" + "\n".join(f"- {x}" for x in texto) + "\n")
    (cfg.SAIDA / "resultados.md").write_text("\n".join(md), encoding="utf-8")
    slides()
    print(f"{len(paginas)} gráficos gerados. Veja {cfg.SAIDA}")


def slides():
    p = Presentation()
    p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)

    def caixa(s, x, y, w, h, linhas, tam):
        tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        tf.word_wrap = True
        for i, texto in enumerate(linhas):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.text, par.font.size = texto, Pt(tam)

    def novo(titulo, linhas=None):
        s = p.slides.add_slide(p.slide_layouts[6])
        caixa(s, .6, .3, 12, .8, [titulo], 30)
        if linhas:
            caixa(s, .8, 1.5, 11.7, 5.5, ["• " + x for x in linhas], 20)
        return s

    m = ler("1_evolucao_mensal")
    lim = ler("00_limpeza").iloc[0]
    inv = ler("00_invalidos")
    periodo = f"{mes(m.pa_mvm.iloc[0])} a {mes(m.pa_mvm.iloc[-1])}"
    novo("Análise do SIASUS para a Gestão de Saúde de Ijuí/RS",
         ["Trabalho T3 — UNIJUÍ", "Grupo: Matheus Oliveira, Pedro, Erik e Eduardo", f"Período analisado: {periodo}"])
    novo("Problema e solução", [
        "Como transformar dados do SIASUS em informação para a gestão municipal?",
        "DATASUS (.dbc) → TabWin (.dbf) → CSV → MySQL (dbsia) → VIEW pa_ijui → Pandas → gráficos",
        "Tabelas: pars, cadgerrs, procedimentos, cbo, cid, tb_municip, tb_micibge, "
        "rl_municip_micibge, DIMTEMPO"])
    novo("Banco de dados (demonstração)", [
        "LOAD DATA LOCAL INFILE para a carga em lote", "Validação: contagens, campos inválidos e integridade",
        "Consultas: produção mensal, estabelecimentos, procedimentos, origem e CID"])
    novo("Exploração e limpeza", [
        f"Recorte de Ijuí: {br(lim.linhas_antes)} registros",
        f"Duplicados exatos: {br(lim.duplicadas)} ({'removidos' if lim.removidas else 'mantidos'})",
        "Nulos mantidos como “Não informado” (a linha tem produção e valor)"]
        + [f"{r.problema}: {br(r.percentual, 1)}%" for r in
           inv[inv.registros > 0].sort_values("registros", ascending=False).head(5).itertuples()])
    for titulo, img, texto in paginas:
        s = novo(titulo)
        s.shapes.add_picture(str(img), Inches(1.6), Inches(1.1), width=Inches(10.1))
        caixa(s, .8, 6.1, 11.7, 1.3, texto[:4], 13)
    novo("Limitações", [
        "SIASUS registra produção ambulatorial, não pessoas únicas",
        "Sexo, idade, CID e município faltam em parte dos registros",
        "Linhas idênticas podem ser produção legítima: a remoção altera os totais",
        "Competências recentes podem receber apresentações atrasadas",
        "Atenção básica do e-SUS/SISAB não aparece por completo"])
    novo("Conclusões", ["PREENCHER: 3 achados principais (use os números dos gráficos)",
                        "PREENCHER: 2 a 3 recomendações para a Secretaria de Saúde"])
    p.save(cfg.SAIDA / "apresentacao.pptx")


if __name__ == "__main__":
    main()
