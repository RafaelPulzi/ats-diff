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

- [ ] Q1 a Q4 respondidas
- [ ] `uv sync` e `uv run pytest` verdes
- [ ] Rodar contra uma vaga real e conferir a saída de `ats-diff termos` a olho — é o que calibra Q1 e Q2
