from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from ats_diff.cli import app

executor = CliRunner()

VAGA = "kubernetes kubernetes kubernetes e observabilidade observabilidade. terraform."
CURRICULO = "trabalhei com python e kubernetes"


def escrever(pasta: Path) -> tuple[Path, Path]:
    curriculo = pasta / "cv.md"
    vaga = pasta / "vaga.txt"
    curriculo.write_text(CURRICULO, encoding="utf-8")
    vaga.write_text(VAGA, encoding="utf-8")
    return curriculo, vaga


def test_comparar_mostra_cobertura_e_lacuna(tmp_path: Path) -> None:
    curriculo, vaga = escrever(tmp_path)
    resultado = executor.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga)]
    )
    assert resultado.exit_code == 0
    assert "cobertura" in resultado.stdout
    assert "observabilidade" in resultado.stdout


def test_saida_json_e_consumivel(tmp_path: Path) -> None:
    curriculo, vaga = escrever(tmp_path)
    resultado = executor.invoke(
        app,
        ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga), "--formato", "json"],
    )
    carga = json.loads(resultado.stdout)
    assert 0 <= carga["cobertura"] <= 100
    assert carga["lacunas"], "a vaga de teste tem termo que o currículo não diz"
    assert {"termo", "citacoes_na_vaga", "prioridade"} <= set(carga["lacunas"][0])


def test_termos_mostra_a_extracao(tmp_path: Path) -> None:
    _, vaga = escrever(tmp_path)
    resultado = executor.invoke(app, ["termos", "--arquivo", str(vaga)])
    assert resultado.exit_code == 0
    assert "kubernetes" in resultado.stdout


def test_extensao_desconhecida_falha_com_mensagem(tmp_path: Path) -> None:
    estranho = tmp_path / "cv.odt"
    estranho.write_text("x", encoding="utf-8")
    resultado = executor.invoke(app, ["termos", "--arquivo", str(estranho)])
    assert resultado.exit_code != 0
    assert "formatos aceitos" in resultado.stdout
    assert nao_tem_rastro_de_pilha(resultado.stdout)


def nao_tem_rastro_de_pilha(saida: str) -> bool:
    """Erro de uso sai como frase. Rastro de pilha é defeito do programa."""
    return "Traceback" not in saida and "Error" not in saida


def test_arquivo_inexistente_falha_com_mensagem(tmp_path: Path) -> None:
    resultado = executor.invoke(app, ["termos", "--arquivo", str(tmp_path / "sumido.md")])
    assert resultado.exit_code != 0
    assert "não existe" in resultado.stdout
    assert nao_tem_rastro_de_pilha(resultado.stdout)


def test_ruido_invalido_aponta_a_causa(tmp_path: Path) -> None:
    """O caso que motivou a fronteira: `off` sem aspas dava cinco quadros de pilha."""
    _, vaga = escrever(tmp_path)
    pasta = tmp_path / "vocabulario"
    pasta.mkdir()
    (pasta / "ruido.yaml").write_text(
        "ruido:\n  - categoria: beneficio\n    termos:\n      - off\n", encoding="utf-8"
    )
    resultado = executor.invoke(
        app, ["termos", "--arquivo", str(vaga), "--vocabulario", str(pasta)]
    )
    assert resultado.exit_code != 0
    assert "aspas" in resultado.stdout
    assert nao_tem_rastro_de_pilha(resultado.stdout)


def test_vocabulario_malformado_aponta_a_causa(tmp_path: Path) -> None:
    _, vaga = escrever(tmp_path)
    pasta = tmp_path / "vocabulario"
    pasta.mkdir()
    (pasta / "tecnologias.yaml").write_text("grupos: [: :", encoding="utf-8")
    resultado = executor.invoke(
        app, ["termos", "--arquivo", str(vaga), "--vocabulario", str(pasta)]
    )
    assert resultado.exit_code != 0
    assert "YAML" in resultado.stdout
    assert nao_tem_rastro_de_pilha(resultado.stdout)


def test_comparar_tambem_tem_fronteira_de_erro(tmp_path: Path) -> None:
    """A fronteira vale para os dois comandos, não só para `termos`."""
    curriculo, _ = escrever(tmp_path)
    resultado = executor.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(tmp_path / "sumida.txt")]
    )
    assert resultado.exit_code != 0
    assert "não existe" in resultado.stdout
    assert nao_tem_rastro_de_pilha(resultado.stdout)


