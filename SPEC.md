# SPEC — ats-diff

| Campo | Valor |
|---|---|
| Código no vault | N5 · `02Medium` |
| Versão | 1.2 — 2026-12-25 |
| MVP | Fases 1 a 2 (comparação por termo + leitura de PDF e docx) |

## 1. Como a comparação funciona

1. **Normalizar:** minúsculas, acento removido, plural simples reduzido, pontuação descartada.
2. **Extrair termos:** palavras fora da lista de palavras vazias gramaticais (português e inglês), mais expressões de duas e três palavras que se repetem.
3. **Descartar ruído de anúncio:** verbo no infinitivo, cabeçalho de secção, benefício, logística de contrato e prosa institucional não viram termo (ADR 0005). O descarte é aqui, na extração: ruído não entra no denominador da cobertura.
4. **Aplicar vocabulário:** grupos de sinônimos declarados (`observabilidade` ≈ `monitoramento` ≈ `observability`) colapsam num termo canônico. Termo declarado num grupo vence o ruído.
5. **Comparar:** termo da vaga que não aparece no currículo entra no relatório de lacuna. Expressão cujas palavras o currículo já diz, todas, não é lacuna.
6. **Priorizar:** por quantas vezes a vaga cita o termo — a vaga repete o que importa para ela.
7. **Medir:** cobertura = citações cobertas ÷ citações da vaga. Ponderada por citação, não por contagem de termo.

| Citações na vaga | Prioridade |
|---|---|
| 3 ou mais | alta |
| 2 | média |
| 1 | baixa |

## 2. Requisitos funcionais

| ID | Requisito | Fase |
|---|---|---|
| RF-01 | Normalizar texto: minúsculas, sem acento, plural simples, sem pontuação. | 1 |
| RF-02 | Extrair termos, descartando palavras vazias de português e inglês. | 1 |
| RF-03 | Extrair expressões de duas e três palavras que se repetem na vaga. | 1 |
| RF-04 | Colapsar sinônimos num termo canônico, a partir de vocabulário versionado. | 1 |
| RF-05 | Relatório: cobertura ponderada por citação e lacunas com prioridade. | 1 |
| RF-06 | CLI `comparar` (tabela e JSON) e `termos` (para conferir a extração). | 1 |
| RF-10 | Descartar ruído de anúncio na extração, a partir de arquivo versionado com motivo. | 1 |
| RF-11 | `termos --com-ruido`: mostrar o que foi descartado e por qual categoria. | 1 |
| RF-07 | Ler currículo em PDF e em `.docx`, além de texto e markdown. | 2 |
| RF-08 | Correspondência por significado com embeddings locais (Ollama), para pegar o que o vocabulário não declarou. | 3 |
| RF-09 | Histórico: comparar duas versões do currículo e mostrar o que mudou na cobertura. | 4 |

## 3. Requisitos não funcionais

| ID | Requisito | Verificação |
|---|---|---|
| RNF-01 | `core/` não faz I/O. | `tests/test_arquitetura.py` |
| RNF-02 | Nada sai da máquina: nenhuma chamada de rede para serviço de terceiro. | ADR 0002 + `tests/test_arquitetura.py` |
| RNF-03 | Currículo e vaga nunca versionados. | `.gitignore` + revisão de commit |
| RNF-04 | A ferramenta não gera texto de currículo. | ADR 0003 |
| RNF-05 | `mypy src` estrito, `ruff check` sem aviso. | CI |

## 4. Cenários de aceite

- **C1 (RF-01):** `"Observabilidade"`, `"observabilidade"` e `"observabilidades"` normalizam para o mesmo termo.
- **C2 (RF-02):** `"de"`, `"the"`, `"com"` não entram como termo.
- **C3 (RF-04):** vaga pede `observability`, currículo diz `monitoramento`, vocabulário declara o grupo → **sem lacuna**.
- **C4 (RF-05):** termo citado 4× na vaga e ausente do currículo → lacuna de prioridade alta.
- **C5 (RF-05):** currículo que cobre tudo → cobertura 100% e nenhuma lacuna.
- **C6 (RF-10):** vaga com benefícios e verbos no infinitivo → nenhum deles vira termo, e a prioridade alta contém só tecnologia.
- **C7 (RF-10):** termo que está no `ruido.yaml` e também num grupo de sinônimo → o grupo vence, e a CLI avisa.
- **C8 (RF-05):** vaga pede a expressão `python sql`, currículo diz `python` e `sql` em frases distintas → **sem lacuna** para a expressão.

## 5. Rastreabilidade

| Requisito | Teste |
|---|---|
| RF-01, RF-02, RF-03 | `tests/test_texto.py` |
| RF-04 | `tests/test_vocabulario.py` |
| RF-05 | `tests/test_cobertura.py` |
| RF-06 | `tests/test_cli.py` |
| RF-07 … RF-09 | `tests/test_fases_seguintes.py` (pendente) |
| RF-10, RF-11 | `tests/test_ruido.py`, `tests/test_cli.py` |
| Calibração (critério de pronto da Fase 1) | `tests/test_calibracao.py`, com vaga sintética em português e em inglês |
| Calibração contra arquivo real (opcional) | `tests/test_calibracao_real.py` |
| RNF-01, RNF-02 | `tests/test_arquitetura.py` |

## 6. Questões decididas

As quatro questões originais foram fechadas em 2026-12-24, depois de calibrar
contra duas vagas reais e um currículo real (ADR 0005). As duas últimas foram
fechadas em 2026-12-25, na calibração da Fase 2 contra três vagas do LinkedIn
(adendo do ADR 0005 e ADR 0007).

| Questão | Decisão |
|---|---|
| **Q1** — plural: stemmer ou regra simples? | Regra simples. A chave não precisa estar certa, precisa ser consistente; o caso temido ("análise") não acontece. **ADR 0004**. |
| **Q2** — repetições para virar expressão | Duas na vaga, uma no currículo. Assimetria deliberada: a vaga repete o que importa, o currículo menciona uma vez e isso já é evidência. |
| **Q3** — importar lista pública de tecnologias? | Não. O valor do vocabulário não são os termos, é o motivo gravado em cada grupo (ADR 0001); lista importada chega sem motivo. |
| **Q4** — cobertura em porcentagem distorce | Duas mudanças: ponderar por citação **e** tirar o ruído de anúncio do denominador. Era o ruído que afundava o número, não a fórmula. **ADR 0005**. |
| **Q5** — número solto como termo | Não era preciso escolher entre `10500.00` e `27001`. O número sai da contagem de termo e **continua na sequência**, onde a expressão se forma: `iso 27001` sobrevive. **ADR 0007**. |
| **Q6** — nome de empresa e topônimo | Categorias no `ruido.yaml` que crescem por vaga lida, com a regra de ouro de que nome que também é produto (`databricks`, `snowflake`, `amazon`) nunca entra. **ADR 0007**. |

### Em aberto

Nenhuma. As questões abertas foram fechadas na calibração de 2026-12-25, contra
o currículo real e três vagas do LinkedIn (ADR 0005 adendo, ADR 0007).
