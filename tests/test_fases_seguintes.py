"""O que as fases 2 a 4 têm que provar (RF-07 a RF-09)."""

from __future__ import annotations

from tests.conftest import pendente


@pendente(2, "ler currículo em PDF preservando a ordem do texto (RF-07)")
def test_le_pdf() -> None:
    raise AssertionError("Fase 2")


@pendente(2, "ler currículo em .docx (RF-07)")
def test_le_docx() -> None:
    raise AssertionError("Fase 2")


@pendente(3, "embeddings locais sugerem par de sinônimo não declarado (RF-08)")
def test_sugere_grupo_de_sinonimo() -> None:
    raise AssertionError("Fase 3")


@pendente(3, "o par sugerido entra no vocabulário por decisão humana (ADR 0001)")
def test_sugestao_nao_colapsa_sozinha() -> None:
    raise AssertionError("Fase 3")


@pendente(4, "comparar duas versões do currículo e mostrar o ganho de cobertura (RF-09)")
def test_historico_entre_versoes() -> None:
    raise AssertionError("Fase 4")