def test_termos_com_ruido_mostra_o_descarte_e_a_categoria(tmp_path: Path) -> None:
    """A janela de inspeção do ADR 0005: sem ela o arquivo de ruído vira caixa-preta."""
    arquivo = tmp_path / "vaga.txt"
    arquivo.write_text("desenvolver pipelines com wellhub e kubernetes", encoding="utf-8")
    resultado = executor.invoke(app, ["termos", "--arquivo", str(arquivo), "--com-ruido"])
    assert resultado.exit_code == 0
    assert "desenvolver" in resultado.stdout
    assert "verbo de anuncio" in resultado.stdout


def test_termos_sem_a_opcao_nao_mostra_o_descarte(tmp_path: Path) -> None:
    arquivo = tmp_path / "vaga.txt"
    arquivo.write_text("desenvolver pipelines com kubernetes", encoding="utf-8")
    resultado = executor.invoke(app, ["termos", "--arquivo", str(arquivo)])
    assert "desenvolver" not in resultado.stdout


def test_json_traz_as_citacoes_alem_da_contagem_de_termo(tmp_path: Path) -> None:
    curriculo, vaga = escrever(tmp_path)
    resultado = executor.invoke(
        app,
        ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga), "--formato", "json"],
    )
    carga = json.loads(resultado.stdout)
    assert carga["citacoes_da_vaga"] >= carga["termos_da_vaga"]
    assert carga["citacoes_cobertas"] <= carga["citacoes_da_vaga"]


def test_comparar_aceita_docx_nos_dois_lados(tmp_path: Path) -> None:
    """O que o ticket entrega, visto de fora: apontar para o arquivo que já existe."""
    from tests.test_documentos import escrever_docx

    curriculo = escrever_docx(
        tmp_path / "cv.docx", paragrafos=["Trabalhei com python e kubernetes"]
    )
    vaga = escrever_docx(
        tmp_path / "vaga.docx",
        paragrafos=["Buscamos kubernetes, kubernetes e kubernetes"],
        tabela=[["Desejável", "observabilidade"]],
    )
    resultado = executor.invoke(
        app,
        ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga), "--formato", "json"],
    )
    assert resultado.exit_code == 0
    carga = json.loads(resultado.stdout)
    termos = {lacuna["termo"] for lacuna in carga["lacunas"]}
    assert "observabilidade" in termos, "o termo da tabela da vaga tem que virar lacuna"
    assert "kubernetes" not in termos, "o currículo diz kubernetes"


def test_termos_aceita_docx(tmp_path: Path) -> None:
    from tests.test_documentos import escrever_docx

    arquivo = escrever_docx(tmp_path / "cv.docx", paragrafos=["pipelines em databricks"])
    resultado = executor.invoke(app, ["termos", "--arquivo", str(arquivo)])
    assert resultado.exit_code == 0
    assert "databricks" in resultado.stdout


def test_docx_aparece_nos_formatos_aceitos(tmp_path: Path) -> None:
    estranho = tmp_path / "cv.odt"
    estranho.write_text("x", encoding="utf-8")
    resultado = executor.invoke(app, ["termos", "--arquivo", str(estranho)])
    assert ".docx" in resultado.stdout


def test_comparar_aceita_pdf_nos_dois_lados(tmp_path: Path) -> None:
    """O que o ticket entrega, visto de fora: apontar para o PDF que já existe."""
    from tests.pdf_minimo import escrever_pdf

    curriculo = escrever_pdf(tmp_path / "cv.pdf", [["Trabalhei com python e kubernetes"]])
    vaga = escrever_pdf(
        tmp_path / "vaga.pdf",
        [["Buscamos kubernetes, kubernetes e kubernetes"], ["Desejavel: observabilidade"]],
    )
    resultado = executor.invoke(
        app,
        ["comparar", "--curriculo", str(curriculo), "--vaga", str(vaga), "--formato", "json"],
    )
    assert resultado.exit_code == 0
    carga = json.loads(resultado.stdout)
    termos = {lacuna["termo"] for lacuna in carga["lacunas"]}
    assert "observabilidade" in termos, "o termo da segunda página da vaga tem que virar lacuna"
    assert "kubernetes" not in termos, "o currículo diz kubernetes"


def test_termos_aceita_pdf(tmp_path: Path) -> None:
    from tests.pdf_minimo import escrever_pdf

    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["pipelines em databricks"]])
    resultado = executor.invoke(app, ["termos", "--arquivo", str(arquivo)])
    assert resultado.exit_code == 0
    assert "databricks" in resultado.stdout


def test_pdf_aparece_nos_formatos_aceitos(tmp_path: Path) -> None:
    estranho = tmp_path / "cv.odt"
    estranho.write_text("x", encoding="utf-8")
    resultado = executor.invoke(app, ["termos", "--arquivo", str(estranho)])
    assert ".pdf" in resultado.stdout
