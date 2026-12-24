"""Erros que a pessoa causou e pode consertar.

Existe um tipo-raiz só, `ErroDeUso`, por um motivo prático: a CLI captura **ele**,
não uma lista de subclasses. Formato novo, leitor novo e validação nova entram
como subclasse e a fronteira de erro não precisa ser editada para acompanhar —
foi para evitar isso que ela nasceu.

A distinção que o tipo faz: `ErroDeUso` é problema no arquivo, no caminho ou na
configuração que a pessoa escreveu, e a resposta certa é uma frase dizendo o que
fazer. Qualquer outra exceção é defeito do programa, e aí o rastro de pilha é
informação útil — essa continua subindo.

Sem dependência nenhuma, de propósito: `core/` pode importar daqui sem violar o
RNF-01.
"""

from __future__ import annotations


class ErroDeUso(Exception):
    """Problema no que foi dado à ferramenta, não defeito dela.

    A mensagem é lida por gente, na saída da CLI, sem rastro de pilha. Escreva-a
    dizendo **o que fazer**, não só o que está errado.
    """
