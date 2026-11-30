# Divisão do grupo (sugestão)

| Quem | Antes (hoje/amanhã cedo) | Apresenta |
|---|---|---|
| Pedro | Baixar dados, TabWin, rodar a carga, validação | Banco: tabelas, carga, validação, consultas |
| Erik | Rodar a análise, conferir `exploracao.txt` e as tabelas | Exploração, limpeza e análises 1 a 3 |
| Matheus | Gráficos, completar slides e README, subir no GitHub | Análises 4 a 6, limitações, conclusões |

Todos: ler os slides inteiros e saber responder as perguntas abaixo.

## Perguntas prováveis

- **Por que LOAD DATA?** Carga em lote é muito mais rápida que um INSERT por linha para milhões de registros.
- **Qual a diferença para o `LOAD DATA INFILE` do enunciado?** Com `LOCAL`, o arquivo é lido da máquina cliente; o formato da carga é o mesmo.
- **Produzido x aprovado?** Produzido é o que o estabelecimento apresentou; aprovado é o que o SUS validou.
- **Por que somar quantidade em vez de contar linhas?** Uma linha pode representar vários procedimentos.
- **Por que tantos “Não informado”?** A produção consolidada (BPA-C) não identifica sexo, CID ou município do paciente.
- **Duplicados são mesmo erro?** Não necessariamente: não há identificador único. Removemos porque o enunciado pede e informamos o impacto.
- **O que é a dimtempo?** Uma linha por competência, com mês, bimestre, trimestre e semestre.

## Antes de entregar

- [ ] Período preenchido no README
- [ ] Contagem do MySQL igual à do TabWin/conversão
- [ ] Nomes de estabelecimentos, procedimentos e municípios aparecem (não só códigos)
- [ ] Slide “Conclusões” preenchido
- [ ] Se tiverem o `04-gera-dimtempo-mysql.sql` do professor, incluir em `sql/`
- [ ] Repositório público; testar o link em aba anônima
- [ ] Não subir `dados/` (arquivos grandes) nem senha
