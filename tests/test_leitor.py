"""Especificação do adaptador de leitura: despacho por extensão e erros nomeados."""

from __future__ import annotations

from pathlib import Path

import pytest

from ats_diff.adaptadores.leitor import (
    LEITORES,
    ArquivoNaoEncontrado,
    FormatoDesconhecido,
    VocabularioInvalido,
    carregar_ruido,
    carregar_vocabulario,
    formatos_aceitos,
    ler_texto,
)
from ats_diff.erros import ErroDeUso


@pytest.mark.parametrize("nome", ["cv.txt", "cv.md", "cv.markdown", "cv"])
def test_le_os_formatos_de_texto(tmp_path: Path, nome: str) -> None:
    arquivo = tmp_path / nome
    arquivo.write_text("python e kubernetes", encoding="utf-8")
    assert ler_texto(arquivo) == "python e kubernetes"


def test_extensao_em_maiuscula_e_aceita(tmp_path: Path) -> None:
    arquivo = tmp_path / "CV.TXT"
    arquivo.write_text("python", encoding="utf-8")
    assert ler_texto(arquivo) == "python"


def test_formato_desconhecido_diz_quais_sao_aceitos(tmp_path: Path) -> None:
    arquivo = tmp_path / "cv.odt"
    arquivo.write_text("x", encoding="utf-8")
    with pytest.raises(FormatoDesconhecido, match="formatos aceitos"):
        ler_texto(arquivo)


def test_arquivo_inexistente_tem_erro_proprio(tmp_path: Path) -> None:
    """Distinto de formato desconhecido: o conserto é outro."""
    with pytest.raises(ArquivoNaoEncontrado, match="não existe"):
        ler_texto(tmp_path / "nao-existe.md")


def test_pasta_nao_e_arquivo(tmp_path: Path) -> None:
    with pytest.raises(ArquivoNaoEncontrado):
        ler_texto(tmp_path)


def test_todo_erro_de_leitura_e_erro_de_uso() -> None:
    """A CLI captura o tipo-raiz; subclasse nova não pode escapar da fronteira."""
    assert issubclass(FormatoDesconhecido, ErroDeUso)
    assert issubclass(ArquivoNaoEncontrado, ErroDeUso)
    assert issubclass(VocabularioInvalido, ErroDeUso)


def test_formatos_aceitos_sai_da_tabela_de_despacho() -> None:
    """Lista escrita à mão mentiria no dia em que alguém registrasse um leitor."""
    aceitos = formatos_aceitos()
    for extensao in LEITORES:
        assert (extensao or "sem extensão") in aceitos


def test_registrar_leitor_novo_nao_exige_editar_ler_texto(tmp_path: Path) -> None:
    """É o que o prefactor compra: formato novo é uma linha na tabela."""
    arquivo = tmp_path / "cv.inventado"
    arquivo.write_text("ignorado", encoding="utf-8")
    LEITORES[".inventado"] = lambda _: "texto do leitor novo"
    try:
        assert ler_texto(arquivo) == "texto do leitor novo"
    finally:
        del LEITORES[".inventado"]


def test_yaml_invalido_tem_erro_proprio(tmp_path: Path) -> None:
    (tmp_path / "tecnologias.yaml").write_text("grupos: [: :", encoding="utf-8")
    with pytest.raises(VocabularioInvalido, match="YAML"):
        carregar_vocabulario(tmp_path)


def test_yaml_que_nao_e_mapa_tem_erro_proprio(tmp_path: Path) -> None:
    (tmp_path / "ruido.yaml").write_text("- isto é uma lista", encoding="utf-8")
    with pytest.raises(VocabularioInvalido, match="chave"):
        carregar_ruido(tmp_path)


def test_pasta_de_vocabulario_sem_ruido_nao_quebra(tmp_path: Path) -> None:
    assert carregar_ruido(tmp_path).total_de_termos == 0
