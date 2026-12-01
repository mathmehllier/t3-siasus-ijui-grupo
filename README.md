# T3 — Análise de dados do SIASUS para a gestão de saúde de Ijuí/RS

Grupo: Matheus Oliveira, Pedro, Erik e Eduardo — UNIJUÍ

## Fontes e período

- DATASUS, SIASUS, Produção Ambulatorial do RS (`PARSaamm.dbc`):
  `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/Dados/`
- Tabelas auxiliares do SIA/TabWin (DATASUS, transferência de arquivos).
- **Período analisado:** junho a agosto/2026 (`PARS2606a`, `PARS2606b`, `PARS2607a`, `PARS2607b`, `PARS2608`), 14.603.680 registros. Base territorial `06-base_territorial_jun26.zip`.

## Banco no padrão do professor (`dbsia`)

O banco segue os materiais das Aulas 13 a 15 (`view.sql`, `04-gera-dimtempo-mysql.sql` e os notebooks *Etapa 2/Etapas 2 e 3 – Pandas e DBSIA*):

| Objeto | Origem | Linhas |
|---|---|---|
| `pars` | arquivos `PARSaamm` (colunas originais do DATASUS) | 14.603.680 |
| `cadgerrs` (cnes, fantasia…) | `CADGERRS.dbf` | 56.303 |
| `procedimentos` (ip_cod, ip_dscr) | `TB_SIGTAW.dbf` | 5.754 |
| `cbo` (cbo, ds_cbo) | `CBO.dbf` | 2.813 |
| `cid` (cd_cod, cd_descr…) | `S_CID.DBF` | 14.691 |
| `tb_municip` (co_municip, ds_nome…) | `tb_municip.dbf` | 5.725 |
| `tb_micibge` / `rl_municip_micibge` | base territorial | 584 / 5.597 |
| `DIMTEMPO` | `04-gera-dimtempo-mysql.sql` (script original do professor) | 1 linha por mês desde 2010 |
| VIEW `pa_ijui` | `view.sql` do professor: junções + filtro de Ijuí (`pa_ufmun = '431020'`) | 206.066 |
| VIEW `pa_ijui_analise` | `pa_ijui` + todas as colunas da `pars` (códigos usados nas análises) | 206.066 |

As tabelas auxiliares mantêm os nomes de tabela e coluna dos arquivos do DATASUS, como na `view.sql`. Em `S_CID.DBF`, 14 códigos repetidos em minúsculo ("CID NÃO IDENTIFICADO") não entram, porque a chave do MySQL não diferencia maiúsculas de minúsculas.

## Requisitos

Python 3.10+, MySQL 8, TabWin.

```
pip install -r requirements.txt
```

## Execução

1. Copiar para `dados/brutos/` os arquivos `PARSaamm` e as auxiliares (`CADGERRS.dbf`, `S_CID.DBF`, `TB_SIGTAW.dbf`, `CBO.dbf`, `tb_municip.dbf`, `tb_micibge.dbf`, `rl_municip_micibge.dbf`).
2. No TabWin, converter os `.dbc` para `.dbf` (como alternativa, com o pacote opcional `datasus-dbc` o script descompacta o `.dbc`).
3. Converter para CSV e carregar a PARS (cria o banco intermediário `siasus`):

   ```
   python python/01_preparar_dados.py --carregar
   ```

4. Criar o banco `dbsia` no padrão do professor (não altera o `siasus`; a `pars` é copiada dele, o que leva cerca de 15 minutos):

   ```
   python python/04_criar_dbsia.py
   ```

   - `--so-gerar`: só gera os scripts de `sql/dbsia/` para rodar no DBeaver ou no cliente MySQL.
   - `--continuar`: retoma depois da cópia da `pars` (índice, DIMTEMPO, VIEWs e validação).
   - `--so-auxiliares`: recarrega só as tabelas auxiliares.
   - Sem o banco `siasus`, a `pars` é carregada direto dos CSV (`sql/dbsia/03_carga_pars_csv.sql`).

