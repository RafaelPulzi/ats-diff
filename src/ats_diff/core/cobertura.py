"""Comparação e relatório (RF-05).

A prioridade vem de quantas vezes a vaga cita o termo: a vaga repete o que
importa para ela, e isso é evidência melhor que qualquer peso inventado.

A cobertura é **ponderada por citação** (decisão Q6/Q17), e pela mesma razão:
contar termo tratava "wellhub" e "bigquery" como iguais, e uma vaga verbosa
afundava o número sozinha. Numerador e denominador em citações, sobre os termos
que sobraram depois do descarte de ruído (ADR 0005).

A comparação roda sobre chaves (ver `texto.chave`); o que aparece no relatório é
a forma como a vaga escreveu — mandar a pessoa procurar "kubernete" no currículo
seria inútil.
"""

from __future__ import annotations

from collections import Counter
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from ats_diff.core.ruido import Ruido
from ats_diff.core.texto import (
    contar_termos,
    expressoes_frequentes,
    formas_de,
    formas_de_expressao,
)
from ats_diff.core.vocabulario import Vocabulario

CITACOES_PARA_ALTA = 3
CITACOES_PARA_MEDIA = 2


class Prioridade(StrEnum):
    ALTA = "alta"
    MEDIA = "media"
    BAIXA = "baixa"

    @classmethod
    def de_citacoes(cls, citacoes: int) -> Prioridade:
        if citacoes >= CITACOES_PARA_ALTA:
            return cls.ALTA
        if citacoes == CITACOES_PARA_MEDIA:
            return cls.MEDIA
        return cls.BAIXA


class Lacuna(BaseModel):
    model_config = ConfigDict(frozen=True)

    termo: str
    """A forma legível, como a vaga ou o vocabulário escreveu."""
    citacoes_na_vaga: int
    prioridade: Prioridade


class Relatorio(BaseModel):
    model_config = ConfigDict(frozen=True)

    termos_da_vaga: int
    termos_cobertos: int
    citacoes_da_vaga: int
    citacoes_cobertas: int
    lacunas: tuple[Lacuna, ...]
    conflitos_de_vocabulario: tuple[str, ...] = ()
    """Chaves que estavam no ruído e no vocabulário; o vocabulário venceu (Q14)."""

    @property
    def cobertura(self) -> float:
        """Porcentagem de 0 a 100, ponderada por citação na vaga."""
        if self.citacoes_da_vaga == 0:
            return 100.0
        return 100.0 * self.citacoes_cobertas / self.citacoes_da_vaga

    @property
    def lacunas_altas(self) -> tuple[Lacuna, ...]:
        return tuple(lacuna for lacuna in self.lacunas if lacuna.prioridade is Prioridade.ALTA)


def comparar(
    curriculo: str,
    vaga: str,
    vocabulario: Vocabulario | None = None,
    ruido: Ruido | None = None,
) -> Relatorio:
    """O que a vaga pede e o currículo não diz."""
    vocabulario = vocabulario or Vocabulario.vazio()
    ruido = ruido or Ruido.vazio()
    # O aviso é lido por gente: mostra a forma declarada no vocabulário, não a
    # chave de comparação — ninguém vai procurar "kubernete" no ruido.yaml.
    conflitos = tuple(
        vocabulario.exibicao(vocabulario.canonizar(chave_em_conflito)) or chave_em_conflito
        for chave_em_conflito in ruido.conflitos_com(vocabulario)
    )
    ruido = ruido.sem_os_conflitos(vocabulario)

    palavras_da_vaga = _canonizar(contar_termos(vaga, ruido), vocabulario)
    expressoes_da_vaga = _canonizar(expressoes_frequentes(vaga, ruido=ruido), vocabulario)

    palavras_do_curriculo = set(_canonizar(contar_termos(curriculo, ruido), vocabulario))
    do_curriculo = palavras_do_curriculo | set(
        _canonizar(expressoes_frequentes(curriculo, minimo=1, ruido=ruido), vocabulario)
    )

    como_a_vaga_escreveu = formas_de(vaga, ruido) | formas_de_expressao(vaga, ruido)
    da_vaga = palavras_da_vaga + expressoes_da_vaga

    lacunas = [
        Lacuna(
            termo=vocabulario.exibicao(chave_canonica)
            or como_a_vaga_escreveu.get(chave_canonica, chave_canonica),
            citacoes_na_vaga=citacoes,
            prioridade=Prioridade.de_citacoes(citacoes),
        )
        for chave_canonica, citacoes in da_vaga.items()
        if chave_canonica not in do_curriculo
        and not _coberta_pelas_partes(chave_canonica, palavras_do_curriculo)
    ]
    # Mais citado primeiro; empate resolvido em ordem alfabética para a saída ser estável.
    lacunas.sort(key=lambda lacuna: (-lacuna.citacoes_na_vaga, lacuna.termo))

    citacoes_em_falta = sum(lacuna.citacoes_na_vaga for lacuna in lacunas)
    citacoes_da_vaga = sum(da_vaga.values())

    return Relatorio(
        termos_da_vaga=len(da_vaga),
        termos_cobertos=len(da_vaga) - len(lacunas),
        citacoes_da_vaga=citacoes_da_vaga,
        citacoes_cobertas=citacoes_da_vaga - citacoes_em_falta,
        lacunas=tuple(lacunas),
        conflitos_de_vocabulario=conflitos,
    )


def _coberta_pelas_partes(chave_canonica: str, palavras_do_curriculo: set[str]) -> bool:
    """Expressão cujas palavras o currículo já diz, todas, não é lacuna (decisão Q10).

    A vaga escreve "Python & SQL" e o currículo diz Python e SQL em frases
    distintas: cobrar a colocação exata seria pedir que a pessoa copiasse a
    frase da vaga para o currículo, e é disso que o ADR 0003 se afasta.
    """
    partes = chave_canonica.split(" ")
    return len(partes) > 1 and all(parte in palavras_do_curriculo for parte in partes)


def _canonizar(contagem: Counter[str], vocabulario: Vocabulario) -> Counter[str]:
    """Soma as contagens das chaves que colapsam na mesma canônica."""
    canonizada: Counter[str] = Counter()
    for termo, vezes in contagem.items():
        canonizada[vocabulario.canonizar(termo)] += vezes
    return canonizada
