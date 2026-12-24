"""Especificação da leitura de PDF de uma coluna (RF-07, Fase 2).

As fixtures são **geradas em tempo de execução** por `tests/pdf_minimo.py`: o
`.gitignore` proíbe `*.pdf` por causa do RNF-03.

Os testes afirmam sobre o **texto extraído e os termos resultantes**, nunca sobre
qual objeto do `pypdf` foi percorrido. Trocar a biblioteca amanhã não pode exigir
editar nada aqui.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ats_diff.adaptadores.documentos import importar
from ats_diff.adaptadores.erros import DependenciaAusente, ErroDeLeitura
from ats_diff.adaptadores.leitor import formatos_aceitos, ler_texto
from ats_diff.core import contar_termos, expressoes_frequentes, termos_de
from tests.pdf_minimo import escrever_pdf, escrever_pdf_palavra_a_palavra


def test_le_uma_pagina(tmp_path: Path) -> None:
    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["Pipelines em Python e SQL"]])
    assert "Pipelines em Python e SQL" in ler_texto(arquivo)


def test_le_todas_as_paginas(tmp_path: Path) -> None:
    arquivo = escrever_pdf(
        tmp_path / "cv.pdf",
        [["Python e SQL"], ["Databricks e Delta Lake"], ["Airflow e Terraform"]],
    )
    termos = set(termos_de(ler_texto(arquivo)))
    assert {"python", "sql", "databrick", "airflow", "terraform"} <= termos


def test_paginas_saem_na_ordem_do_documento(tmp_path: Path) -> None:
    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["primeira"], ["segunda"], ["terceira"]])
    texto = ler_texto(arquivo)
    assert texto.index("primeira") < texto.index("segunda") < texto.index("terceira")


def test_linhas_saem_na_ordem_dentro_da_pagina(tmp_path: Path) -> None:
    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["antes", "meio", "depois"]])
    texto = ler_texto(arquivo)
    assert texto.index("antes") < texto.index("meio") < texto.index("depois")


def test_expressao_de_duas_palavras_se_forma_dentro_da_linha(tmp_path: Path) -> None:
    """A adjacência tem que sobreviver à extração, senão o n-grama não existe."""
    arquivo = escrever_pdf(
        tmp_path / "vaga.pdf",
        [["Delta Lake na ingestao", "Delta Lake no processamento", "Delta Lake na saida"]],
    )
    expressoes = expressoes_frequentes(ler_texto(arquivo), minimo=2)
    assert "delta lake" in expressoes


def test_expressao_atravessa_a_quebra_de_pagina(tmp_path: Path) -> None:
    """A quebra de página **não** é barreira de adjacência, e isso é deliberado.

    O documento é tratado como uma sequência de tokens: nem quebra de linha, nem
    de parágrafo, nem de página separam vizinhos — a mesma regra que o `.docx` já
    seguia. Pôr barreira só na página seria divergência, e perderia a frase que
    continua na página seguinte, que é mais comum num currículo do que a
    vizinhança acidental que a barreira evitaria.
    """
    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["delta"], ["lake"]] * 3)
    assert "delta lake" in expressoes_frequentes(ler_texto(arquivo), minimo=2)


def test_espacamento_irregular_nao_altera_os_termos(tmp_path: Path) -> None:
    """O ponto do ticket: nada de "consertar" espaçamento.

    Na calibração da Fase 1 o `pypdf` devolveu um currículo real com `\\n \\n`
    entre palavras. A tokenização é por expressão regular sobre caracteres de
    palavra, então o espaçamento não a alcança. Este teste trava a propriedade
    para ninguém escrever um reparo e introduzir defeito onde não havia nenhum.
    """
    palavras = ["engenharia", "de", "dados", "com", "Databricks", "e", "Delta", "Lake"]
    arquivo = escrever_pdf_palavra_a_palavra(tmp_path / "cv.pdf", palavras)

    extraido = ler_texto(arquivo)
    limpo = " ".join(palavras)
    sujo = limpo.replace(" ", "\n \n")

    assert termos_de(extraido) == termos_de(limpo)
    assert termos_de(sujo) == termos_de(limpo)
    assert contar_termos(sujo) == contar_termos(limpo)


def test_expressao_se_forma_mesmo_com_espacamento_irregular() -> None:
    """A adjacência é de token, não de espaço: `\\n \\n` não quebra o n-grama."""
    limpo = "Delta Lake aqui. Delta Lake ali. Delta Lake acola."
    sujo = limpo.replace(" ", "\n \n")
    assert expressoes_frequentes(sujo, minimo=2) == expressoes_frequentes(limpo, minimo=2)


def test_pdf_entra_nos_formatos_aceitos() -> None:
    assert ".pdf" in formatos_aceitos()


def test_arquivo_original_nao_e_modificado(tmp_path: Path) -> None:
    arquivo = escrever_pdf(tmp_path / "cv.pdf", [["python"]])
    antes = arquivo.read_bytes()
    ler_texto(arquivo)
    assert arquivo.read_bytes() == antes


def test_pdf_que_nao_abre_falha_sem_rastro_de_pilha(tmp_path: Path) -> None:
    """Arquivo com a extensão certa e o conteúdo errado é erro de uso, não defeito."""
    arquivo = tmp_path / "cv.pdf"
    arquivo.write_text("isto nao e um PDF", encoding="utf-8")
    with pytest.raises(ErroDeLeitura) as capturado:
        ler_texto(arquivo)
    assert "não abre como PDF" in str(capturado.value)


def test_dependencia_ausente_nomeia_o_comando_de_instalacao() -> None:
    with pytest.raises(DependenciaAusente) as capturado:
        importar("pypdf_que_nao_existe", "pypdf")
    assert "uv sync --extra documentos" in str(capturado.value)
