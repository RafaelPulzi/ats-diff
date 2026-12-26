# Mapa de arquivos — ats-diff

Cada arquivo e pasta deste repositório, com o motivo de existir. Se você abriu um
arquivo e não sabe por que ele está aqui, a resposta tem que estar nesta página.

> [!important] Regra de manutenção
> Arquivo novo entra nesta tabela **no mesmo commit** em que é criado. Arquivo
> removido sai daqui no mesmo commit. Um mapa desatualizado é pior que nenhum,
> porque ensina errado.

## Árvore

```
N05-ats-diff/
├── docs/
│   ├── adr/
│   │   ├── 0001-vocabulario-versionado.md
│   │   ├── 0002-tudo-local.md
│   │   ├── 0003-aponta-lacuna-nao-escreve-curriculo.md
│   │   ├── 0004-sem-stemmer.md
│   │   ├── 0005-ruido-de-anuncio-versionado.md
│   │   ├── 0006-aviso-de-duas-colunas.md
│   │   └── 0007-nome-proprio-numero-e-url.md
│   ├── agents/
│   │   ├── domain.md
│   │   ├── issue-tracker.md
│   │   └── triage-labels.md
│   ├── ARQUITETURA.md
│   ├── ARQUIVOS.md
│   ├── LEVANTAMENTO.md
│   └── PASSO-A-PASSO.md
├── src/
│   └── ats_diff/
│       ├── adaptadores/
│       │   ├── __init__.py
│       │   ├── colunas.py
│       │   ├── documentos.py
│       │   ├── erros.py
│       │   ├── leitor.py
│       │   └── semantica.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── cobertura.py
│       │   ├── ruido.py
│       │   ├── texto.py
│       │   └── vocabulario.py
│       ├── __init__.py
│       ├── cli.py
│       └── erros.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_arquitetura.py
│   ├── test_calibracao.py
│   ├── test_calibracao_real.py
│   ├── test_cli.py
│   ├── test_cobertura.py
│   ├── test_colunas.py
│   ├── test_documentos.py
│   ├── test_erros_de_leitura.py
│   ├── test_fases_seguintes.py
│   ├── test_leitor.py
│   ├── test_pdf.py
│   ├── test_ruido.py
│   ├── pdf_minimo.py
│   ├── test_texto.py
│   └── test_vocabulario.py
├── vocabulario/
│   ├── ruido.yaml
│   └── tecnologias.yaml
├── .editorconfig
├── GLOSSARY.md
├── .gitignore
├── CLAUDE.md
├── pyproject.toml
├── README.md
├── SPEC.md
└── uv.lock
```

## Arquivo por arquivo

### Raiz do repositório

| Arquivo | O que é e por que existe |
|---|---|
| `.editorconfig` | Padroniza encoding, fim de linha e indentação entre editores (VS Code, JetBrains, Vim) para o diff não sujar por espaço. |
| `.gitignore` | O que nunca vai para o Git: ambiente virtual, caches e — principalmente — currículo e vaga. |
| `GLOSSARY.md` | O vocabulário do domínio: quando duas palavras competem pelo mesmo conceito, diz qual vence. Sem implementação. |
| `CLAUDE.md` | Instruções operacionais para o agente: ordem de leitura, fase atual, os limites éticos e documentação obrigatória. |
| `pyproject.toml` | Metadados, dependências, ponto de entrada e configuração de ruff, mypy e pytest. |
| `README.md` | Porta de entrada: o que o ats-diff faz, como rodar, documentos e narrativas de valor. |
| `SPEC.md` | Especificação: o que é comparado, normalização, cálculo de prioridade, requisitos não funcionais, cenários e questões. |
| `uv.lock` | Versões exatas de toda a árvore de dependências; é o que torna o ambiente reproduzível. |

### `docs/`

| Arquivo | O que é e por que existe |
|---|---|
| `ARQUITETURA.md` | Arquitetura: as quatro etapas puras, o vocabulário versionado e os adaptadores de leitura. |
| `ARQUIVOS.md` | Este mapa. Explica cada arquivo e pasta do repositório; todo arquivo novo entra aqui no mesmo commit. |
| `LEVANTAMENTO.md` | Inventário: ferramentas, modelo local, conhecimento por fase, riscos e custos. |
| `PASSO-A-PASSO.md` | Plano de execução em fases, com comandos, critério de pronto e commits sugeridos. |

### `docs/agents/`

Configuração que as skills de engenharia leem antes de agir: onde ficam as issues,
qual o vocabulário de triagem e onde mora o domínio. Gerado por
`/setup-matt-pocock-skills`; editável à mão depois.

