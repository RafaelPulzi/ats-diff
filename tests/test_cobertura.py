from __future__ import annotations

import pytest
from pydantic import ValidationError

from ats_diff.core import Prioridade, Ruido, comparar
from ats_diff.core.vocabulario import Vocabulario

VAGA = """
Buscamos pessoa com kubernetes, kubernetes em produção, kubernetes gerenciado,
kubernetes na nuvem. Também observabilidade, observabilidade de serviços e
observabilidade distribuída. Desejável terraform e terraform modules. Grafana.
"""


def test_curriculo_que_cobre_tudo_nao_tem_lacuna() -> None:
    # Cenário C5.
    relatorio = comparar(VAGA, VAGA)
    assert relatorio.lacunas == ()
    assert relatorio.cobertura == 100.0


def test_termo_muito_citado_e_ausente_vira_prioridade_alta() -> None:
    # Cenário C4.
    relatorio = comparar("desenvolvi em python e sql", VAGA)
    altas = {lacuna.termo for lacuna in relatorio.lacunas_altas}
    assert "kubernetes" in altas
    assert "observabilidade" in altas


def test_prioridade_segue_as_citacoes() -> None:
    relatorio = comparar("python", VAGA)
    por_termo = {lacuna.termo: lacuna for lacuna in relatorio.lacunas}
    assert por_termo["grafana"].prioridade is Prioridade.BAIXA
    assert por_termo["grafana"].citacoes_na_vaga == 1
    assert por_termo["kubernetes"].prioridade is Prioridade.ALTA


def test_vocabulario_fecha_lacuna_de_sinonimo(vocabulario: Vocabulario) -> None:
    # Cenário C3: o currículo diz "monitoramento", a vaga pede "observabilidade".
    curriculo = "montei monitoramento de serviços e kubernetes"
    sem_grupos = comparar(curriculo, VAGA)
    com_grupos = comparar(curriculo, VAGA, vocabulario)

    faltando_sem = {lacuna.termo for lacuna in sem_grupos.lacunas}
    faltando_com = {lacuna.termo for lacuna in com_grupos.lacunas}

    assert "observabilidade" in faltando_sem
    assert "observabilidade" not in faltando_com
    assert com_grupos.cobertura > sem_grupos.cobertura


def test_lacunas_vem_ordenadas_por_citacao() -> None:
    relatorio = comparar("python", VAGA)
    citacoes = [lacuna.citacoes_na_vaga for lacuna in relatorio.lacunas]
    assert citacoes == sorted(citacoes, reverse=True)


def test_vaga_vazia_e_cobertura_total() -> None:
    relatorio = comparar("qualquer currículo", "")
    assert relatorio.termos_da_vaga == 0
    assert relatorio.cobertura == 100.0


def test_curriculo_vazio_deixa_tudo_em_lacuna() -> None:
    relatorio = comparar("", VAGA)
    assert relatorio.termos_cobertos == 0
    assert relatorio.cobertura == 0.0


def test_relatorio_e_imutavel() -> None:
    relatorio = comparar("python", VAGA)
    with pytest.raises(ValidationError, match="frozen"):
        relatorio.termos_cobertos = 99


def test_expressao_coberta_pelas_partes_nao_e_lacuna() -> None:
    """Decisão Q10: a vaga escreve "Python & SQL", o currículo diz as duas em frases distintas.

    Cobrar a colocação exata seria pedir que a pessoa copiasse a frase da vaga
    para dentro do currículo — a borda do ADR 0003.
    """
    vaga = "vaga de python sql. buscamos python sql no time."
    relatorio = comparar("trabalhei com python em projetos de dados e com sql em relatórios", vaga)
    assert "python sql" not in {lacuna.termo for lacuna in relatorio.lacunas}


def test_expressao_com_uma_parte_ausente_continua_lacuna() -> None:
    vaga = "experiência em apache airflow. uso diário de apache airflow."
    relatorio = comparar("trabalhei com apache spark", vaga)
    assert "airflow" in {lacuna.termo for lacuna in relatorio.lacunas}


def test_cobertura_e_ponderada_por_citacao() -> None:
    """Decisão Q17: termo citado quatro vezes pesa quatro, não um.

    Contar termo tratava "wellhub" e "bigquery" como iguais; é o que afundava o
    número numa vaga verbosa (questão Q4 do SPEC).
    """
    vaga = "kubernetes em produção. kubernetes na nuvem. kubernetes aqui. kubernetes. grafana."
    tem_o_que_importa = comparar("kubernetes", vaga)
    tem_o_acessorio = comparar("grafana", vaga)

    # Pela contagem antiga os dois currículos empatavam: um termo coberto cada.
    assert tem_o_que_importa.termos_cobertos == tem_o_acessorio.termos_cobertos
    # Ponderado por citação, não empatam — e é esse o ponto.
    assert tem_o_que_importa.citacoes_cobertas == 4
    assert tem_o_acessorio.citacoes_cobertas == 1
    assert tem_o_que_importa.cobertura > tem_o_acessorio.cobertura


def test_contagem_de_termo_continua_visivel_como_conferencia() -> None:
    relatorio = comparar("kubernetes", "kubernetes kubernetes grafana")
    assert relatorio.termos_da_vaga == 2
    assert relatorio.termos_cobertos == 1
    assert relatorio.citacoes_da_vaga == 3
    assert relatorio.citacoes_cobertas == 2


def test_conflito_entre_ruido_e_vocabulario_e_relatado(vocabulario: Vocabulario) -> None:
    """Decisão Q14: o grupo de sinônimo vence, e o relatório diz que venceu."""
    ruido = Ruido([("generico de triagem", ["kubernetes"])])
    relatorio = comparar("python", "kubernetes kubernetes", vocabulario, ruido)
    assert relatorio.conflitos_de_vocabulario == ("kubernetes",)
    assert "kubernetes" in {lacuna.termo for lacuna in relatorio.lacunas}
