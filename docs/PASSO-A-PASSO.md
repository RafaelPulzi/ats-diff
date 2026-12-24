# Passo a passo — ats-diff

## Fase 1 — Núcleo e CLI

```bash
cd D:/Projetos/N05-ats-diff
uv sync
uv run pytest
git init -b main && git add . && git commit -m "feat(core): normalização, termos, vocabulário e cobertura"
```

- [x] Normalização (RF-01, cenário C1) e palavras vazias (RF-02, cenário C2).
- [x] Expressões de duas e três palavras (RF-03, questão Q2).
- [x] Vocabulário de sinônimos (RF-04, cenário C3).
- [x] Relatório com cobertura e prioridade (RF-05, cenários C4 e C5).
- [x] CLI `comparar` e `termos` (RF-06).
- [x] **Calibrar contra vaga real.** Rodar `termos` e `comparar` contra uma vaga e
      um currículo de verdade, **fora do repositório** (RNF-03), e olhar a saída.
      Foi este passo que encontrou o ruído de anúncio: a ferramenta relatava 22%
      de cobertura para um currículo que atendia a vaga, com `desenvolver` e
      `solucoes` como lacuna de prioridade alta (ADR 0005).
- [x] Ruído de anúncio em arquivo versionado (RF-10, RF-11, cenários C6 e C7).
- [x] **Pronto quando** `tests/test_calibracao.py` passar: a vaga sintética que
      imita vaga real tem que produzir prioridade alta só com tecnologia.
      Substituiu o critério "fazer sentido a olho", que falhou em silêncio —
      a suíte estava verde enquanto a saída era inútil.

> [!tip] O que a calibração ensinou para a Fase 2
> O `pypdf` extraiu o currículo real com as palavras separadas por `\n \n` em
> vez de espaço. A tokenização aguentou, mas o leitor da Fase 2 precisa provar
> isso num teste — e um PDF de duas colunas ainda não foi testado.

## Fase 2 — Ler currículo de verdade

- [ ] PDF e `.docx` (RF-07). **Tag `v1.0.0`** (MVP).

## Fases 3 e 4

| Fase | Entrega | Pronto quando |
|---|---|---|
| 3 | Correspondência por significado (RF-08) | Pega par que o vocabulário não declarava, e o par entra no vocabulário |
| 4 | Histórico entre versões (RF-09) | Mostra que a reescrita subiu a cobertura, e em quais termos |
