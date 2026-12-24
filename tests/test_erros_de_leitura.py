"""Especificação dos caminhos de erro de leitura (Fase 2).

A garantia central: **cobertura de 100% sobre nada é pior do que um erro**. Um
arquivo que não produz termo algum não é um currículo em branco a ser comparado;
é uma extração que falhou, e seguir com ela daria um relatório confiante e falso.

Todo arquivo aqui é gerado em tempo de execução (RNF-03). Os testes afirmam sobre
o **tipo do erro e o que a frase diz à pessoa**, porque é disso que ela precisa
para consertar — e um `ErroGenerico` com mensagens diferentes não serviria.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from ats_diff.adaptadores.erros import (
    ErroDeLeitura,
    ExtracaoVazia,
    ProtegidoPorSenha,
)
from ats_diff.adaptadores.leitor import ler_texto
from ats_diff.cli import app
from ats_diff.erros import ErroDeUso
from tests.pdf_minimo import escrever_pdf
from tests.test_documentos import escrever_docx

executor = CliRunner()

# Assinatura de um `.doc` antigo: documento OLE2, que não é um zip e portanto não
# é um `.docx`. Renomear a extensão não converte nada, e é engano comum.
ASSINATURA_DE_DOC_ANTIGO = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64


def pdf_sem_camada_de_texto(caminho: Path) -> Path:
    """PDF válido com página e sem texto: é o que um documento digitalizado é.

    Uma página de verdade, sem fluxo de texto — não um arquivo quebrado. O erro
    tem que distinguir "é imagem" de "não é PDF".
    """
    escrever_pdf(caminho, [[]])
    return caminho


def pdf_com_senha(caminho: Path, senha: str = "segredo") -> Path:
    import pypdf

    claro = escrever_pdf(caminho.with_name("claro.pdf"), [["python e sql"]])
    escritor = pypdf.PdfWriter(clone_from=str(claro))
    escritor.encrypt(senha)
    escritor.write(str(caminho))
    claro.unlink()
    return caminho


def pdf_so_com_senha_de_dono(caminho: Path) -> Path:
    """Cifrado, mas abre com senha vazia: restringe impressão, não leitura."""
    import pypdf

    claro = escrever_pdf(caminho.with_name("claro.pdf"), [["python e sql"]])
    escritor = pypdf.PdfWriter(clone_from=str(claro))
    escritor.encrypt(user_password="", owner_password="dono")
    escritor.write(str(caminho))
    claro.unlink()
    return caminho


# --- PDF digitalizado -------------------------------------------------------


def test_pdf_sem_camada_de_texto_e_recusado(tmp_path: Path) -> None:
    with pytest.raises(ExtracaoVazia) as capturado:
        ler_texto(pdf_sem_camada_de_texto(tmp_path / "cv.pdf"))
    assert "não tem camada de texto" in str(capturado.value)


def test_a_frase_do_pdf_digitalizado_diz_o_que_fazer(tmp_path: Path) -> None:
    """Dizer "vazio" mandaria a pessoa procurar um problema que não existe."""
    with pytest.raises(ExtracaoVazia) as capturado:
        ler_texto(pdf_sem_camada_de_texto(tmp_path / "cv.pdf"))
    frase = str(capturado.value)
    assert "digitalizado" in frase
    assert "OCR" in frase


# --- PDF com senha ----------------------------------------------------------


def test_pdf_com_senha_e_recusado_com_a_sua_propria_mensagem(tmp_path: Path) -> None:
    with pytest.raises(ProtegidoPorSenha) as capturado:
        ler_texto(pdf_com_senha(tmp_path / "cv.pdf"))
    assert "protegido por senha" in str(capturado.value)


def test_a_ferramenta_nunca_pede_senha(tmp_path: Path) -> None:
    """Recusar é a decisão: pedir senha seria a ferramenta manipulando o arquivo."""
    with pytest.raises(ProtegidoPorSenha) as capturado:
        ler_texto(pdf_com_senha(tmp_path / "cv.pdf"))
    assert "sem senha" in str(capturado.value)


def test_pdf_so_com_senha_de_dono_e_lido_normalmente(tmp_path: Path) -> None:
    """Cifrado não é o mesmo que trancado, e recusar os dois rejeitaria o legítimo."""
    texto = ler_texto(pdf_so_com_senha_de_dono(tmp_path / "cv.pdf"))
    assert "python" in texto


# --- Formato trocado --------------------------------------------------------


def test_doc_antigo_renomeado_para_docx_e_recusado(tmp_path: Path) -> None:
    arquivo = tmp_path / "cv.docx"
    arquivo.write_bytes(ASSINATURA_DE_DOC_ANTIGO)
    with pytest.raises(ErroDeLeitura) as capturado:
        ler_texto(arquivo)
    assert ".doc antigo" in str(capturado.value)


def test_pdf_que_e_na_verdade_texto_e_recusado(tmp_path: Path) -> None:
    arquivo = tmp_path / "cv.pdf"
    arquivo.write_text("Engenheiro de dados. Python, SQL.", encoding="utf-8")
    with pytest.raises(ErroDeLeitura) as capturado:
        ler_texto(arquivo)
    assert "não abre como PDF" in str(capturado.value)


def test_arquivo_vazio_de_texto_e_recusado(tmp_path: Path) -> None:
    arquivo = tmp_path / "cv.txt"
    arquivo.write_text("   \n\n  ", encoding="utf-8")
    with pytest.raises(ExtracaoVazia) as capturado:
        ler_texto(arquivo)
    assert "não saiu texto" in str(capturado.value)


def test_docx_sem_texto_no_corpo_e_recusado(tmp_path: Path) -> None:
    arquivo = escrever_docx(tmp_path / "cv.docx", paragrafos=["", "   "])
    with pytest.raises(ExtracaoVazia) as capturado:
        ler_texto(arquivo)
    assert "não tem texto no corpo" in str(capturado.value)


# --- Arquivo corrompido -----------------------------------------------------


def test_pdf_truncado_e_recusado_sem_rastro_de_pilha(tmp_path: Path) -> None:
    inteiro = escrever_pdf(tmp_path / "inteiro.pdf", [["python e sql"]]).read_bytes()
    arquivo = tmp_path / "cv.pdf"
    arquivo.write_bytes(inteiro[: len(inteiro) // 2])
    with pytest.raises(ErroDeLeitura):
        ler_texto(arquivo)


def test_docx_truncado_e_recusado_sem_rastro_de_pilha(tmp_path: Path) -> None:
    inteiro = escrever_docx(tmp_path / "inteiro.docx", paragrafos=["python"]).read_bytes()
    arquivo = tmp_path / "cv.docx"
    arquivo.write_bytes(inteiro[: len(inteiro) // 2])
    with pytest.raises(ErroDeLeitura):
        ler_texto(arquivo)


# --- A garantia, vista de fora ----------------------------------------------


def test_todo_caminho_de_erro_e_erro_de_uso() -> None:
    """A fronteira da CLI captura o tipo-raiz; subclasse nova não escapa dela."""
    assert issubclass(ExtracaoVazia, ErroDeUso)
    assert issubclass(ProtegidoPorSenha, ErroDeUso)


@pytest.mark.parametrize(
    "fabricar",
    [pdf_sem_camada_de_texto, pdf_com_senha],
    ids=["digitalizado", "com senha"],
)
def test_nenhum_desses_casos_produz_relatorio_de_cobertura(
    tmp_path: Path, fabricar: object
) -> None:
    """O que o ticket garante, visto de fora: nada de 100% sobre nada."""
    curriculo = fabricar(tmp_path / "cv.pdf")  # type: ignore[operator]
    vaga = tmp_path / "vaga.txt"
    vaga.write_text("Buscamos python, python e python", encoding="utf-8")

    resultado = executor.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga)]
    )

    assert resultado.exit_code == 1
    assert "erro:" in resultado.stdout
    assert "cobertura" not in resultado.stdout.lower()
    assert "Traceback" not in resultado.stdout


def test_vaga_ilegivel_tambem_para_a_comparacao(tmp_path: Path) -> None:
    """A garantia vale dos dois lados: vaga vazia daria 100% com igual falsidade."""
    curriculo = tmp_path / "cv.txt"
    curriculo.write_text("python e sql", encoding="utf-8")
    vaga = pdf_sem_camada_de_texto(tmp_path / "vaga.pdf")

    resultado = executor.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga)]
    )

    assert resultado.exit_code == 1
    assert "cobertura" not in resultado.stdout.lower()
