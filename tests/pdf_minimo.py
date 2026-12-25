"""Escreve um PDF mínimo, para as fixtures nascerem em tempo de execução.

O `.gitignore` proíbe `*.pdf` por causa do RNF-03, e abrir exceção nele não vale
o risco de alguém largar um currículo de verdade na pasta de fixtures. Então o
teste fabrica o arquivo que vai ler.

**Escrito à mão, sem biblioteca de geração.** O `pypdf` lê PDF, não escreve texto
nele, e trazer `reportlab` só para gerar fixture seria uma dependência grande
para um arquivo de brinquedo. O formato usado aqui é o subconjunto de PDF 1.4
que basta para texto: catálogo, árvore de páginas, uma fonte base-14 e um fluxo
de conteúdo por página. Nada disso é para produção; é um gerador de fixture.
"""

from __future__ import annotations

import io
from pathlib import Path

MEDIA_BOX = "[0 0 612 792]"
FONTE = "/Helvetica"


def _escapar(texto: str) -> str:
    """`(`, `)` e `\\` são a sintaxe de string do PDF e precisam de contrabarra."""
    return texto.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def _fluxo_de_linhas(linhas: list[str]) -> bytes:
    """Uma linha de texto por `T*`, que é o que um currículo de uma coluna parece."""
    partes = ["BT", "/F1 12 Tf", "14 TL", "72 720 Td"]
    for indice, linha in enumerate(linhas):
        if indice:
            partes.append("T*")
        partes.append(f"({_escapar(linha)}) Tj")
    partes.append("ET")
    return "\n".join(partes).encode("latin-1", errors="replace")


def _fluxo_palavra_a_palavra(palavras: list[str]) -> bytes:
    """Cada palavra posicionada por conta própria, como PDF gerado por editor faz.

    É a forma que produz espaçamento irregular na extração: não há espaço nenhum
    no fluxo, só coordenadas, e cabe ao leitor adivinhar onde terminam as
    palavras.
    """
    partes = ["BT", "/F1 12 Tf"]
    x = 72.0
    for palavra in palavras:
        partes.append(f"1 0 0 1 {x:.1f} 720 Tm")
        partes.append(f"({_escapar(palavra)}) Tj")
        x += 7.0 * len(palavra) + 6.0
    partes.append("ET")
    return "\n".join(partes).encode("latin-1", errors="replace")


def _montar(fluxos: list[bytes]) -> bytes:
    """Objetos, tabela xref e trailer. Objeto 1 catálogo, 2 páginas, 3 fonte."""
    ids_de_pagina = [4 + 2 * indice for indice in range(len(fluxos))]
    filhos = " ".join(f"{identificador} 0 R" for identificador in ids_de_pagina)
    objetos: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Count {len(fluxos)} /Kids [{filhos}] >>".encode("latin-1"),
        f"<< /Type /Font /Subtype /Type1 /BaseFont {FONTE} >>".encode("latin-1"),
    ]
    for identificador, fluxo in zip(ids_de_pagina, fluxos, strict=True):
        objetos.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox {MEDIA_BOX} "
                f"/Resources << /Font << /F1 3 0 R >> >> "
                f"/Contents {identificador + 1} 0 R >>"
            ).encode("latin-1")
        )
        objetos.append(
            b"<< /Length " + str(len(fluxo)).encode() + b" >>\nstream\n" + fluxo + b"\nendstream"
        )

    saida = io.BytesIO()
    saida.write(b"%PDF-1.4\n")
    deslocamentos = []
    for numero, objeto in enumerate(objetos, start=1):
        deslocamentos.append(saida.tell())
        saida.write(f"{numero} 0 obj\n".encode("latin-1") + objeto + b"\nendobj\n")
    inicio_da_xref = saida.tell()
    saida.write(f"xref\n0 {len(objetos) + 1}\n".encode("latin-1"))
    saida.write(b"0000000000 65535 f \n")
    for deslocamento in deslocamentos:
        saida.write(f"{deslocamento:010d} 00000 n \n".encode("latin-1"))
    saida.write(
        (
            f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
            f"startxref\n{inicio_da_xref}\n%%EOF\n"
        ).encode("latin-1")
    )
    return saida.getvalue()


def escrever_pdf(caminho: Path, paginas: list[list[str]]) -> Path:
    """Um PDF de uma coluna: cada página é uma lista de linhas de texto."""
    caminho.write_bytes(_montar([_fluxo_de_linhas(linhas) for linhas in paginas]))
    return caminho


def escrever_pdf_palavra_a_palavra(caminho: Path, palavras: list[str]) -> Path:
    """Um PDF cujas palavras são posicionadas uma a uma, sem espaço no fluxo."""
    caminho.write_bytes(_montar([_fluxo_palavra_a_palavra(palavras)]))
    return caminho


def _fluxo_de_duas_colunas(pares: list[tuple[str, str]], x_direita: float) -> bytes:
    """Duas colunas escritas **linha a linha**, alternando entre elas.

    É esta ordem — e não "coluna esquerda inteira, depois a direita" — que produz
    o estrago do ADR 0006: as duas colunas compartilham o mesmo `y`, então a
    extração junta as duas metades numa linha só e a adjacência se perde. Quando o
    gerador escreve uma coluna de cada vez, o texto sai em ordem de leitura e não
    há problema nenhum; é por isso que o aviso é sobre *indício*, não sobre o
    arquivo ter duas colunas.
    """
    partes = ["BT", "/F1 12 Tf"]
    y = 720.0
    for esquerda, direita in pares:
        partes.append(f"1 0 0 1 72 {y:.1f} Tm")
        partes.append(f"({_escapar(esquerda)}) Tj")
        if direita:
            partes.append(f"1 0 0 1 {x_direita:.1f} {y:.1f} Tm")
            partes.append(f"({_escapar(direita)}) Tj")
        y -= 14.0
    partes.append("ET")
    return "\n".join(partes).encode("latin-1", errors="replace")


def escrever_pdf_duas_colunas(
    caminho: Path, pares: list[tuple[str, str]], x_direita: float = 330.0
) -> Path:
    """Um PDF de duas colunas intercaladas: cada par é (linha à esquerda, à direita)."""
    caminho.write_bytes(_montar([_fluxo_de_duas_colunas(pares, x_direita)]))
    return caminho
