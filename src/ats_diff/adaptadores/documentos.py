"""Leitura de documento: `.docx` e PDF (RF-07, Fase 2).

Mora fora de `leitor.py` para que o despacho continue sendo uma tabela curta, e
não o depósito de todo formato que a ferramenta vier a ler.

**A importação é tardia, dentro da função.** A dependência é um extra opcional, e
importar no topo faria `ats-diff termos --arquivo cv.md` falhar por falta de uma
biblioteca que aquele comando não usa.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from ats_diff.adaptadores.colunas import aviso_de_duas_colunas, indicio_de_duas_colunas
from ats_diff.adaptadores.erros import (
    DependenciaAusente,
    ErroDeLeitura,
    ProtegidoPorSenha,
)

if TYPE_CHECKING:  # pragma: no cover - só para o verificador de tipos
    from collections.abc import Iterator

EXTRA_DE_DOCUMENTOS = "documentos"


def importar(modulo: str, pacote: str) -> Any:
    """Importa a dependência opcional, ou diz como instalá-la.

    Traduzir o `ImportError` aqui é o que separa "faltou instalar o extra", que a
    pessoa conserta num comando, de um rastro de pilha sobre um módulo cujo nome
    ela nunca viu.
    """
    try:
        return __import__(modulo, fromlist=["_"])
    except ImportError as erro:
        raise DependenciaAusente(
            f"ler este formato precisa de {pacote}; instale com"
            f' `uv sync --extra {EXTRA_DE_DOCUMENTOS}`'
        ) from erro


def ler_docx(caminho: Path) -> str:
    """O texto do `.docx`, na ordem do documento.

    Entram parágrafo, item de lista — que é parágrafo com estilo — e o texto das
    tabelas: a seção de habilidades de muito currículo é uma tabela, e deixá-la de
    fora perderia metade dos termos técnicos.

    Cabeçalho e rodapé ficam de fora, e de graça: eles vivem em `section.header` e
    `section.footer`, fora do corpo que esta função percorre. Incluí-los faria o
    telefone repetido em toda página inflar a contagem de citações e, com ela, a
    prioridade.
    """
    docx = importar("docx", "python-docx")
    excecoes = importar("docx.opc.exceptions", "python-docx")
    try:
        documento = docx.Document(str(caminho))
        return "\n".join(_blocos_de(documento.element.body))
    except excecoes.PackageNotFoundError as erro:
        raise ErroDeLeitura(
            f"{caminho.name} não abre como .docx; confira se não é um .doc antigo renomeado"
        ) from erro


def _blocos_de(elemento: Any) -> Iterator[str]:
    """Percorre o XML na ordem em que ele aparece.

    Percorrer o XML, e não `documento.paragraphs` seguido de `documento.tables`, é
    o que preserva a ordem: aquelas duas coleções entregam todos os parágrafos e
    depois todas as tabelas, o que embaralharia o currículo e destruiria a
    adjacência de que as expressões de duas e três palavras dependem.
    """
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for filho in elemento.iterchildren():
        if isinstance(filho, CT_P):
            texto = Paragraph(filho, elemento).text.strip()
            if texto:
                yield texto
        elif isinstance(filho, CT_Tbl):
            for linha in Table(filho, elemento).rows:
                for celula in linha.cells:
                    # Célula pode conter tabela aninhada; a recursão cobre isso.
                    yield from _blocos_de(celula._element)


def ler_pdf(caminho: Path) -> str:
    """O texto do PDF, página a página, na ordem do documento.

    Uma página por linha de saída, por legibilidade do texto cru que o comando
    `termos` mostra. A quebra de página **não** vira barreira de adjacência: o
    documento é uma sequência de tokens, e nem linha, nem parágrafo, nem página
    separam vizinhos — a mesma regra que `ler_docx` já seguia. Pôr barreira só na
    página seria divergência, e perderia a frase que continua na página seguinte.

    **Sem reparo de espaçamento.** Na calibração da Fase 1 o `pypdf` devolveu um
    currículo real com `\\n \\n` entre palavras, e nada quebrou: a tokenização é
    por expressão regular sobre caracteres de palavra, e a extração de expressão
    trabalha sobre a sequência de tokens, não sobre o espaçamento. Consertar isso
    seria introduzir defeito onde não há nenhum; `test_documentos.py` tem o teste
    que prova a propriedade, justamente para travar esse "conserto".
    """
    pypdf = importar("pypdf", "pypdf")
    erros_de_pdf = importar("pypdf.errors", "pypdf")
    try:
        leitor = pypdf.PdfReader(str(caminho))
        _destrancar(leitor, caminho, pypdf.PasswordType.NOT_DECRYPTED)
        return "\n".join(pagina.extract_text() for pagina in leitor.pages)
    except erros_de_pdf.PdfReadError as erro:
        raise ErroDeLeitura(
            f"{caminho.name} não abre como PDF; confira se o arquivo não está corrompido"
        ) from erro


def _destrancar(leitor: Any, caminho: Path, nao_destrancado: Any) -> None:
    """Abre o PDF cifrado quando dá, e recusa quando não dá.

    Nem todo PDF cifrado exige senha para **ler**: é comum um currículo sair do
    editor com senha de dono, que restringe impressão e cópia mas abre com senha
    vazia. Recusar todo PDF cifrado rejeitaria esses, que são legítimos; por isso
    a tentativa com senha vazia vem antes da recusa.
    """
    if not leitor.is_encrypted:
        return
    if leitor.decrypt("") == nao_destrancado:
        raise ProtegidoPorSenha(
            f"{caminho.name} está protegido por senha; salve uma cópia sem senha e tente nela"
        )


MODO_ALINHADO = "layout"


def avisos_de_pdf(caminho: Path) -> tuple[str, ...]:
    """O que o relatório deste PDF precisa declarar sobre si (ADR 0006).

    Hoje é um aviso só, o de duas colunas, e ainda assim a função devolve tupla:
    o segundo limite de extração que aparecer não vai querer mudar a assinatura
    de `avisos_de` nem a fronteira da CLI.

    **Abre o arquivo uma segunda vez, e isso é deliberado.** A extração do
    relatório descarta o alinhamento horizontal, que é justamente onde a calha
    entre as colunas se vê; detectar sobre o texto já extraído é impossível, não
    difícil. Devolver os dois textos de `ler_pdf` para quem só quer o conteúdo
    seria pior: carregaria o custo em todo uso, inclusive `.docx` e `.txt`, para
    um aviso que só o PDF tem. Um currículo tem duas ou três páginas; a segunda
    passagem custa milissegundos.

    Erro de leitura **não** sobe daqui. Se o arquivo não abre, quem diz isso é
    `ler_pdf`, com a mensagem certa; um aviso que falha é só um aviso a menos.
    """
    try:
        texto_alinhado = _extrair_alinhado(caminho)
    # Amplo de propósito: o aviso é acessório, e falha dele não pode virar
    # erro de uso nem rastro de pilha num relatório que sai certo sem ele.
    except Exception:
        return ()
    if indicio_de_duas_colunas(texto_alinhado):
        return (aviso_de_duas_colunas(caminho.name),)
    return ()


def _extrair_alinhado(caminho: Path) -> str:
    """O texto do PDF com o alinhamento horizontal preservado, só para inspeção.

    Não é o texto que vira termo. O modo alinhado enche a linha de espaço para
    reproduzir a posição na página, e alimentar o relatório com isso seria mexer
    no espaçamento que o `test_pdf.py` existe para proteger.
    """
    pypdf = importar("pypdf", "pypdf")
    leitor = pypdf.PdfReader(str(caminho))
    _destrancar(leitor, caminho, pypdf.PasswordType.NOT_DECRYPTED)
    return "\n".join(
        pagina.extract_text(extraction_mode=MODO_ALINHADO) for pagina in leitor.pages
    )
