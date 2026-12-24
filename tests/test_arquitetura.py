"""Núcleo puro (RNF-01) e nada sai da máquina (RNF-02, ADR 0002)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

PACOTE = Path(__file__).resolve().parents[1] / "src" / "ats_diff"
NUCLEO = PACOTE / "core"
PROIBIDOS_NO_NUCLEO = {"pathlib", "yaml", "typer", "os", "io"}
# ADR 0002: currículo é dado pessoal e não vai para serviço de terceiro.
CLIENTES_DE_REDE = {"requests", "httpx", "urllib", "aiohttp", "openai", "anthropic", "socket"}


def modulos_importados(arquivo: Path) -> set[str]:
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
    raizes: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            raizes.update(alias.name.split(".")[0] for alias in no.names)
        elif isinstance(no, ast.ImportFrom) and no.module and no.level == 0:
            raizes.add(no.module.split(".")[0])
    return raizes


@pytest.mark.parametrize("arquivo", sorted(NUCLEO.glob("*.py")), ids=lambda caminho: caminho.name)
def test_nucleo_nao_importa_infraestrutura(arquivo: Path) -> None:
    usados = modulos_importados(arquivo) & PROIBIDOS_NO_NUCLEO
    assert not usados, f"{arquivo.name} importa infraestrutura: {sorted(usados)}"


def test_nenhum_modulo_usa_cliente_de_rede() -> None:
    violacoes = [
        f"{arquivo.relative_to(PACOTE)} importa"
        f" {sorted(modulos_importados(arquivo) & CLIENTES_DE_REDE)}"
        for arquivo in PACOTE.rglob("*.py")
        if modulos_importados(arquivo) & CLIENTES_DE_REDE
    ]
    assert not violacoes, f"nada sai da máquina (ADR 0002): {violacoes}"
