# ats-diff

> Compara um currículo com uma vaga e diz **o que falta**: quais termos da vaga não aparecem no currículo, ordenados por quanto a vaga insiste neles. Roda local, sem mandar currículo para serviço de terceiro.

## O problema

Candidatura em vaga que passa por triagem automática (ATS) é filtrada por correspondência de termos antes de qualquer pessoa ler. Ajustar o currículo para cada vaga à mão é lento e impreciso: você acha que cobriu "observabilidade" porque escreveu "monitoramento", e não cobriu.

O `ats-diff` compara os dois textos, normaliza o que é a mesma coisa escrita diferente (acento, plural, maiúscula), e devolve **o que a vaga pede e o currículo não diz**, com prioridade. A decisão de o que incluir continua sendo sua — a ferramenta não escreve currículo nem sugere mentira.

## Formatos aceitos

| Formato | Precisa de extra | Observação |
|---|---|---|
| `.txt`, `.md`, `.markdown`, sem extensão | não | |
| `.docx` | sim | Entra o texto das tabelas; cabeçalho e rodapé ficam de fora |
| `.pdf` | sim | Uma coluna. Em duas colunas a ferramenta **avisa** (ADR 0006) |

PDF e `.docx` ficam num extra opcional porque nem todo uso precisa deles:

```bash
uv sync --extra documentos
```

Arquivo que abre e não produz texto **é erro**, nunca um relatório: PDF
digitalizado, PDF com senha e `.doc` antigo renomeado têm cada um a sua
mensagem, dizendo o que fazer. Cobertura de 100% sobre nada seria a pior saída
que esta ferramenta poderia dar.

## Como rodar

**Pré-requisitos:** Python 3.12+, [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/RafaelPulzi/ats-diff.git
cd ats-diff && uv sync --extra documentos

uv run ats-diff comparar --curriculo meu-cv.pdf --vaga vaga.txt
uv run ats-diff comparar --curriculo meu-cv.pdf --vaga vaga.txt --formato json
uv run ats-diff termos --arquivo vaga.txt              # o que a ferramenta extraiu
uv run ats-diff termos --arquivo vaga.txt --com-ruido  # e o que ela descartou, e por quê
```

Saída típica:

```
cobertura: 45% (ponderada por citação) · 8 de 15 termos da vaga
       Falta no currículo (por prioridade)
┌────────────┬────────────────┬──────────────────┐
│ Prioridade │ Termo          │ Citações na vaga │
├────────────┼────────────────┼──────────────────┤
│ alta       │ airflow        │                3 │
│ alta       │ bigquery       │                3 │
│ media      │ terraform      │                2 │
│ baixa      │ certificacao   │                1 │
│ baixa      │ engenheiro     │                1 │
│ baixa      │ infraestrutura │                1 │
│ baixa      │ modelos        │                1 │
└────────────┴────────────────┴──────────────────┘

2 de prioridade alta
```

Nessa vaga o currículo dizia **monitoramento** e a vaga pedia
**observabilidade** — e por isso ela não aparece na lista. É o caso que motivou
a ferramenta, e quem o resolve é o `vocabulario/`, não uma heurística.

## As duas coisas que fazem o número valer alguma coisa

**Prioridade vem de repetição.** A vaga repete o que importa para ela: três
citações ou mais é alta, duas é média, uma é baixa. É evidência do próprio
texto, não peso inventado.

**Ruído de anúncio sai antes da conta.** Verbo no infinitivo, cabeçalho de
seção, benefício, logística de contrato, prosa institucional e nome de empresa
não são competência de ninguém, e inflavam o denominador: a ferramenta chegou a
relatar 22% para um currículo que atendia a vaga. O que é ruído mora em
`vocabulario/ruido.yaml`, versionado e com o motivo de cada grupo
([ADR 0005](docs/adr/0005-ruido-de-anuncio-versionado.md),
[ADR 0007](docs/adr/0007-nome-proprio-numero-e-url.md)) — e
`termos --com-ruido` mostra o que foi descartado, para o arquivo não virar
caixa-preta.

## Testes

```bash
uv run pytest
uv run ruff check . && uv run mypy src
```

A suíte não usa currículo nem vaga de verdade: os textos são escritos na própria
asserção, e as fixtures de PDF e `.docx` nascem em tempo de execução (RNF-03).

Há uma calibração **opcional** contra arquivo real, que pula sozinha quando a
pasta não existe. Ela afirma invariantes, não números — cobertura depende de
qual vaga está na pasta:

```bash
ATS_DIFF_CALIBRACAO=/caminho/fora/do/repo uv run pytest tests/test_calibracao_real.py
```

A pasta precisa de um `curriculo.<ext>` e ao menos um `vaga-*.<ext>`, e **fora
do repositório**.

## Stack

- **Python 3.12** · **typer** + **rich** · **pydantic** · **pytest** · (Fase 3) **Ollama** com embeddings locais

## Documentação

| Documento | Para que serve |
|---|---|
| [`SPEC.md`](SPEC.md) | O que é comparado, como a prioridade é calculada e as questões |
| [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md) | Normalização, extração, cobertura e por que tudo é puro |
| [`docs/LEVANTAMENTO.md`](docs/LEVANTAMENTO.md) | Ferramentas, modelo local, conhecimento |
| [`docs/PASSO-A-PASSO.md`](docs/PASSO-A-PASSO.md) | Fases, com critério de pronto |
| [`docs/ARQUIVOS.md`](docs/ARQUIVOS.md) | Cada arquivo e por que existe |
| [`docs/adr/`](docs/adr/) | Decisões, com a alternativa recusada e o motivo |
| [`GLOSSARY.md`](GLOSSARY.md) | O vocabulário do domínio: qual palavra vence quando duas competem |

## Git e segurança

- **Currículo e vaga não entram no repositório.** `curriculos/` e `vagas/` estão no `.gitignore`; os testes usam textos escritos na própria asserção.
- Tudo roda local (ADR 0002): currículo tem nome, telefone e histórico — não é dado para enviar a serviço de terceiro.
- Commits: `feat(core): normalização remove acento e plural`, `feat(cobertura): prioridade por frequência na vaga`.

## Histórias de uso

### Narrativa pessoal

Eu reescrevia o currículo para cada vaga no escuro. Fiz uma ferramenta que compara os dois textos e me diz exatamente quais termos a vaga repete e o meu currículo não menciona — e a normalização resolve o caso que mais me pegava: eu escrevia "monitoramento", a vaga pedia "observabilidade", e eu achava que estava coberto. Roda local, porque currículo é dado pessoal e eu não ia mandar o meu para uma API de terceiro para economizar meia hora.

### Uso em larga escala

É análise de lacuna entre dois corpos de texto com vocabulário controlado — o mesmo problema de casar requisito de edital com proposta, cláusula de contrato com política interna, ou chamado de suporte com base de conhecimento. A parte que decide o resultado é sempre a mesma: normalização consistente, vocabulário de sinônimos versionado e prioridade por evidência, em vez de uma nota única que ninguém sabe explicar.

## Origem

Projeção N5 da fusão do vault PARA (`D:\Life Organization\05 - PARA Method\05 - Projetos\02Medium\🟡 N5 - ATS Resume Diff.md`).
