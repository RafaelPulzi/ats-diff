# ats-diff

> Compara um currículo com uma vaga e diz **o que falta**: quais termos da vaga não aparecem no currículo, ordenados por quanto a vaga insiste neles. Roda local, sem mandar currículo para serviço de terceiro.

## O problema

Candidatura em vaga que passa por triagem automática (ATS) é filtrada por correspondência de termos antes de qualquer pessoa ler. Ajustar o currículo para cada vaga à mão é lento e impreciso: você acha que cobriu "observabilidade" porque escreveu "monitoramento", e não cobriu.

O `ats-diff` compara os dois textos, normaliza o que é a mesma coisa escrita diferente (acento, plural, maiúscula), e devolve **o que a vaga pede e o currículo não diz**, com prioridade. A decisão de o que incluir continua sendo sua — a ferramenta não escreve currículo nem sugere mentira.

## Como rodar

**Pré-requisitos:** Python 3.12+, [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/RafaelPulzi/ats-diff.git
cd ats-diff && uv sync

uv run ats-diff comparar --curriculo meu-cv.md --vaga vaga.txt
uv run ats-diff comparar --curriculo meu-cv.md --vaga vaga.txt --formato json
uv run ats-diff termos --arquivo vaga.txt        # o que a ferramenta extraiu, para conferir
```

Saída típica:

```
cobertura: 72% (18 de 25 termos da vaga)

falta (por prioridade)
  alta    kubernetes            citado 4× na vaga
  alta    observabilidade       citado 3× na vaga
  media   terraform             citado 2× na vaga
  baixa   grafana               citado 1× na vaga
```

## Testes

```bash
uv run pytest
uv run ruff check . && uv run mypy src
```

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
| [`docs/adr/`](docs/adr/) | Decisões |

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
