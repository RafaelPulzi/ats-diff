# ADR 0001 — Vocabulário versionado

- **Estado:** aceita · **Data:** 2026-10-16

## Contexto

O caso que mais erra é o mesmo conceito escrito de outra forma: a vaga pede "observability", o currículo diz "monitoramento". Colapsar esses termos é uma decisão de julgamento, e ela muda o resultado da comparação.

## Decisão

Os grupos de sinônimos ficam em `vocabulario/*.yaml`, versionados, cada grupo com um comentário dizendo por que aqueles termos são equivalentes **para efeito de triagem**. O código só aplica.

## Consequências

- Cada equivalência tem autor, data e motivo no histórico do Git.
- Dá para discordar de um grupo sem mexer em código.
- A Fase 3 (embeddings) passa a ser **descobridora** de grupo candidato, não substituta do vocabulário: o que ela sugere entra no arquivo depois de alguém concordar.