5. Validar no DBeaver ou no cliente MySQL: `sql/dbsia/06_validacao.sql`.
6. Análises e gráficos (leem a VIEW, como na Estratégia A do notebook):

   ```
   python python/02_analise.py
   python python/03_graficos.py
   ```

O usuário padrão é `root`; a senha é pedida na tela (ou use as variáveis `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`).

### Carga manual (cliente MySQL)

Usamos `LOAD DATA LOCAL INFILE`, variante da instrução do enunciado que lê o CSV da própria máquina cliente e dispensa copiar o arquivo para a pasta `Uploads` do servidor.

Rodar `python python/04_criar_dbsia.py --so-gerar` e depois, em `mysql --local-infile=1 -u root -p` aberto na pasta do projeto:

```
SET GLOBAL local_infile = 1;
source sql/dbsia/01_criar_banco.sql
source sql/dbsia/02_criar_tabelas_auxiliares.sql
source sql/dbsia/03_carga_auxiliares.sql
source sql/dbsia/03_carga_pars.sql
source sql/dbsia/03b_indice_pa_mvm.sql
source sql/dbsia/04-gera-dimtempo-mysql.sql
source sql/dbsia/05_view_pa_ijui.sql
source sql/dbsia/07_view_pa_ijui_analise.sql
source sql/dbsia/06_validacao.sql
```

Os caminhos dos `LOAD DATA` são relativos à pasta do projeto.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `sql/dbsia/` | banco `dbsia`: tabelas, carga, DIMTEMPO e VIEWs do professor, validação |
| `sql/dbsia/view_original_professor.sql` | `view.sql` original, como foi publicado na turma |
| `sql/` e `sql/gerado/` | banco intermediário `siasus` (primeira versão do trabalho) |
| `python/01_preparar_dados.py` | conversão DBF → CSV e carga do `siasus` |
| `python/04_criar_dbsia.py` | criação do banco `dbsia` |
| `python/02_analise.py` | exploração, limpeza e análises com Pandas (lê a VIEW) |
| `python/03_graficos.py` | gráficos, interpretação e slides |
| `saida/dbsia/` | gráficos e `resultados.md` (tabelas e slides são gerados ao executar) |

## Observação sobre os dados

Em `rl_municip_micibge`, municípios do RS apontam para o código 43900, que não existe em `tb_micibge`; por isso a microrregião não foi usada nas conclusões.

## Critérios adotados

- **Ijuí:** estabelecimento no município (`pa_ufmun = 431020`).
- **Volume:** soma de `pa_qtdapr`, e não contagem de linhas.
- **Período:** mês de movimento (`pa_mvm`), ligado à `DIMTEMPO` como na VIEW do professor. Registros de competências anteriores (`pa_cmp`) entram no mês em que foram apresentados (16.661 registros).
- **Janelas:** último mês, 2 últimos e 3 últimos meses.
- **Duplicados:** mantidos, como no notebook ("sem exclusão automática"): 63.470 linhas idênticas (30,8% das linhas, 3,5% da quantidade aprovada) são sinalizadas na exploração. `--remover-duplicados` remove. Como a PARS não tem identificador único, parte delas pode ser produção legítima.
- **Nulos e inválidos:** linhas mantidas; sexo, idade, CID e município viram “Não informado”.
- **Oncologia:** radioterapia = procedimentos `030401`; quimioterapia = `030402` a `030408`.
- **Saúde mental (categorias exclusivas):** CBO 225133 (psiquiatra), 2515xx (psicólogo), procedimentos 030108, demais CID F.
- **Atenção básica:** tipo de unidade 01 e 02 (posto e centro de saúde/UBS).

## Principais números (Ijuí, junho a agosto/2026)

- 1.135.231 procedimentos aprovados (364.022, 364.679 e 406.530 por mês de movimento).
- R$ 17,22 milhões aprovados de R$ 17,79 milhões produzidos (diferença de 3,2%).
- 59,0% da quantidade com origem conhecida é de moradores de outros municípios (Panambi lidera, com 104.002).
- Quimioterapia e radioterapia: 0,5% da quantidade e 31,3% do valor aprovado.
