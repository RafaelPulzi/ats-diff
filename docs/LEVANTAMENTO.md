# Levantamento — ats-diff

## 1. Ferramentas

| Item | Instalação | Para quê | Fase |
|---|---|---|---|
| Python 3.12+ e uv | `winget install astral-sh.uv` | Desenvolvimento | 1 |
| `pypdf` | dependência opcional | Ler currículo em PDF | 2 |
| `python-docx` | dependência opcional | Ler currículo em `.docx` | 2 |
| Ollama + modelo de embedding | `winget install Ollama.Ollama` | Correspondência por significado, local | 3 |

**Custo:** R$ 0. A Fase 3 pede ~2 GB de disco para o modelo e roda em CPU.

## 2. Conhecimento por fase

| Fase | Assunto | Onde |
|---|---|---|
| 1 | Normalização Unicode (`unicodedata.normalize`, NFKD) | docs.python.org/3/library/unicodedata |
| 1 | Expressões frequentes (n-gramas) e palavras vazias | *Speech and Language Processing* (Jurafsky & Martin), cap. 2 |
| 2 | Extração de texto de PDF e as suas armadilhas (coluna, tabela) | documentação do `pypdf` |
| 3 | Embedding de sentença e similaridade de cosseno | documentação do modelo escolhido no Ollama |

## 3. Riscos

| Risco | Mitigação |
|---|---|
| Currículo vazar num commit | `.gitignore` + testes com texto na asserção (RNF-03) |
| Normalização agressiva juntar termos distintos | `ats-diff termos` existe para conferir a extração a olho (RF-06) |
| Cobertura virar número sem sentido | Questão Q4; o relatório mostra a lacuna com prioridade, não só a porcentagem |
| A ferramenta incentivar currículo inflado | ADR 0003: aponta lacuna, não escreve currículo |

## 4. Dependências com outros produtos

| Produto | Relação |
|---|---|
| P9 Portfólio | Mesmo objetivo de empregabilidade; a lacuna aponta o que estudar e mostrar lá |
| P3 Segundo Cérebro RAG | Mesma mecânica de normalizar e comparar texto, com outro propósito |

## 5. Checklist de partida

- [x] Q1 a Q4 respondidas (2026-12-24, ADR 0004 e 0005). Q5 e Q6 vieram depois e
      também estão fechadas (2026-12-25, ADR 0007) — o SPEC não tem questão aberta.
- [x] `uv sync` e `uv run pytest` verdes
- [x] Rodar contra uma vaga real e conferir a saída de `ats-diff termos` a olho.
      Feito duas vezes, e as duas acharam defeito que a suíte verde não via:
      em 2026-12-24 o ruído de anúncio (ADR 0005), em 2026-12-25 o mesmo
      problema em inglês e o nome próprio na prioridade alta (ADR 0007).
      Virou `tests/test_calibracao_real.py`, opcional e fora do repositório.

> [!tip] O que esse passo custou e por que ele fica
> Ele é o único item do projeto que não dá para automatizar, porque depende de
> arquivo que não pode ser versionado (RNF-03) — e é o que mais encontrou. Nas
> duas vezes a suíte estava verde e a saída era inútil.

## 6. Riscos que a calibração confirmou

| Risco | Estado |
|---|---|
| PDF de duas colunas intercala as linhas e mata a expressão | Confirmado. A ferramenta avisa; não conserta (ADR 0006) |
| O `ruido.yaml` cobre um idioma e não o outro | Confirmado e consertado; vaga em inglês dava 8% (ADR 0005, adendo) |
| A lista de ruído engolir um termo técnico | Não observado. Mitigação: `termos --com-ruido` e a regra de ouro do ADR 0007 |
| Nome de empresa e topônimo na prioridade alta | Confirmado e consertado (ADR 0007) |
