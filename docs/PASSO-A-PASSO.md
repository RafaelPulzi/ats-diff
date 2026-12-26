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
> vez de espaço. A tokenização aguentou, e agora há teste provando isso
> (`test_pdf.py`) — justamente para ninguém escrever um "conserto" de espaçamento
> e introduzir defeito onde não havia nenhum. PDF de duas colunas é o ticket #6.

## Fase 2 — Ler currículo de verdade

- [x] Fronteira de erro na CLI e despacho por extensão (prefactor).
- [x] `.docx`: ordem do documento, tabela e tabela aninhada; cabeçalho de fora.
- [x] PDF de uma coluna: várias páginas na ordem, espaçamento irregular provado.
- [x] Caminhos de erro de leitura: extração vazia, senha, formato trocado.
- [x] Aviso de PDF em duas colunas, e a ADR que registra o limite (ADR 0006).
- [x] Teste de calibração opcional contra currículo real (`ATS_DIFF_CALIBRACAO`).
- [ ] **Tag `v1.0.0`** (MVP): README com os formatos aceitos e fase atual em dia.

> [!caution] O que a calibração de 2026-12-25 encontrou
> Contra o currículo real e três vagas do LinkedIn: **58,8%** na vaga Databricks
> em português (saudável, nenhuma lacuna alta), **8,0%** na mesma vaga em
> **inglês**, e **21,6%** numa vaga de Power BI com prosa institucional. O
> `ruido.yaml` é quase todo em português, então vaga em inglês passa inteira —
> é o ADR 0005 se repetindo em terreno que ele não cobriu. Fica para a v1.0.0
> decidir; a Fase 2 registra a medição e não finge que está resolvido.

> [!warning] O limite que a Fase 2 não conserta
> PDF de **duas colunas** sai com as linhas das duas intercaladas. Termo de
> palavra solta sobrevive; expressão que atravessa a quebra de linha da coluna
> estreita, não. A ferramenta avisa e segue — reconstruir a ordem de leitura por
> coordenada é segmentação de layout, outro projeto (ADR 0006).

> [!note] A prova que o PDF passou
> O currículo real, lido direto do `.pdf`, deu **47,4%** contra a vaga da
> Avanade — o mesmo número que o `.docx` e que o `.txt` do mesmo conteúdo. O
> formato de origem não muda o resultado.

## Fases 3 e 4

| Fase | Entrega | Pronto quando |
|---|---|---|
| 3 | Correspondência por significado (RF-08) | Pega par que o vocabulário não declarava, e o par entra no vocabulário |
| 4 | Histórico entre versões (RF-09) | Mostra que a reescrita subiu a cobertura, e em quais termos |
