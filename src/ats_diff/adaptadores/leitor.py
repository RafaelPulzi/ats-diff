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

from ats_diff.adaptadores.documentos import avisos_de_pdf, ler_docx, ler_pdf
from ats_diff.adaptadores.erros import (
    ArquivoNaoEncontrado,
    ExtracaoVazia,
    FormatoDesconhecido,
    VocabularioInvalido,
)
from ats_diff.core.ruido import SEM_CATEGORIA, Ruido
from ats_diff.core.vocabulario import Vocabulario

ARQUIVO_DE_RUIDO = "ruido.yaml"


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
    ".docx": ler_docx,
    ".pdf": ler_pdf,
}


# Extensão → o que inspecionar no arquivo para avisar sobre limite de extração.
# Tabela, pelo mesmo motivo de `LEITORES`: formato sem nada a declarar fica de
# fora, e formato novo com limite novo entra como uma linha. Só o PDF tem linha
# aqui — o `.docx` guarda a ordem de leitura no próprio XML, então não existe
# nele o problema que o ADR 0006 descreve.
DETECTORES: dict[str, Callable[[Path], tuple[str, ...]]] = {
    ".pdf": avisos_de_pdf,
}


def avisos_de(caminho: Path) -> tuple[str, ...]:
    """O que o relatório precisa declarar sobre a extração deste arquivo.

    Separado de `ler_texto` de propósito: o aviso é sobre a **extração**, não
    sobre o conteúdo, e misturá-lo no retorno do leitor obrigaria todo chamador a
    lidar com um par onde hoje há uma string. Aqui, quem não quer aviso não paga
    por ele.
    """
    detector = DETECTORES.get(caminho.suffix.lower())
    return detector(caminho) if detector else ()


def formatos_aceitos() -> str:
    """Os formatos legíveis, para a mensagem de erro não ficar desatualizada.

    Vem da tabela, e não de uma lista escrita à mão: se a lista fosse à mão, ela
    mentiria no dia em que alguém registrasse um leitor e esquecesse dela.
    """
    return ", ".join(sorted(extensao or "sem extensão" for extensao in LEITORES))


# Extensão → o que provavelmente aconteceu quando o arquivo abriu e não saiu
# texto. A frase é por formato porque o conserto é por formato: num PDF sem
# camada de texto a pessoa precisa de OCR ou do arquivo original; num `.docx`
# vazio ela abriu o arquivo errado.
DIAGNOSTICO_DE_VAZIO: dict[str, str] = {
    ".pdf": (
        "o PDF não tem camada de texto — provavelmente é digitalizado, uma imagem de página. "
        "A ferramenta não reconhece imagem; use o arquivo original, ou passe um OCR antes"
    ),
    ".docx": (
        "o .docx abriu, mas não tem texto no corpo. "
        "Se o conteúdo está em caixa de texto ou imagem, a extração não o alcança"
    ),
}
DIAGNOSTICO_PADRAO = "o arquivo está vazio, ou não é o que a extensão promete"


def ler_texto(caminho: Path) -> str:
    """O texto do documento, qualquer que seja o formato.

    Garante, num lugar só, que **nenhum arquivo sem texto segue adiante**. Essa
    garantia é transversal de propósito: ela não é uma checagem de cada leitor,
    porque o risco não é de formato nenhum em particular — é da ferramenta
    inteira relatar cobertura calculada sobre nada, que é a pior saída que ela
    poderia dar. Erro aqui é melhor que 100% sobre o vazio.
    """
    if not caminho.is_file():
        raise ArquivoNaoEncontrado(f"não existe arquivo em {str(caminho)!r}")
    extensao = caminho.suffix.lower()
    leitor = LEITORES.get(extensao)
    if leitor is None:
        raise FormatoDesconhecido(
            f"não sei ler {caminho.suffix!r}; formatos aceitos: {formatos_aceitos()}"
        )
    texto = leitor(caminho)
    if not texto.strip():
        raise ExtracaoVazia(
            f"não saiu texto de {caminho.name}: "
            f"{DIAGNOSTICO_DE_VAZIO.get(extensao, DIAGNOSTICO_PADRAO)}"
        )
    return texto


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
