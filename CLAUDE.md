# Contexto para o agente — ats-diff

## Ordem de leitura

1. `SPEC.md` · 2. `docs/ARQUITETURA.md` · 3. `docs/PASSO-A-PASSO.md` — **fase atual: 3** (fases 1 e 2 entregues na `v1.0.0`).

## Regras de trabalho

- Modo plano antes de código. O que falta numa fase: `rg "Fase " src` e os testes `@pendente`.
- **`src/ats_diff/core/` não faz I/O.** Normalização, extração e cobertura recebem texto e devolvem estrutura.
- **A ferramenta aponta lacuna; não escreve currículo.** Ela nunca sugere incluir termo que a pessoa não tem experiência — isso seria ajudar a mentir em processo seletivo, e é mentira que não sobrevive à entrevista (ADR 0003).
- Tudo local (ADR 0002). Nada de enviar currículo para serviço externo.
- `uv run ruff check .`, `uv run mypy src` e `uv run pytest` verdes antes de todo commit.

## Sempre documente tudo

- Arquivo novo → `docs/ARQUIVOS.md`. Sinônimo novo ou ruído novo → com o motivo, em `vocabulario/`. Decisão → ADR. Termo do domínio → `GLOSSARY.md`.
- Fase concluída → caixas do PASSO-A-PASSO e a linha "fase atual" acima.

## Agent skills

### Issue tracker

Issues e specs vivem nas GitHub Issues de `RafaelPulzi/ats-diff`, pelo `gh` CLI. Ver `docs/agents/issue-tracker.md`.

### Triage labels

Os cinco rótulos canônicos, com o nome igual ao papel: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. Ver `docs/agents/triage-labels.md`.

### Domain docs

Contexto único: `GLOSSARY.md` e `docs/adr/` na raiz. Ver `docs/agents/domain.md`.

## Nunca

- Commitar currículo ou vaga real.
- Gerar texto de currículo, ou sugerir termo como se fosse experiência da pessoa.
