"""Vocabulário de sinônimos (RF-04, ADR 0001).

Recebe os grupos já carregados; quem lê o YAML é o adaptador. O primeiro termo de
cada grupo é o canônico, e é a forma dele — como foi escrita no arquivo — que o
relatório mostra.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from ats_diff.core.texto import normalizar, termos_de


def chave_de_expressao(termo: str) -> str:
    """Chave de comparação de um termo que pode ter mais de uma palavra.

    Usa a mesma extração do texto, inclusive o descarte de palavra vazia: senão o
    grupo "infraestrutura como codigo" nunca casaria com a expressão extraída da
    vaga, que não guarda o "como".
    """
    return " ".join(termos_de(termo))


class Vocabulario:
    def __init__(self, grupos: Iterable[Sequence[str]]) -> None:
        self._canonico: dict[str, str] = {}
        self._exibicao: dict[str, str] = {}
        for grupo in grupos:
            if not grupo:
                continue
            canonico = chave_de_expressao(grupo[0])
            self._exibicao[canonico] = normalizar(grupo[0])
            for termo in grupo:
                self._canonico[chave_de_expressao(termo)] = canonico

    @classmethod
    def vazio(cls) -> Vocabulario:
        """Vocabulário sem nenhum grupo: útil para isolar o efeito dos sinônimos no teste."""
        return cls([])

    def canonizar(self, termo: str) -> str:
        """Devolve a chave canônica, ou a própria quando ela não está em grupo nenhum."""
        return self._canonico.get(termo, termo)

    def exibicao(self, canonico: str) -> str | None:
        """Como mostrar o canônico, quando ele vem de um grupo declarado."""
        return self._exibicao.get(canonico)

    @property
    def chaves_declaradas(self) -> frozenset[str]:
        """Toda chave que algum grupo nomeia — inclusive a canônica.

        Serve para o ruído saber de que ele tem que abrir mão: declaração
        explícita de sinônimo vence exclusão genérica por ruído (decisão Q14).
        """
        return frozenset(self._canonico)

    @property
    def total_de_termos(self) -> int:
        return len(self._canonico)
