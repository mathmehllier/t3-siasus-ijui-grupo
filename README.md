# T3 — Análise de dados do SIASUS para a gestão de saúde de Ijuí/RS

Grupo: Matheus Oliveira, Pedro e Erik — UNIJUÍ

## Fontes e período

- DATASUS, SIASUS, Produção Ambulatorial do RS (`PARSaamm.dbc`):
  `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/Dados/`
- Tabelas auxiliares do SIA/TabWin (DATASUS, transferência de arquivos).
- **Período analisado:** junho a agosto/2026 (`PARS2606a`, `PARS2606b`, `PARS2607a`, `PARS2607b`, `PARS2608`), 14.603.680 registros. Base territorial `06-base_territorial_jun26.zip`.

## Requisitos

Python 3.10+, MySQL 8, TabWin.

```
pip install -r requirements.txt
```

## Execução

1. Copiar para `dados/brutos/` os arquivos `PARSaamm` e as auxiliares:

   | Tabela | Arquivo esperado |
   |---|---|
   | cadgerrs | `CADGERRS.dbf` |
   | cid10 | `S_CID.dbf` |
   | procedimento | `TB_SIGTAP.dbf` ou `TB_SIGTAW.dbf` (usamos o segundo) |
   | cbo | `CBO.dbf` ou `CBO.cnv` |
   | municipio | `tb_municip.dbf` |
   | rl | `rl_municip_micibge.dbf` |
   | micro | `tb_micibge.dbf` |

2. No TabWin, converter os `.dbc` para `.dbf` (como alternativa, com o pacote opcional `datasus-dbc` o script descompacta o `.dbc`).
3. Converter, criar o banco e carregar (**apaga e recria** o banco `siasus`):

   ```
   python python/01_preparar_dados.py --carregar
   ```

4. Validar e consultar, no MySQL Workbench ou no cliente: `sql/05_validacao.sql` e `sql/06_consultas.sql`.
5. Análises e gráficos:

   ```
   python python/02_analise.py
   python python/03_graficos.py
   ```

O usuário padrão é `root`; a senha é pedida na tela (ou use as variáveis `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).

### Carga manual (cliente MySQL)

Usamos `LOAD DATA LOCAL INFILE`, variante da instrução do enunciado que lê o CSV da própria máquina cliente e dispensa copiar o arquivo para a pasta `Uploads` do servidor.

Rodar `python python/01_preparar_dados.py` (sem `--carregar`) e depois, em `mysql --local-infile=1 -u root -p`:

```
SET GLOBAL local_infile = 1;
source sql/01_criar_banco.sql
source sql/gerado/02_criar_tabelas.sql
source sql/gerado/03_carga.sql
source sql/04_dim_tempo.sql
```

### Se faltar tempo na carga

`python python/01_preparar_dados.py --carregar --somente-municipio 431020` carrega só os atendimentos feitos em Ijuí. A base fica bem menor; se usarem, informem isso na apresentação.

Os caminhos em `sql/gerado/` são relativos à pasta do projeto: abra o cliente MySQL a partir dela (o script de preparação gera esses arquivos de novo).

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `sql/` | criação do banco, dimensão de tempo, validação e consultas |
| `sql/gerado/` | `CREATE TABLE` e `LOAD DATA` gerados a partir dos DBF |
| `python/01_preparar_dados.py` | conversão para CSV e carga |
| `python/02_analise.py` | exploração, limpeza e análises com Pandas |
| `python/03_graficos.py` | gráficos, interpretação e slides |
| `saida/` | gráficos e `resultados.md` (tabelas e slides são gerados ao executar) |

## Observação sobre os dados

Em `rl_municip_micibge`, municípios do RS apontam para o código 43900, que não existe em `tb_micibge`; por isso a microrregião não foi usada nas conclusões.

## Critérios adotados

- **Ijuí:** estabelecimento no município (`pa_ufmun = 431020`).
- **Volume:** soma de `pa_qtdapr`, e não contagem de linhas.
- **Período:** competências de realização (`pa_cmp`) dos meses carregados; apresentações atrasadas de meses anteriores ficam fora.
- **Janelas:** último mês, 2 últimos e 3 últimos meses.
- **Duplicados:** removidas linhas idênticas em todas as colunas (`--manter-duplicados` desativa). Como a PARS não tem identificador único, parte delas pode ser produção legítima.
- **Nulos e inválidos:** linhas mantidas; sexo, idade, CID e município viram “Não informado”.
- **Oncologia:** radioterapia = procedimentos `030401`; quimioterapia = `030402` a `030408`.
- **Saúde mental (categorias exclusivas):** CBO 225133 (psiquiatra), 2515xx (psicólogo), procedimentos 030108, demais CID F.
- **Atenção básica:** tipo de unidade 01 e 02 (posto e centro de saúde/UBS).
