# ADR 0004 — Redução de plural por regra simples, sem stemmer

- **Estado:** aceita · **Data:** 2026-12-24

## Contexto

A comparação roda sobre uma **chave**: a forma reduzida de cada palavra. Hoje a
redução é uma regra de três linhas — só mexe em palavra formada apenas por
letras, com mais de três caracteres, e tira o `s` final que não vem de `ss`.

A questão Q1 do SPEC temia que a regra errasse em palavra como "análise". Dois
candidatos a substituto: `nltk` e `spacy`.

Esta decisão é cara de reverter. A chave é o alicerce: trocar a regra muda toda
chave já calculada, e a Fase 4 (histórico entre versões do currículo) compara
cobertura ao longo do tempo — mudar a chave invalida o histórico inteiro.

## Decisão

Fica a regra simples. Sem stemmer.

Três razões, em ordem de peso:

1. **A chave não precisa estar certa, precisa ser consistente.** `kubernetes`
   reduz para `kubernete`, que não é palavra em idioma nenhum, e isso não
   importa: currículo e vaga reduzem do mesmo jeito, então casam. O que a pessoa
   lê no relatório é a forma original mais frequente, não a chave.
2. **O caso que o SPEC temia não acontece.** `análise` → `analise` e
   `análises` → `analise` caem na mesma chave, porque a regra só tira o `s`
   final. A calibração de 2026-12-24 contra um currículo real confirmou:
   `residuos→residuo`, `scrapers→scraper`, `pipelines→pipeline`,
   `modulares→modulare` — nenhuma chave inconsistente.
3. **O custo é desproporcional.** `nltk` ou `spacy` trazem dezenas de megabytes
   e um modelo a baixar, para um problema que o comando `termos` já expõe a olho.

## Consequências

- A chave continua legível no código e depurável sem rodar nada.
- Erros residuais existem em palavra como `mês`/`mes` e `país`/`pais`, que não
  são termo técnico e caem em palavra vazia ou em ruído de anúncio.
- `ats-diff termos` continua sendo a prova: é lá que uma redução errada aparece.
- Se um dia a regra mudar, a Fase 4 precisa invalidar o histórico anterior — e
  esta ADR é o aviso de que esse custo existe.
