"""Ruído de anúncio de vaga (ADR 0005).

O que separa `bigquery` de `wellhub` não é o vocabulário de sinônimos — é saber
que um é tecnologia e o outro é benefício. Esse conhecimento cresce a cada vaga
lida, exatamente como os sinônimos, então mora em arquivo versionado com motivo
(a mesma mecânica do ADR 0001), e não numa constante do código.

A distinção com as palavras vazias de `texto.py`: lá é **gramática** (artigo,
preposição, conjunção), que não muda por vaga lida e não é decisão de ninguém.
Aqui é **domínio** — "solucoes" é ruído porque não distingue vaga nenhuma, e
isso é um julgamento que merece ficar registrado com autor e data.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from ats_diff.core.texto import chave, palavras_cruas
from ats_diff.core.vocabulario import Vocabulario
from ats_diff.erros import ErroDeUso

SEM_CATEGORIA = "sem categoria"


class EntradaDeRuidoInvalida(ErroDeUso):
    """Entrada de ruído que não é uma palavra só.

    O descarte acontece palavra a palavra, durante a extração (decisão Q13), então
    uma entrada de duas palavras nunca casaria com nada. Falhar alto na carga é
    melhor que ignorar em silêncio: o arquivo é editado à mão e o erro é de quem
    editou agora, não de quem for depurar o relatório daqui a três vagas.

    É `ErroDeUso` porque quem conserta é quem editou o `ruido.yaml`: a CLI mostra
    a mensagem e para, sem rastro de pilha.
    """


class Ruido:
    """As chaves que não viram termo, e a categoria de cada uma."""

    def __init__(self, grupos: Iterable[tuple[str, Sequence[str]]]) -> None:
        self._categoria: dict[str, str] = {}
        for categoria, termos in grupos:
            for termo in termos:
                self._categoria[_chave_de_palavra(termo)] = categoria

    @classmethod
    def vazio(cls) -> Ruido:
        """Sem nenhum descarte: isola o efeito do ruído no teste."""
        return cls([])

    def contem(self, chave_do_termo: str) -> bool:
        return chave_do_termo in self._categoria

    def categoria(self, chave_do_termo: str) -> str | None:
        """Por que a palavra foi descartada — é o que `termos --com-ruido` mostra."""
        return self._categoria.get(chave_do_termo)

    def conflitos_com(self, vocabulario: Vocabulario) -> tuple[str, ...]:
        """Chaves que estão nos dois arquivos, em ordem estável.

        Acontece quando um termo descartado como genérico vira, meses depois, um
        grupo de sinônimo declarado. Quem resolve é `sem_os_conflitos`; isto aqui
        existe para a CLI poder dizer em voz alta que resolveu (decisão Q14).
        """
        return tuple(sorted(self._categoria.keys() & vocabulario.chaves_declaradas))

    def sem_os_conflitos(self, vocabulario: Vocabulario) -> Ruido:
        """O ruído menos o que o vocabulário declara: o específico vence o genérico."""
        conflitos = set(self.conflitos_com(vocabulario))
        if not conflitos:
            return self
        sobrou = Ruido([])
        sobrou._categoria = {
            chave_do_termo: categoria
            for chave_do_termo, categoria in self._categoria.items()
            if chave_do_termo not in conflitos
        }
        return sobrou

    @property
    def total_de_termos(self) -> int:
        return len(self._categoria)


def _chave_de_palavra(termo: object) -> str:
    """A chave de uma entrada do arquivo, pelo mesmo caminho que o texto percorre."""
    if not isinstance(termo, str):
        # YAML 1.1 lê `off`, `on`, `yes` e `no` como booleano. A entrada chega aqui
        # como `False` e o erro apareceria longe da causa, que é uma aspa faltando.
        raise EntradaDeRuidoInvalida(
            f"{termo!r} não é texto; se a palavra for off/on/yes/no, ponha entre aspas no YAML"
        )
    palavras = palavras_cruas(termo)
    if len(palavras) != 1:
        raise EntradaDeRuidoInvalida(
            f"{termo!r} não é uma palavra só; o descarte de ruído é palavra a palavra"
        )
    return chave(palavras[0])
