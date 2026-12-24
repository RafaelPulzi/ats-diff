"""Correspondência por significado (RF-08). Fase 3.

Local, pelo Ollama (ADR 0002). O papel dela é **sugerir** grupo de sinônimo que o
vocabulário não declarou — a decisão de incluir continua sendo de quem lê (ADR 0001).
"""

from __future__ import annotations


def pares_semelhantes(
    termos_da_vaga: list[str], termos_do_curriculo: list[str]
) -> list[tuple[str, str, float]]:
    """Fase 3: embeddings locais e similaridade de cosseno acima de um limiar.

    Devolve (termo da vaga, termo do currículo, similaridade) para revisão humana,
    não para colapsar automaticamente.
    """
    raise NotImplementedError("Fase 3 — ver docs/PASSO-A-PASSO.md")
