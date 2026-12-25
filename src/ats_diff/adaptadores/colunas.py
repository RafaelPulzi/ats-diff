"""Indício de extração em duas colunas (ADR 0006, Fase 2).

PDF de duas colunas faz o extrator intercalar as linhas das duas, e o estrago é
**assimétrico**: o termo de palavra solta sobrevive — `delta` e `lake` continuam
no texto —, mas a expressão de duas e três palavras morre, porque `delta lake`
deixa de ser adjacente. Como a cobertura conta as duas coisas, o relatório sai
parcialmente certo e parcialmente mentiroso, sem nada na saída denunciando qual
parte é qual.

Esta função **não conserta nada**. Reconstruir a ordem de leitura por coordenada
é outro projeto; o que cabe aqui é avisar, e o ADR 0006 registra por quê.

Puro de propósito: recebe texto e devolve veredito. Quem abre o arquivo é
`documentos.py`. Fica nos adaptadores, e não em `core/`, porque calha de página é
conhecimento sobre o formato PDF, não sobre comparação de currículo — `core/`
não sabe de onde o texto veio, e não pode passar a saber.
"""

from __future__ import annotations

import re

# A calha: um vão horizontal largo com texto dos dois lados. Seis espaços porque
# alinhamento de uma coluna só (indentação, tabulação de item) não chega lá, e
# calha de verdade passa de quarenta.
CALHA = re.compile(r"\S {6,}(\S.*)$")
PALAVRA_QUALQUER = re.compile(r"\w+")

# Palavras do lado direito para a linha contar. Data alinhada à direita
# ("2020 - 2023"), número de página e marcador de item também abrem um vão
# enorme, e são decoração de **uma** coluna: não intercalam frase com frase.
# Abaixo de três palavras não há expressão de três a ser destruída.
PALAVRAS_MINIMAS_A_DIREITA = 3

# Duas guardas contra falso positivo, e as duas precisam passar. O mínimo
# absoluto impede que um documento de três linhas vire "duas colunas" por uma
# linha só; a proporção impede que um punhado de linhas decoradas no meio de um
# currículo de uma coluna dispare o aviso.
LINHAS_MINIMAS = 3
PROPORCAO_MINIMA = 0.3


def linhas_intercaladas(texto_alinhado: str) -> int:
    """Quantas linhas têm frase dos dois lados de uma calha.

    Recebe o texto **com o alinhamento horizontal preservado** — é nele que a
    calha existe. No texto cru da extração normal as duas colunas chegam coladas
    por um espaço só, indistinguíveis de uma frase comum: é por isso que a
    detecção precisa de uma segunda extração, e não dá para fazer sobre o texto
    que o relatório já usa.
    """
    return sum(
        1
        for linha in texto_alinhado.splitlines()
        if _tem_frase_a_direita_da_calha(linha)
    )


def _tem_frase_a_direita_da_calha(linha: str) -> bool:
    direita = CALHA.search(linha)
    if direita is None:
        return False
    return len(PALAVRA_QUALQUER.findall(direita.group(1))) >= PALAVRAS_MINIMAS_A_DIREITA


def indicio_de_duas_colunas(texto_alinhado: str) -> bool:
    """Verdadeiro quando a extração parece ter intercalado duas colunas.

    **Indício, não diagnóstico.** O nome é literal: a função responde "parece", e
    a ferramenta responde avisando, não recusando nem corrigindo.
    """
    linhas = [linha for linha in texto_alinhado.splitlines() if linha.strip()]
    if not linhas:
        return False
    intercaladas = linhas_intercaladas(texto_alinhado)
    return (
        intercaladas >= LINHAS_MINIMAS
        and intercaladas / len(linhas) >= PROPORCAO_MINIMA
    )


def aviso_de_duas_colunas(nome: str) -> str:
    """A frase que a CLI mostra. Diz o que caiu, o que ficou de pé e como conferir.

    Nomear o que **continua válido** é metade do aviso: um aviso que só diz
    "pode estar errado" faria a pessoa descartar um relatório cuja maior parte
    está certa.
    """
    return (
        f"{nome} parece ter sido extraído em duas colunas, com as linhas das duas intercaladas. "
        "Os termos de palavra solta continuam valendo; as expressões de duas e três palavras, "
        f"não — confira com `ats-diff termos --arquivo {nome}` (ADR 0006)"
    )
