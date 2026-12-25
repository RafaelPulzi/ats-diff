"""Especificação do aviso de PDF em duas colunas (ADR 0006, Fase 2).

Dois níveis, de propósito:

1. A **heurística**, sobre texto escrito na própria asserção — é ali que os
   limiares ficam legíveis, e onde se vê o que ela deliberadamente não pega.
2. O **caminho inteiro**, de um PDF gerado em tempo de execução até a frase que a
   CLI mostra — porque heurística certa ligada a nada não avisa ninguém.

O caso que mais importa não é o verdadeiro positivo: é o **falso positivo**.
Aviso que aparece em currículo normal de uma coluna é aviso que a pessoa aprende
a ignorar, e aí ele deixa de valer no dia em que estiver certo.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from ats_diff.adaptadores.colunas import (
    LINHAS_MINIMAS,
    PALAVRAS_MINIMAS_A_DIREITA,
    aviso_de_duas_colunas,
    indicio_de_duas_colunas,
    linhas_intercaladas,
)
from ats_diff.adaptadores.documentos import avisos_de_pdf
from ats_diff.adaptadores.leitor import DETECTORES, avisos_de
from ats_diff.cli import app
from ats_diff.core import expressoes_frequentes
from tests.pdf_minimo import escrever_pdf, escrever_pdf_duas_colunas

runner = CliRunner()

CALHA = " " * 20


def _alinhado(*linhas: str) -> str:
    return "\n".join(linhas)


# --- A heurística ---------------------------------------------------------


def test_calha_com_frase_dos_dois_lados_e_indicio() -> None:
    texto = _alinhado(
        f"Delta Lake na ingestao{CALHA}Apache Spark em batch",
        f"Delta Lake no processamento{CALHA}Apache Spark em stream",
        f"Delta Lake na saida{CALHA}Apache Spark no cluster",
    )
    assert indicio_de_duas_colunas(texto)


def test_uma_coluna_nao_dispara() -> None:
    texto = _alinhado(
        "Engenheiro de dados",
        "Pipelines em Python e SQL",
        "Delta Lake e Databricks",
        "Orquestracao com Airflow",
    )
    assert not indicio_de_duas_colunas(texto)


def test_data_alinhada_a_direita_nao_dispara() -> None:
    """O falso positivo mais provável num currículo de verdade.

    Cargo à esquerda e período à direita abre uma calha enorme, e é decoração de
    **uma** coluna: não há frase intercalada com frase, só duas ou três palavras
    de data. É a regra de `PALAVRAS_MINIMAS_A_DIREITA` que separa um caso do outro.
    """
    texto = _alinhado(
        f"Engenheiro de Dados - Empresa A{CALHA}2020 - 2023",
        f"Analista de Dados - Empresa B{CALHA}2018 - 2020",
        f"Formacao - Universidade C{CALHA}2014 - 2018",
    )
    assert not indicio_de_duas_colunas(texto)
    assert linhas_intercaladas(texto) == 0


def test_poucas_linhas_com_calha_no_meio_de_um_curriculo_nao_dispara() -> None:
    """A segunda guarda: a proporção.

    Três linhas decoradas com frase à direita existem em currículo de uma coluna —
    uma tabela de habilidades, por exemplo. O que caracteriza duas colunas é a
    calha aparecer na **maior parte** da página, não em três linhas dela.
    """
    decoradas = [f"Ferramentas de dados{CALHA}Python SQL e Airflow"] * LINHAS_MINIMAS
    corridas = ["Experiencia com engenharia de dados e modelagem dimensional"] * 20
    assert not indicio_de_duas_colunas(_alinhado(*decoradas, *corridas))


def test_linha_unica_com_calha_nao_dispara() -> None:
    """Documento de três linhas não vira "duas colunas" por causa de uma."""
    texto = _alinhado(f"Delta Lake na ingestao{CALHA}Apache Spark em batch")
    assert not indicio_de_duas_colunas(texto)


def test_texto_vazio_nao_dispara() -> None:
    assert not indicio_de_duas_colunas("")


def test_espacamento_irregular_da_fase_1_nao_dispara() -> None:
    """O artefato que o `test_pdf.py` protege não pode virar falso positivo.

    O `\\n \\n` entre palavras é vertical; a calha é horizontal. Confundir os dois
    faria todo currículo lido por `pypdf` ganhar o aviso.
    """
    limpo = "engenharia de dados com Databricks e Delta Lake"
    assert not indicio_de_duas_colunas(limpo.replace(" ", "\n \n"))


def test_indentacao_nao_e_calha() -> None:
    """Item de lista recuado tem espaço no começo, não vão entre dois textos."""
    texto = _alinhado(
        "    Pipelines em Python e SQL",
        "    Delta Lake e Databricks com Airflow",
        "    Terraform para provisionamento de nuvem",
    )
    assert not indicio_de_duas_colunas(texto)


def test_duas_palavras_a_direita_nao_bastam() -> None:
    """O limiar é o declarado, e o teste prova que é ele que decide."""
    curta = " ".join(["palavra"] * (PALAVRAS_MINIMAS_A_DIREITA - 1))
    longa = " ".join(["palavra"] * PALAVRAS_MINIMAS_A_DIREITA)
    assert linhas_intercaladas(f"Cargo na empresa{CALHA}{curta}") == 0
    assert linhas_intercaladas(f"Cargo na empresa{CALHA}{longa}") == 1


# --- O aviso --------------------------------------------------------------


def test_aviso_diz_o_que_continua_valendo() -> None:
    """Metade do aviso é nomear o que **não** foi afetado (critério do ticket)."""
    aviso = aviso_de_duas_colunas("cv.pdf")
    assert "palavra solta" in aviso
    assert "expressões" in aviso
    assert "cv.pdf" in aviso
    assert "termos --arquivo cv.pdf" in aviso
    assert "ADR 0006" in aviso


# --- O caminho inteiro ----------------------------------------------------


# A coluna estreita **quebra a expressão em duas linhas**, que é o caso em que o
# estrago acontece: lido em uma coluna, "Delta" é vizinho de "Lake"; intercalado,
# entre os dois entra a linha inteira da outra coluna. É assim que uma barra
# lateral de habilidades de currículo real se parece.
PARES = [
    ("Delta", "Apache Spark em batch"),
    ("Lake", "Apache Spark em stream"),
    ("Delta", "Apache Spark no cluster"),
    ("Lake", "Apache Spark no catalogo"),
    ("Delta", "Apache Spark na leitura"),
    ("Lake", "Apache Spark na escrita"),
]
UMA_COLUNA = [
    [
        "Engenheiro de dados",
        "Pipelines em Python e SQL",
        "Delta Lake e Databricks",
        "Orquestracao com Airflow",
        "Terraform para provisionamento",
        "Modelagem dimensional e qualidade",
    ]
]


def test_pdf_de_duas_colunas_gera_aviso(tmp_path: Path) -> None:
    arquivo = escrever_pdf_duas_colunas(tmp_path / "cv.pdf", PARES)
    assert avisos_de(arquivo)


def test_pdf_de_uma_coluna_nao_gera_aviso(tmp_path: Path) -> None:
    arquivo = escrever_pdf(tmp_path / "cv.pdf", UMA_COLUNA)
    assert avisos_de(arquivo) == ()


def test_o_estrago_que_o_aviso_denuncia_e_real(tmp_path: Path) -> None:
    """Prova a assimetria que o aviso descreve, para ele não ser folclore.

    A mesma expressão que se forma no PDF de uma coluna **não** se forma quando as
    colunas se intercalam, embora as duas palavras continuem no texto. Se um dia
    o extrator passar a reconstruir a ordem de leitura, este teste cai — e é o
    sinal certo para revisar o ADR 0006 em vez de descobrir tarde.

    Note onde a expressão precisa estar para morrer: **atravessando a quebra de
    linha** da coluna estreita. Expressão que cabe inteira numa linha sobrevive à
    intercalação, e é por isso que o aviso diz que as expressões "não são
    confiáveis", e não que elas se perderam todas.
    """
    from ats_diff.adaptadores.leitor import ler_texto

    uma = escrever_pdf(
        tmp_path / "uma.pdf", [[esquerda for esquerda, _ in PARES]]
    )
    duas = escrever_pdf_duas_colunas(tmp_path / "duas.pdf", PARES)

    assert "delta lake" in expressoes_frequentes(ler_texto(uma), minimo=2)
    texto_de_duas = ler_texto(duas)
    assert "delta lake" not in expressoes_frequentes(texto_de_duas, minimo=2)
    assert "delta" in texto_de_duas.lower()
    assert "lake" in texto_de_duas.lower()


def test_arquivo_que_nao_abre_nao_vira_erro_pelo_aviso(tmp_path: Path) -> None:
    """Aviso é acessório: quem reclama de PDF quebrado é o leitor, não o detector."""
    arquivo = tmp_path / "cv.pdf"
    arquivo.write_text("isto nao e um PDF", encoding="utf-8")
    assert avisos_de_pdf(arquivo) == ()


def test_formato_sem_detector_nao_avisa_nada(tmp_path: Path) -> None:
    """`.txt` e `.docx` não têm o problema, e não pagam pela checagem."""
    arquivo = tmp_path / "cv.txt"
    arquivo.write_text("python e sql", encoding="utf-8")
    assert avisos_de(arquivo) == ()
    assert ".docx" not in DETECTORES
    assert ".pdf" in DETECTORES


# --- Na CLI ---------------------------------------------------------------


def _vaga(tmp_path: Path) -> Path:
    arquivo = tmp_path / "vaga.txt"
    arquivo.write_text("Delta Lake, Apache Spark, Python e SQL", encoding="utf-8")
    return arquivo


def test_comparar_mostra_o_aviso_e_o_relatorio(tmp_path: Path) -> None:
    """O aviso não impede o relatório — critério do ticket."""
    curriculo = escrever_pdf_duas_colunas(tmp_path / "cv.pdf", PARES)
    resultado = runner.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(_vaga(tmp_path))]
    )
    assert resultado.exit_code == 0
    assert "aviso:" in resultado.output
    assert "cobertura:" in resultado.output


def test_comparar_com_pdf_de_uma_coluna_nao_avisa(tmp_path: Path) -> None:
    curriculo = escrever_pdf(tmp_path / "cv.pdf", UMA_COLUNA)
    resultado = runner.invoke(
        app, ["comparar", "--curriculo", str(curriculo), "--vaga", str(_vaga(tmp_path))]
    )
    assert resultado.exit_code == 0
    assert "duas colunas" not in resultado.output


def test_termos_mostra_o_aviso(tmp_path: Path) -> None:
    """`termos` é a prova a olho que o aviso manda consultar; ele precisa avisar também."""
    arquivo = escrever_pdf_duas_colunas(tmp_path / "cv.pdf", PARES)
    resultado = runner.invoke(app, ["termos", "--arquivo", str(arquivo)])
    assert resultado.exit_code == 0
    assert "duas colunas" in resultado.output


def test_json_leva_o_aviso_dentro_do_json(tmp_path: Path) -> None:
    """Quem automatiza precisa da ressalva, e não pode receber lixo fora do JSON."""
    import json

    curriculo = escrever_pdf_duas_colunas(tmp_path / "cv.pdf", PARES)
    resultado = runner.invoke(
        app,
        [
            "comparar",
            "--curriculo",
            str(curriculo),
            "--vaga",
            str(_vaga(tmp_path)),
            "--formato",
            "json",
        ],
    )
    assert resultado.exit_code == 0
    carregado = json.loads(resultado.output)
    assert len(carregado["avisos"]) == 1
    assert "duas colunas" in carregado["avisos"][0]