| Arquivo | O que é e por que existe |
|---|---|
| `domain.md` | Diz às skills para ler `GLOSSARY.md` e as ADRs antes de explorar, e para usar o vocabulário do glossário na saída. |
| `issue-tracker.md` | Diz que as issues vivem nas GitHub Issues deste repositório, e os comandos `gh` de cada operação. |
| `triage-labels.md` | Mapeia os cinco papéis canônicos de triagem para os rótulos usados aqui — que são os mesmos nomes. |

### `docs/adr/`

| Arquivo | O que é e por que existe |
|---|---|
| `0001-vocabulario-versionado.md` | ADR 0001 — os grupos de sinônimos ficam em arquivo versionado, com o motivo de cada decisão. |
| `0002-tudo-local.md` | ADR 0002 — nada sai da máquina; o currículo não vai para serviço de terceiro. |
| `0003-aponta-lacuna-nao-escreve-curriculo.md` | ADR 0003 — a ferramenta aponta a lacuna e para aí; não escreve currículo nem sugere termo como experiência. |
| `0004-sem-stemmer.md` | ADR 0004 — a redução de plural fica na regra simples; a chave não precisa estar certa, precisa ser consistente. |
| `0005-ruido-de-anuncio-versionado.md` | ADR 0005 — o ruído de anúncio sai na extração, a partir de arquivo versionado com motivo; é o que destravou a calibração da Fase 1. |
| `0007-nome-proprio-numero-e-url.md` | ADR 0007 — número puro sai da contagem mas continua formando expressão; resto de URL sai na tokenização; nome de empresa e topônimo entram em categorias do `ruido.yaml` que nunca ficam completas. Fecha a questão Q5. |
| `0006-aviso-de-duas-colunas.md` | ADR 0006 — PDF de duas colunas intercala as linhas e mata a expressão; a ferramenta avisa e segue, porque reconstruir a ordem de leitura por coordenada é outro projeto. |

### `src/ats_diff/`

O pacote: núcleo puro, adaptadores de leitura e CLI.

| Arquivo | O que é e por que existe |
|---|---|
| `__init__.py` | Marca o pacote e fixa a versão exposta. |
| `cli.py` | A CLI: `comparar` (tabela ou JSON) e `termos` para conferir a extração (RF-06), com a fronteira que transforma erro de uso numa linha em vez de rastro de pilha. |
| `erros.py` | O tipo-raiz `ErroDeUso`: problema no que foi dado à ferramenta, não defeito dela. A CLI captura ele, e não uma lista de subclasses, para que leitor novo não exija editar a fronteira. |

### `src/ats_diff/adaptadores/`

Adaptadores: leitura de arquivo e, na Fase 3, embeddings locais. Só aqui entra I/O.

| Arquivo | O que é e por que existe |
|---|---|
| `__init__.py` | Marca o pacote de adaptadores. |
| `colunas.py` | A heurística da calha: diz se a extração parece ter intercalado duas colunas, e monta o aviso (ADR 0006). Puro — quem abre o arquivo é `documentos.py`. Fica nos adaptadores porque calha é conhecimento sobre PDF, não sobre comparação. |
| `documentos.py` | Lê `.docx` e PDF, com importação tardia da dependência opcional. Fora de `leitor.py` para o despacho continuar sendo uma tabela curta. Também faz a segunda extração, em modo alinhado, que alimenta o detector de colunas. |
| `erros.py` | Os erros dos adaptadores, nomeados pela causa provável. Todos descendem de `ErroDeUso`. |
| `leitor.py` | Despacha por extensão — texto, markdown, `.docx` e PDF — e carrega os dois vocabulários do YAML, sinônimos e ruído. Guarda também `DETECTORES`, a tabela de avisos de extração por formato (ADR 0006). |
| `semantica.py` | Correspondência por significado com embeddings locais pelo Ollama (RF-08). Fase 3. |

### `src/ats_diff/core/`

Núcleo puro: texto, vocabulário e cobertura. Nada aqui faz I/O (RNF-01).

| Arquivo | O que é e por que existe |
|---|---|
| `__init__.py` | Reexporta o núcleo num único ponto de importação. |
| `cobertura.py` | Compara currículo e vaga e monta o relatório: cobertura ponderada por citação e lacunas com prioridade, exibindo a forma original do termo (RF-05). |
| `ruido.py` | Aplica o ruído de anúncio: quais chaves não viram termo, por qual categoria, e de quais o vocabulário de sinônimos o faz abrir mão (ADR 0005). |
| `texto.py` | Normalização, chave de comparação e extração de termos e expressões, separando o que se compara do que se exibe (RF-01 a RF-03). |
| `vocabulario.py` | Aplica os grupos de sinônimos, colapsando cada chave na canônica, e guarda como o canônico é exibido (RF-04, ADR 0001). |

