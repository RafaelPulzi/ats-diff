"""Especificação do ruído de anúncio (ADR 0005, decisões Q13 a Q16)."""

from __future__ import annotations

import pytest

from ats_diff.core import (
    EntradaDeRuidoInvalida,
    Ruido,
    Vocabulario,
    contar_termos,
    palavras_de,
    palavras_descartadas,
)


def test_palavra_de_ruido_nao_vira_termo(ruido: Ruido) -> None:
    extraidas = palavras_de("desenvolver pipelines com wellhub e airflow", ruido)
    assert "desenvolver" not in extraidas
    assert "wellhub" not in extraidas
    assert "airflow" in extraidas


def test_descarte_e_na_extracao_entao_sai_do_denominador(ruido: Ruido) -> None:
    """Decisão Q13: ruído fora do denominador, senão a cobertura segue diluída."""
    texto = "desenvolver wellhub airflow"
    assert sum(contar_termos(texto).values()) == 3
    assert sum(contar_termos(texto, ruido).values()) == 1


def test_o_que_foi_descartado_continua_inspecionavel(ruido: Ruido) -> None:
    """Sem esta janela o arquivo de ruído vira caixa-preta — é o que `--com-ruido` mostra."""
    descartadas = palavras_descartadas("desenvolver e desenvolver o wellhub", ruido)
    assert descartadas["desenvolver"] == 2
    assert descartadas["wellhub"] == 1


def test_categoria_explica_o_descarte(ruido: Ruido) -> None:
    assert ruido.categoria("desenvolver") == "verbo de anuncio"
    assert ruido.categoria("airflow") is None


def test_vocabulario_declarado_vence_o_ruido() -> None:
    """Decisão Q14: o específico vence o genérico, e o conflito é dito em voz alta."""
    ruido = Ruido([("generico de triagem", ["arquitetura"])])
    vocabulario = Vocabulario([["arquitetura", "architecture"]])

    assert ruido.conflitos_com(vocabulario) == ("arquitetura",)
    resolvido = ruido.sem_os_conflitos(vocabulario)
    assert not resolvido.contem("arquitetura")
    assert "arquitetura" in palavras_de("arquitetura de dados", resolvido)


def test_sem_conflito_o_ruido_fica_intacto(ruido: Ruido, vocabulario: Vocabulario) -> None:
    assert ruido.conflitos_com(vocabulario) == ()
    assert ruido.sem_os_conflitos(vocabulario) is ruido


def test_entrada_de_duas_palavras_falha_na_carga() -> None:
    """Falhar alto: o descarte é palavra a palavra, então a entrada nunca casaria."""
    with pytest.raises(EntradaDeRuidoInvalida, match="palavra"):
        Ruido([("beneficio", ["vale refeicao"])])


def test_entrada_que_o_yaml_leu_como_booleano_falha_com_dica() -> None:
    """`off` sem aspas vira `False` em YAML 1.1; o erro tem que apontar a aspa."""
    with pytest.raises(EntradaDeRuidoInvalida, match="aspas"):
        Ruido([("beneficio", [False])])  # type: ignore[list-item]


def test_ruido_vazio_nao_descarta_nada() -> None:
    assert palavras_de("desenvolver wellhub", Ruido.vazio()) == ["desenvolver", "wellhub"]
