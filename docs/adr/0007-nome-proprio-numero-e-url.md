# ADR 0007 — Nome próprio, número e URL: onde a lista curada para

- **Estado:** aceita · **Data:** 2026-12-25
- **Fecha:** questão Q5 do SPEC, issue #10

## Contexto

A calibração de 2026-12-25 (ADR 0005, adendo) limpou o ruído de anúncio nos dois
idiomas. O que sobrou na prioridade alta não era prosa — era **nome próprio**:

| Classe | Observado | Prioridade |
|---|---|---|
| Nome de empresa | `fullstack`(7×), `accenture`(3×) | **alta** |
| Topônimo | `brasil`(3×), `america`(3×), `guarulhos`, `osasco`, `taboao` | **alta** |
| Número solto | `10500.00`, `814`, `100`, `74` | baixa |
| Resto de URL | `https`, `www.linkedin.com/jobs/view/4503720793` | baixa |

As quatro fazem a mesma pergunta, e é por isso que estão numa ADR só: **até onde
a lista curada do ADR 0005 vai antes de precisar de regra?**

As duas primeiras poluem a manchete, que é o pior lugar. As duas últimas são
cauda — clutter, não mentira.

## Decisão 1 — Número puro não é termo sozinho, mas continua formando expressão

A questão Q5 do SPEC perguntava se valia o troco: descartar todo número puro
resolveria `10500.00` e levaria junto o `27001` de "ISO 27001", deixando só
`iso`.

A resposta é que não é preciso escolher. O número sai da **contagem de termo** e
permanece na **sequência de palavras**, que é de onde a extração de expressão
tira a vizinhança. `10500.00` deixa de ser lacuna; `iso 27001` continua se
formando.

Implementado como a divergência entre `palavras_de` (a sequência, para a
adjacência) e `palavras_isoladas` (o que vira termo sozinho).

- **Por que não descartar o número também da sequência:** aproximaria `iso` da
  palavra seguinte ao número, inventando uma expressão que o texto não tem.
- **Por que não só o número com decimal:** resolveria `10500.00` e deixaria
  `814`, `100` e `74`, que vieram do mesmo parágrafo institucional.
- **Custo assumido:** o módulo `texto.py` passa a ter duas varreduras com
  critérios diferentes, onde tinha uma. É complexidade real, e o nome das duas
  funções é o que a torna navegável.

## Decisão 2 — Resto de URL sai na tokenização

Palavra que tem ponto **e** barra é endereço, não tecnologia. Mais `http` e
`https`, que são protocolo.

A conjunção é o ponto todo: o tokenizador aceita ponto e barra de propósito,
para não partir `node.js` e `ci/cd`. Uma regra sobre ponto **ou** barra apagaria
metade do vocabulário técnico. `ci/cd` e `spark/pyspark` não têm ponto;
`node.js` e `asp.net` não têm barra; `www.linkedin.com/jobs/view/…` tem os dois.

É a única das quatro que é **regra**, e não lista — porque aqui a regra tem um
discriminante exato, que é o que faltava nos outros três casos.

## Decisão 3 — Nome de empresa e topônimo entram no `ruido.yaml`, em categorias que nunca ficam completas

Duas categorias novas: `nome de empresa` e `toponimo`.

Elas descrevem conjuntos **abertos** — existe empresa nova toda semana —, o que
é diferente de tudo que o arquivo tinha. A aposta: elas não precisam ser
completas, só precisam estar completas **para as vagas que a pessoa lê**, e esse
conjunto é pequeno. É literalmente o que o ADR 0005 já diz que o arquivo faz,
crescer uma linha por vaga lida; aqui a linha nasce quando um nome aparece na
prioridade alta.

**Regra de ouro ao acrescentar, escrita no próprio arquivo: nome de empresa que
também é produto não entra.** `databricks`, `snowflake`, `oracle`, `atlassian` e
`amazon` são tecnologia em vaga de dados. Derrubá-los seria o `linear`/`popular`
do ADR 0005, mas pior: `databricks` é o termo mais importante da vaga que melhor
casa com o currículo.

Pelo mesmo cuidado, `amazonas` ficou de fora da lista de topônimos, por vizinhança
com `amazon`.

### Alternativas recusadas

- **Regra morfológica ou lista importada de empresas.** Atropelaria `databricks`
  em silêncio, que é exatamente o que o ADR 0005 recusou e o ADR 0001 chama de
  "lista importada chega sem motivo".
- **Descartar o que aparece no título da vaga.** O nome da empresa está quase
  sempre lá — e `Databricks` também.
- **Opção `--empresa` na CLI.** Precisa e sempre atualizada, nunca derruba
  `databricks` por acidente. Recusada pelo atrito: exige a opção em todo uso, e
  esquecer dela traz o problema de volta em silêncio. Continua sendo a saída se
  a lista se mostrar insuficiente na prática.
- **Não fazer nada.** Era defensável para número e URL, que são cauda. Não para
  nome de empresa, que saiu citado 7× e ocupou o topo do relatório.

## Consequências

Medido contra o currículo real e as três vagas da calibração:

| Vaga | Antes do ADR 0005 (adendo) | Depois dele | **Depois desta ADR** |
|---|---|---|---|
| Databricks, português | 58,8% | 61,0% | **68,2%** |
| Databricks, inglês | 8,0% | 28,8% | **35,8%** |
| Power BI, institucional | 21,6% | 40,1% | **42,2%** |

A prioridade alta ficou **só com lacuna honesta**: `nuvem` e `ai`, que o
currículo realmente não tem, e `power bi`, que é o ponto da vaga de Power BI.
Nenhuma vaga tem mais nome próprio no topo.

- Risco assumido, o mesmo do ADR 0005 e com a mesma mitigação: a lista pode
  engolir um termo técnico. A janela é `ats-diff termos --com-ruido`, e a regra
  de ouro acima está escrita no arquivo, onde quem edita a lê.
- As duas categorias abertas vão desatualizar, por construção. Isso é esperado,
  não é defeito, e o conserto é uma linha quando acontecer.
