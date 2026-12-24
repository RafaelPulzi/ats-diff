"""Leitura de arquivo e dos vocabulários.

O despacho por extensão é uma **tabela**, não uma cadeia de `if`: formato novo
entra como uma linha em `LEITORES`, e o corpo de `ler_texto` não muda. PDF e
`.docx` entram assim na Fase 2 (RF-07).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from ats_diff.core.ruido import SEM_CATEGORIA, Ruido
from ats_diff.core.vocabulario import Vocabulario
from ats_diff.erros import ErroDeUso

ARQUIVO_DE_RUIDO = "ruido.yaml"


class ErroDeLeitura(ErroDeUso):
    """Não deu para obter texto do arquivo."""


class ArquivoNaoEncontrado(ErroDeLeitura):
    """O caminho não existe, ou não é arquivo."""


class FormatoDesconhecido(ErroDeLeitura):
    """A extensão não tem leitor registrado em `LEITORES`."""


class VocabularioInvalido(ErroDeUso):
    """O YAML de vocabulário ou de ruído não pôde ser lido.

    Separado de `ErroDeLeitura` porque o conserto é outro: aqui o arquivo é da
    ferramenta, e a pessoa edita; lá o arquivo é dela, e ela escolhe outro.
    """


def _ler_texto_simples(caminho: Path) -> str:
    """Texto e markdown. `errors="replace"` porque currículo salvo em Windows
    aparece em cp1252 com frequência, e perder um acento é melhor que não ler."""
    return caminho.read_text(encoding="utf-8", errors="replace")


# Extensão → leitor. Sem ponto no arquivo (`""`) é tratado como texto simples.
# Registrar formato novo é acrescentar uma linha aqui.
LEITORES: dict[str, Callable[[Path], str]] = {
    "": _ler_texto_simples,
    ".txt": _ler_texto_simples,
    ".md": _ler_texto_simples,
    ".markdown": _ler_texto_simples,
}


def formatos_aceitos() -> str:
    """Os formatos legíveis, para a mensagem de erro não ficar desatualizada.

    Vem da tabela, e não de uma lista escrita à mão: se a lista fosse à mão, ela
    mentiria no dia em que alguém registrasse um leitor e esquecesse dela.
    """
    return ", ".join(sorted(extensao or "sem extensão" for extensao in LEITORES))


def ler_texto(caminho: Path) -> str:
    """O texto do documento, qualquer que seja o formato."""
    if not caminho.is_file():
        raise ArquivoNaoEncontrado(f"não existe arquivo em {str(caminho)!r}")
    leitor = LEITORES.get(caminho.suffix.lower())
    if leitor is None:
        raise FormatoDesconhecido(
            f"não sei ler {caminho.suffix!r}; formatos aceitos: {formatos_aceitos()}"
        )
    return leitor(caminho)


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
    try:
        carregado = yaml.safe_load(arquivo.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as erro:
        raise VocabularioInvalido(f"{arquivo.name} não é YAML válido: {erro}") from erro
    if not isinstance(carregado, dict):
        raise VocabularioInvalido(f"{arquivo.name} devia começar com a chave {chave!r}")
    return [grupo for grupo in carregado.get(chave, []) if isinstance(grupo, dict)]
