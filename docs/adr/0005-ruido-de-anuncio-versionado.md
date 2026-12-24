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
