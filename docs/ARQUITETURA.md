# Arquitetura — ats-diff

## 1. As quatro etapas

```
texto bruto ──normalizar──▶ termos ──vocabulário──▶ termos canônicos ──comparar──▶ relatório
  (currículo)       │                               (sinônimos colapsados)         cobertura
  (vaga)            │                                                             + lacunas
                 ruído de anúncio
            (verbo, cabeçalho, benefício)
```

O descarte de ruído acontece **na normalização**, não no relatório: palavra que
não é termo não pode entrar no denominador da cobertura (ADR 0005).

Cada etapa é uma função pura. Erro de resultado é sempre localizável numa delas, e cada uma tem teste próprio.

O que o adaptador não consegue entregar inteiro, ele **declara**: `avisos_de`
devolve o que o relatório precisa dizer sobre a própria extração — hoje, o indício
de PDF em duas colunas (ADR 0006). Fica fora de `ler_texto`, porque é informação
sobre a extração, não sobre o conteúdo.

## 2. Camadas

```
src/ats_diff/
  core/
    texto.py        normalização, palavras vazias gramaticais, termos e expressões
    ruido.py        ruído de anúncio → o que não vira termo
    vocabulario.py  grupos de sinônimos → termo canônico
    cobertura.py    comparação, cobertura ponderada e lacuna com prioridade
  adaptadores/
    leitor.py       texto, markdown, PDF e docx  ← o único I/O
    documentos.py   PDF e docx, com dependência opcional
    colunas.py      indício de extração em duas colunas → aviso (ADR 0006)
    erros.py        erros de leitura, nomeados pela causa
    semantica.py    embeddings locais (Fase 3)
  cli.py
vocabulario/
  tecnologias.yaml  os grupos de sinônimos, versionados e com motivo
  ruido.yaml        o que não é termo, por categoria e com motivo
```

## 3. Por que o vocabulário é arquivo, não código

Porque ele cresce a cada vaga lida, e cada grupo novo é uma decisão: "observabilidade" e "monitoramento" são a mesma coisa para efeito de triagem? Em arquivo versionado, a decisão fica no histórico com o motivo. Em `if` espalhado no código, não fica.

## 4. Decisões

| ADR | Decisão |
|---|---|
| [0001](adr/0001-vocabulario-versionado.md) | Sinônimos em arquivo versionado, não no código |
| [0002](adr/0002-tudo-local.md) | Nada sai da máquina |
| [0003](adr/0003-aponta-lacuna-nao-escreve-curriculo.md) | A ferramenta aponta lacuna; não escreve currículo |
| [0004](adr/0004-sem-stemmer.md) | Plural por regra simples; a chave precisa ser consistente, não correta |
| [0005](adr/0005-ruido-de-anuncio-versionado.md) | Ruído de anúncio em arquivo versionado, descartado na extração |
| [0006](adr/0006-aviso-de-duas-colunas.md) | PDF de duas colunas: avisar sobre o limite, não reconstruir a ordem de leitura |
| [0007](adr/0007-nome-proprio-numero-e-url.md) | Nome próprio, número e URL: onde a lista curada para e onde vira regra (fecha a Q5) |
