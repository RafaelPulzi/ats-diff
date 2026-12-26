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
from tests.conftest import PASTA_DE_VOCABULARIO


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


def test_nenhuma_palavra_vazia_gramatical_esta_no_arquivo_de_ruido() -> None:
    """As duas listas não podem se sobrepor, e a violação é barulhenta.

    Palavra vazia some em `palavras_cruas`, antes do ruído. Uma entrada do
    `ruido.yaml` que também seja palavra vazia reduz a zero palavra, e
    `EntradaDeRuidoInvalida` estoura **no carregamento** — a ferramenta inteira
    para de abrir, em todo comando, por causa de uma linha de YAML.

    Aconteceu de verdade em 2026-12-25: `off` entrou nas vazias gramaticais em
    inglês e colidiu com o `off` de "Birthday Off", que já era benefício. Este
    teste diz qual é a palavra; o erro de carregamento só dizia que ela existia.
    """
    import yaml

    from ats_diff.core.texto import PALAVRAS_VAZIAS

    carregado = yaml.safe_load((PASTA_DE_VOCABULARIO / "ruido.yaml").read_text(encoding="utf-8"))
    termos = {str(termo).lower() for grupo in carregado["ruido"] for termo in grupo["termos"]}
    assert not termos & PALAVRAS_VAZIAS
