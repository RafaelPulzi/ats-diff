"""Leitura de arquivo e do vocabulário."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ats_diff.core.ruido import SEM_CATEGORIA, Ruido
from ats_diff.core.vocabulario import Vocabulario

EXTENSOES_DE_TEXTO = {".txt", ".md", ".markdown", ""}
ARQUIVO_DE_RUIDO = "ruido.yaml"


def ler_texto(caminho: Path) -> str:
    """Lê o documento. PDF e docx entram na Fase 2 (RF-07)."""
    extensao = caminho.suffix.lower()
    if extensao in EXTENSOES_DE_TEXTO:
        return caminho.read_text(encoding="utf-8", errors="replace")
    if extensao in {".pdf", ".docx"}:
        raise NotImplementedError(f"{extensao} entra na Fase 2 — ver docs/PASSO-A-PASSO.md")
    raise ValueError(f"não sei ler {extensao!r}; use .txt ou .md")


def carregar_vocabulario(pasta: Path) -> Vocabulario:
    """Junta os grupos de sinônimo de todos os arquivos da pasta (ADR 0001).

    `ruido.yaml` fica de fora: ele mora na mesma pasta porque é a mesma espécie
    de decisão versionada, mas a chave de topo é outra e o destino é outro.
    """
    grupos: list[list[str]] = []
    for arquivo in _arquivos_de_vocabulario(pasta):
        for grupo in _grupos_sob(arquivo, "grupos"):
            termos = grupo.get("termos")
            if termos:
                grupos.append(list(termos))
    return Vocabulario(grupos)


def carregar_ruido(pasta: Path) -> Ruido:
    """Lê os grupos de ruído de anúncio de `vocabulario/ruido.yaml` (ADR 0005)."""
    arquivo = pasta / ARQUIVO_DE_RUIDO
    if not arquivo.is_file():
        return Ruido.vazio()
    return Ruido(
        (grupo.get("categoria", SEM_CATEGORIA), list(grupo.get("termos", [])))
        for grupo in _grupos_sob(arquivo, "ruido")
    )


def _arquivos_de_vocabulario(pasta: Path) -> list[Path]:
    return [
        arquivo for arquivo in sorted(pasta.glob("*.yaml")) if arquivo.name != ARQUIVO_DE_RUIDO
    ]


def _grupos_sob(arquivo: Path, chave: str) -> list[dict[str, Any]]:
    carregado = yaml.safe_load(arquivo.read_text(encoding="utf-8")) or {}
    return [grupo for grupo in carregado.get(chave, []) if isinstance(grupo, dict)]
