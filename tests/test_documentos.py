"""Especificação da leitura de `.docx` (RF-07, Fase 2).

As fixtures são **geradas em tempo de execução**, com o próprio `python-docx`:
o `.gitignore` proíbe `*.docx` por causa do RNF-03, e abrir exceção nele não vale
o risco de alguém largar um currículo de verdade na pasta de fixtures.

Os testes afirmam sobre o **texto extraído e os termos resultantes**, nunca sobre
qual objeto da biblioteca foi percorrido. Trocar `python-docx` amanhã não pode
exigir editar nada aqui.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ats_diff.adaptadores.documentos import importar
from ats_diff.adaptadores.erros import DependenciaAusente
from ats_diff.adaptadores.leitor import ler_texto
from ats_diff.core import termos_de


def escrever_docx(
    caminho: Path,
    paragrafos: list[str] | None = None,
    tabela: list[list[str]] | None = None,
    cabecalho: str | None = None,
    rodape: str | None = None,
) -> Path:
    """Monta um `.docx` com as partes que importam para a extração."""
    from docx import Document

    documento = Document()
    for texto in paragrafos or []:
        documento.add_paragraph(texto)
    if tabela:
        criada = documento.add_table(rows=len(tabela), cols=len(tabela[0]))
        for linha, celulas in zip(criada.rows, tabela, strict=True):
            for celula, texto in zip(linha.cells, celulas, strict=True):
                celula.text = texto
    if cabecalho:
        documento.sections[0].header.paragraphs[0].text = cabecalho
    if rodape:
        documento.sections[0].footer.paragraphs[0].text = rodape
    documento.save(str(caminho))
    return caminho


def test_le_paragrafo(tmp_path: Path) -> None:
    arquivo = escrever_docx(tmp_path / "cv.docx", paragrafos=["Pipelines em Python e SQL"])
    assert "Pipelines em Python e SQL" in ler_texto(arquivo)


def test_le_varios_paragrafos_na_ordem(tmp_path: Path) -> None:
    arquivo = escrever_docx(
        tmp_path / "cv.docx", paragrafos=["Delta Lake primeiro", "Unity Catalog depois"]
    )
    texto = ler_texto(arquivo)
    assert texto.index("Delta Lake") < texto.index("Unity Catalog")


def test_le_texto_de_tabela(tmp_path: Path) -> None:
    """A seção de habilidades de muito currículo é uma tabela."""
    arquivo = escrever_docx(
        tmp_path / "cv.docx", tabela=[["Linguagens", "Python, SQL"], ["Nuvem", "Databricks"]]
    )
    termos = termos_de(ler_texto(arquivo))
    assert "python" in termos
    assert "databrick" in termos


def test_tabela_e_paragrafo_saem_na_ordem_do_documento(tmp_path: Path) -> None:
    """Parágrafos primeiro e tabelas depois embaralharia o currículo.

    A adjacência é o que as expressões de duas e três palavras consomem; se a
    ordem se perde, elas se formam entre palavras que nunca estiveram juntas.
    """
    from docx import Document

    documento = Document()
    documento.add_paragraph("antes da tabela")
    tabela = documento.add_table(rows=1, cols=1)
    tabela.rows[0].cells[0].text = "dentro da tabela"
    documento.add_paragraph("depois da tabela")
    caminho = tmp_path / "cv.docx"
    documento.save(str(caminho))

    texto = ler_texto(caminho)
    assert texto.index("antes") < texto.index("dentro") < texto.index("depois")


def test_cabecalho_e_rodape_nao_entram(tmp_path: Path) -> None:
    """Telefone repetido em toda página inflaria a citação e, com ela, a prioridade."""
    arquivo = escrever_docx(
        tmp_path / "cv.docx",
        paragrafos=["Engenheiro de dados"],
        cabecalho="telefone 11 99999-0000",
        rodape="pagina 1 de 2",
    )
    texto = ler_texto(arquivo)
    assert "Engenheiro de dados" in texto
    assert "telefone" not in texto
    assert "pagina" not in texto


def test_tabela_aninhada_tambem_entra(tmp_path: Path) -> None:
    from docx import Document

    documento = Document()
    externa = documento.add_table(rows=1, cols=1)
    celula = externa.rows[0].cells[0]
    interna = celula.add_table(rows=1, cols=1)
    interna.rows[0].cells[0].text = "terraform"
    caminho = tmp_path / "cv.docx"
    documento.save(str(caminho))

    assert "terraform" in termos_de(ler_texto(caminho))


def test_paragrafo_vazio_nao_vira_linha(tmp_path: Path) -> None:
    arquivo = escrever_docx(tmp_path / "cv.docx", paragrafos=["python", "", "   ", "sql"])
    assert ler_texto(arquivo).splitlines() == ["python", "sql"]


def test_arquivo_original_nao_e_modificado(tmp_path: Path) -> None:
    arquivo = escrever_docx(tmp_path / "cv.docx", paragrafos=["python"])
    antes = arquivo.read_bytes()
    ler_texto(arquivo)
    assert arquivo.read_bytes() == antes


def test_docx_que_nao_abre_falha_sem_rastro_de_pilha(tmp_path: Path) -> None:
    """Caso provável: `.doc` antigo renomeado. A distinção fina é do ticket #5."""
    from ats_diff.adaptadores.erros import ErroDeLeitura

    falso = tmp_path / "cv.docx"
    falso.write_bytes(b"isto nao e um pacote docx")
    with pytest.raises(ErroDeLeitura, match="renomeado"):
        ler_texto(falso)


def test_dependencia_ausente_nomeia_o_comando_de_instalacao() -> None:
    """Quem só usa `.md` não baixa a biblioteca; a mensagem tem que resolver em um passo."""
    with pytest.raises(DependenciaAusente, match="uv sync --extra documentos"):
        importar("modulo_que_nao_existe_em_lugar_nenhum", "python-docx")
