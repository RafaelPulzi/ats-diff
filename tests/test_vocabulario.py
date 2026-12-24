from __future__ import annotations

from pathlib import Path

from ats_diff.adaptadores.leitor import carregar_vocabulario
from ats_diff.core.vocabulario import Vocabulario, chave_de_expressao


def test_termo_do_grupo_vira_canonico(vocabulario: Vocabulario) -> None:
    canonico = chave_de_expressao("observabilidade")
    assert vocabulario.canonizar(chave_de_expressao("monitoramento")) == canonico
    assert vocabulario.canonizar(chave_de_expressao("observability")) == canonico
    assert vocabulario.canonizar(chave_de_expressao("k8s")) == chave_de_expressao("kubernetes")


def test_canonico_guarda_a_forma_de_exibicao(vocabulario: Vocabulario) -> None:
    # Sem isto o relatório mostraria a chave, que pode não ser uma palavra.
    assert vocabulario.exibicao(chave_de_expressao("observabilidade")) == "observabilidade"
    assert vocabulario.exibicao(chave_de_expressao("kubernetes")) == "kubernetes"


def test_termo_fora_de_grupo_fica_como_esta(vocabulario: Vocabulario) -> None:
    assert vocabulario.canonizar("terraform") == "terraform"
    assert vocabulario.exibicao("terraform") is None


def test_vocabulario_normaliza_o_que_recebe() -> None:
    # Grupo escrito com acento e maiúscula tem de casar com o texto normalizado.
    grupos = Vocabulario([["Integração Contínua", "CI/CD"]])
    assert grupos.canonizar("ci/cd") == chave_de_expressao("integracao continua")


def test_vocabulario_vazio_nao_colapsa_nada() -> None:
    vazio = Vocabulario.vazio()
    assert vazio.canonizar("monitoramento") == "monitoramento"
    assert vazio.total_de_termos == 0


def test_grupo_vazio_e_ignorado() -> None:
    assert Vocabulario([[], ["python"]]).total_de_termos == 1


def test_arquivo_de_vocabulario_do_repositorio_carrega() -> None:
    # O arquivo versionado precisa estar válido: ele é parte da decisão (ADR 0001).
    raiz = Path(__file__).resolve().parents[1]
    carregado = carregar_vocabulario(raiz / "vocabulario")
    assert carregado.total_de_termos > 10
    assert carregado.canonizar(chave_de_expressao("k8s")) == chave_de_expressao("kubernetes")
