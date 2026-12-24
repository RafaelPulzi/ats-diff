"""Infraestrutura comum dos testes."""

from __future__ import annotations

from pathlib import Path

import pytest

from ats_diff.adaptadores.leitor import carregar_ruido
from ats_diff.core.ruido import Ruido
from ats_diff.core.vocabulario import Vocabulario

PASTA_DE_VOCABULARIO = Path(__file__).resolve().parents[1] / "vocabulario"


def pendente(fase: int, o_que: str) -> pytest.MarkDecorator:
    """Marca um teste que descreve uma fase futura: fica legível, não falha a suíte de hoje."""
    return pytest.mark.skip(reason=f"Fase {fase}: {o_que}")


@pytest.fixture
def vocabulario() -> Vocabulario:
    """Grupos mínimos, suficientes para provar o efeito sem depender do arquivo real."""
    return Vocabulario(
        [
            ["observabilidade", "observability", "monitoramento"],
            ["kubernetes", "k8s"],
        ]
    )


@pytest.fixture
def ruido() -> Ruido:
    """O `ruido.yaml` do repositório, não uma cópia de mentira.

    É o único arquivo de dado que os testes leem de verdade, e de propósito: a
    calibração da Fase 1 prova que *este* arquivo limpa a vaga, e um arquivo
    inventado no teste não provaria nada sobre o que roda na sua máquina.
    """
    return carregar_ruido(PASTA_DE_VOCABULARIO)