### `tests/`

Testes. O núcleo é testado com textos escritos na própria asserção (RNF-01, RNF-03).

| Arquivo | O que é e por que existe |
|---|---|
| `__init__.py` | Marca o pacote de testes para o pytest resolver os módulos irmãos. |
| `conftest.py` | Define o marcador `pendente`, o vocabulário de referência dos testes e o ruído lido do arquivo real do repositório. |
| `test_calibracao.py` | O critério de pronto da Fase 1: uma vaga sintética que imita vaga real prova que as lacunas de prioridade alta são tecnologia, e não verbo nem benefício (ADR 0005). |
| `test_calibracao_real.py` | Calibração **opcional** contra currículo e vaga reais, apontados por `ATS_DIFF_CALIBRACAO`: pula inteiro sem a variável (RNF-03). Afirma invariantes, não números — cobertura depende de qual vaga está na pasta. |
| `test_arquitetura.py` | Trava duas regras: núcleo sem I/O (RNF-01) e nenhum cliente HTTP no projeto (RNF-02, ADR 0002). |
| `test_cli.py` | Especificação da CLI: `comparar` em tabela e JSON e `termos` (RF-06). |
| `test_cobertura.py` | Especificação do relatório: cobertura, lacuna, prioridade e o efeito do vocabulário (RF-05, cenários C3 a C5). |
| `test_colunas.py` | Especificação do aviso de duas colunas: a heurística, o estrago que ela denuncia, e — o que mais importa — os falsos positivos que ela não pode dar, como data alinhada à direita (ADR 0006). |
| `test_documentos.py` | Especificação da leitura de `.docx`: ordem do documento, tabela, tabela aninhada, cabeçalho de fora e dependência ausente. Fixtures geradas em tempo de execução (RNF-03). |
| `test_erros_de_leitura.py` | A garantia de que nada sem texto vira relatório: PDF digitalizado, PDF com senha, `.doc` renomeado, arquivo truncado. Cobertura de 100% sobre nada é pior que um erro. |
| `test_pdf.py` | Especificação da leitura de PDF de uma coluna: várias páginas na ordem, adjacência preservada, espaçamento irregular que não altera os termos, e PDF que não abre. |
| `pdf_minimo.py` | Escreve um PDF mínimo à mão, para a fixture nascer em tempo de execução sem dependência de geração (RNF-03, e o `.gitignore` proíbe `*.pdf`). Gera uma coluna, palavra a palavra e duas colunas intercaladas. Não é código de produção. |
| `test_fases_seguintes.py` | Especificação executável das fases 3 e 4: correspondência por significado e histórico entre versões. Pendente. |
| `test_leitor.py` | Especificação do adaptador de leitura: despacho por extensão, formatos aceitos vindos da tabela e um erro nomeado por causa provável. |
| `test_ruido.py` | Especificação do ruído de anúncio: descarte na extração, janela de inspeção, categoria e a precedência do vocabulário (ADR 0005). |
| `test_texto.py` | Especificação da normalização, da chave de comparação e da extração — inclusive o que a chave deliberadamente NÃO tenta fazer (RF-01 a RF-03, cenários C1 e C2). |
| `test_vocabulario.py` | Especificação do vocabulário: termo em grupo colapsa no canônico, termo fora fica como está (RF-04). |

### `vocabulario/`

As duas decisões versionadas sobre vocabulário: o que é equivalente (ADR 0001) e o
que não é termo (ADR 0005). Ambas crescem uma linha por vaga lida, com motivo.

| Arquivo | O que é e por que existe |
|---|---|
| `ruido.yaml` | O ruído de anúncio por categoria — verbo, cabeçalho, benefício, logística, prosa — cada grupo com o motivo do descarte. |
| `tecnologias.yaml` | Grupos de termos equivalentes para efeito de triagem, cada um com o motivo registrado. |

### Outras pastas

Pastas que agrupam subpastas ou que ainda não existem no disco (marcadas como *prevista* na árvore — nascem na fase do PASSO-A-PASSO indicada).

| Pasta | Para que serve |
|---|---|
| `src/` | Código-fonte, em layout `src` para o pacote instalado ser o testado. |
