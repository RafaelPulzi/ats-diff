# ADR 0005 — Ruído de anúncio em arquivo versionado

- **Estado:** aceita · **Data:** 2026-12-24

## Contexto

A Fase 1 passou nos 36 testes e falhou no critério de pronto. Rodada contra duas
vagas reais de engenharia de dados e um currículo real que **atende** a vaga, a
ferramenta relatou:

| | Vaga curta | Vaga verbosa |
|---|---|---|
| Cobertura | 27,4% | 22,5% |
| "Termos da vaga" | 106 | 182 |
| Lacunas | 78 | 140 |

Vinte e dois por cento era mentira. O denominador continha `wellhub`, `creche`,
`previdencia`, `odontologico`, `together`, `what`, `matters`. As lacunas de
prioridade **alta** incluíam `desenvolver` e `solucoes` — verbo e genérico de
prosa de anúncio. O sinal verdadeiro (`airflow`, `bigquery`, `dataops`, `gcp`,
`medallion`, `streaming`, `cdc`) existia e estava ranqueado certo, soterrado em
140 linhas.

Quatro classes explicavam quase todo o ruído: verbo no infinitivo (anúncio em
português é escrito assim, ~25% dos termos), cabeçalho de secção, benefício e
logística de contrato, e prosa institucional.

O que separa `bigquery` de `wellhub` **não é o vocabulário de sinônimos** — é
saber que um é tecnologia e o outro é benefício.

## Decisão

Esse conhecimento mora em `vocabulario/ruido.yaml`, versionado, cada grupo com
categoria e motivo — a mesma mecânica do ADR 0001. O descarte acontece na
**extração**: palavra de ruído não vira termo, logo não entra no denominador da
cobertura.

Quatro decisões que acompanham:

- **Lista curada, não regra morfológica.** Derrubar todo infinitivo por sufixo
  (`-ar`/`-er`/`-ir`) pegaria verbo inédito, mas atropelaria `linear`, `popular`
  e um dia um nome de tecnologia — em silêncio, que é o que este projeto combate.
- **O específico vence o genérico.** Termo declarado num grupo de sinônimo sai do
  ruído, e a CLI avisa que saiu.
- **Palavra vazia gramatical continua no código.** Artigo, preposição e
  conjunção não mudam por vaga lida e não são decisão de ninguém. A
  `_VAZIAS_DE_VAGA` que existia em `texto.py` migrou para o arquivo: era a mesma
  decisão em dois lugares, que é a queixa literal do ADR 0001.
- **Conceito de trabalho fica de fora da lista.** `arquitetura`, `modelagem`,
  `governanca`, `ingestao`, `processamento`, `qualidade`, `performance`,
  `analytics`, `cloud`, `streaming` continuam sendo termo. Lacuna nesses é
  honesta: a vaga pede mesmo, e o currículo pode mesmo não ter.

## Consequências

- O `core` passa a receber **dois** vocabulários: sinônimos e ruído. Ambos
  chegam prontos do adaptador; o núcleo continua sem I/O (RNF-01).
- A cobertura passou a ser ponderada por citação (questão Q4 do SPEC), calculada
  depois do descarte. Nas mesmas vagas: 27,4% → 67,6% e 22,5% → 47,4%, com
  prioridade alta contendo só tecnologia.
- Nasce `ats-diff termos --com-ruido`, que mostra o que foi descartado e por qual
  categoria. Sem essa janela o arquivo viraria caixa-preta — exatamente o que o
  comando `termos` existe para evitar.
- Risco assumido: o arquivo pode engolir um termo técnico. A mitigação é a
  janela acima e o teste de calibração (`tests/test_calibracao.py`), que lê o
  arquivo de verdade do repositório, não uma cópia de mentira.
- O arquivo cresce uma linha por vaga lida, com autor, data e motivo no Git.

## Adendo de 2026-12-25 — o mesmo defeito, em inglês

A calibração da Fase 2, contra o currículo real e três vagas do LinkedIn,
mostrou que esta ADR tinha sido aplicada só em metade do terreno. O arquivo fora
semeado contra duas vagas em português; uma vaga **em inglês** passou inteira:

| Vaga | Antes | Depois | Lacunas de prioridade alta |
|---|---|---|---|
| Databricks, português | 58,8% | 61,0% | nenhuma, antes e depois |
| Databricks, **inglês** | **8,0%** | **28,8%** | 19 → 4 |
| Power BI, português institucional | **21,6%** | **40,1%** | 12 → 10 |

Oito por cento era a mesma mentira dos 22,5% que originaram esta ADR, com outro
léxico: `work`, `ability`, `team`, `experience` e `talent` como prioridade alta.

Três causas, com conserto diferente em cada uma — e a distinção importa, porque
cada uma mora num arquivo diferente:

1. **Palavra vazia gramatical em inglês faltando** (`into`, `over`, `most`,
   `now`, `every`…). Foi para `texto.py`, pelo critério já escrito nesta ADR:
   gramatical não é decisão de ninguém, logo mora no código. Entrou junto o
   fragmento de contração — `We're` tokeniza como `we` + `re`, e `re` chegou a
   ser termo de uma vaga real.
2. **Ruído de anúncio em inglês**, que não existia. As categorias novas espelham
   as de português de propósito: a decisão de o que é ruído é a mesma nos dois
   idiomas, só o léxico muda.
3. **Tradução, que não é ruído nenhum.** Depois de limpar, a vaga em inglês
   ainda pedia `engineering` e `data engineer` — que o currículo tem, escritos
   em português. Isso é ADR 0001, não esta: virou grupo de sinônimo PT↔EN em
   `tecnologias.yaml`. Tratar tradução como ruído teria **escondido** uma
   competência que a pessoa tem, que é o erro oposto e pior.

O que sobrou na prioridade alta depois do conserto é honesto (`nuvem` e `ai`, que
o currículo realmente não tem; `power bi`, que é o ponto da vaga de Power BI) —
menos nome de empresa e topônimo, que são a issue #10 e uma decisão em aberto.
