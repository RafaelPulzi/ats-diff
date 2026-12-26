"""O critério de pronto da Fase 1 (decisão Q12).

O critério antigo era "rodar contra uma vaga real e a saída fazer sentido a olho".
Ele falhou: a saída não fazia sentido, e nada na suíte percebeu — os 36 testes
estavam verdes enquanto a ferramenta relatava 22% de cobertura para um currículo
que atendia a vaga, com `desenvolver` e `solucoes` como lacuna de prioridade alta.

Currículo e vaga reais não entram no repositório (RNF-03). O que entra é esta
vaga **sintética**, que imita a estrutura das duas vagas de calibração de
2026-12-24: cabeçalho de secção, bloco de benefícios, verbos no infinitivo,
prosa institucional — e três tecnologias que o currículo não tem.

Se este teste ficar vermelho, a extração regrediu para o estado de antes.
"""

from __future__ import annotations

import pytest

from ats_diff.adaptadores.leitor import carregar_vocabulario
from ats_diff.core import Ruido, Vocabulario, comparar
from tests.conftest import PASTA_DE_VOCABULARIO

AUSENTES = {"airflow", "bigquery", "terraform"}

VAGA = """
Engenheiro de Dados Pleno — Híbrido em São Paulo

Sobre a vaga
Como Engenheiro de Dados, você fará parte de um time estratégico.
Together we do what matters.

Benefícios
Vale refeição, convênio médico e odontológico, seguro de vida, previdência
privada, auxílio creche, Wellhub, mentoria de carreira e Birthday Off.

Responsabilidades
Desenvolver e manter pipelines em Airflow;
Criar e otimizar modelos no BigQuery;
Implementar e versionar infraestrutura com Terraform;
Garantir a qualidade dos dados e apresentar soluções ao time.

Requisitos obrigatórios
Experiência sólida com Airflow e BigQuery;
Conhecimentos avançados em Python e SQL;
Vivência com Terraform;
Perfil colaborativo e orientado a resultados.

Diferenciais
Certificação em Airflow;
Modelagem avançada no BigQuery;
Módulos reaproveitáveis em Terraform.

Informações adicionais
Contrato: híbrido. Período: tempo integral. Jornada: 2 dias presenciais por semana.
Salário a combinar.
"""

CURRICULO = """
Desenvolvedor de dados. Construí pipelines em Python e SQL, com Pandas e
modelagem de dados. Mantive a qualidade dos dados em produção.
"""


def test_lacunas_de_prioridade_alta_sao_exatamente_as_tecnologias(
    ruido: Ruido, vocabulario: Vocabulario
) -> None:
    """A manchete do relatório tem que ser tecnologia, e só tecnologia."""
    relatorio = comparar(CURRICULO, VAGA, vocabulario, ruido)
    altas = {lacuna.termo for lacuna in relatorio.lacunas_altas}
    assert altas == AUSENTES


def test_nenhum_verbo_de_anuncio_aparece_como_lacuna(
    ruido: Ruido, vocabulario: Vocabulario
) -> None:
    relatorio = comparar(CURRICULO, VAGA, vocabulario, ruido)
    termos = {lacuna.termo for lacuna in relatorio.lacunas}
    assert not termos & {"desenvolver", "manter", "criar", "implementar", "garantir", "apresentar"}


def test_nenhum_beneficio_aparece_como_lacuna(ruido: Ruido, vocabulario: Vocabulario) -> None:
    relatorio = comparar(CURRICULO, VAGA, vocabulario, ruido)
    termos = {lacuna.termo for lacuna in relatorio.lacunas}
    assert not termos & {"wellhub", "creche", "refeicao", "previdencia", "birthday"}


def test_o_ruido_nao_infla_o_denominador(ruido: Ruido, vocabulario: Vocabulario) -> None:
    """A queixa original da questão Q4 do SPEC: vaga verbosa derrubava o número."""
    com_ruido = comparar(CURRICULO, VAGA, vocabulario, Ruido.vazio())
    sem_ruido = comparar(CURRICULO, VAGA, vocabulario, ruido)

    assert sem_ruido.termos_da_vaga < com_ruido.termos_da_vaga / 2
    assert sem_ruido.cobertura > com_ruido.cobertura


# --- Vaga em inglês (calibração de 2026-12-25) ----------------------------
#
# Acrescentada depois que a calibração contra uma vaga real **em inglês** deu
# 8,0% de cobertura para um currículo que atende a vaga, com `work`, `ability`,
# `team` e `experience` como lacuna de prioridade alta. Era o ADR 0005 se
# repetindo num terreno que ele não cobria: o `ruido.yaml` tinha sido semeado
# contra vagas em português.
#
# O currículo abaixo é **em português** de propósito. É o caso brasileiro real —
# vaga internacional, currículo nacional — e o que ele exige não é só ruído: é
# também o vocabulário PT↔EN do ADR 0001. Sem os dois, este bloco fica vermelho,
# e cada teste daqui diz qual dos dois faltou.

AUSENTES_EN = {"airflow", "bigquery", "terraform"}

VAGA_EN = """
Senior Data Engineer — Remote, Latin America

About Acme

Acme is your AI-native engineering partner, built to turn capability into
certainty. We close that gap with elite vetted talent and transparent execution
that shows value every step of the way.

We're Most Proud Of

Offering life-changing career opportunities to talented software professionals.
Building highly-skilled software development teams for the world's greatest
companies. Our 4.1-star rating on Glassdoor.

The Opportunity

Join our talent network and work alongside our client's existing designers and
engineers on a daily basis.

What We're Looking For

3+ years of professional experience in data engineering, building and
maintaining production-scale data pipelines with Airflow.
Has designed, built and optimized production BigQuery models for large-scale
datasets, and managed cloud workflows with Terraform.
Has written and tuned BigQuery queries, scheduled them in Airflow, and
versioned the Terraform modules that provision them.
Experience operating Airflow, BigQuery and Terraform in production.
Intermediate English or higher is required. Advanced English is a plus.
Bachelor's or technical degree in a related field (completed or in progress).
Ability to take extreme ownership over your work. Forensic attention to detail.
A positive mindset and a can-do attitude.

What We Offer

Competitive pay. 100% remote work. Continuing education opportunities.

Our talent network is committed to fostering a diverse, inclusive and accessible
environment. We welcome individuals of all races, religions and genders.
"""

CURRICULO_PT = """
Engenheiro de dados. Construí pipelines de dados em Python e SQL, com
modelagem de dados e processamento em Spark. Mantive a qualidade dos dados em
produção e cuidei da ingestão.
"""


@pytest.fixture
def vocabulario_do_repositorio() -> Vocabulario:
    """O `tecnologias.yaml` de verdade, não a fixture mínima.

    O caso PT↔EN só faz sentido contra o arquivo real, porque é o conteúdo dele
    que está sendo verificado: são os grupos declarados lá que impedem
    `data engineering` de virar lacuna para quem escreveu "engenharia de dados".
    """
    return carregar_vocabulario(PASTA_DE_VOCABULARIO)


def test_vaga_em_ingles_tambem_prioriza_so_tecnologia(
    ruido: Ruido, vocabulario_do_repositorio: Vocabulario
) -> None:
    """A manchete tem que ser tecnologia nos dois idiomas, não só em português."""
    relatorio = comparar(CURRICULO_PT, VAGA_EN, vocabulario_do_repositorio, ruido)
    assert {lacuna.termo for lacuna in relatorio.lacunas_altas} == AUSENTES_EN


def test_nenhum_verbo_de_anuncio_em_ingles_aparece_como_lacuna(
    ruido: Ruido, vocabulario: Vocabulario
) -> None:
    relatorio = comparar(CURRICULO_PT, VAGA_EN, vocabulario, ruido)
    termos = {lacuna.termo for lacuna in relatorio.lacunas}
    assert not termos & {"build", "building", "built", "work", "working", "join", "looking"}


def test_nenhum_generico_de_triagem_em_ingles_aparece_como_lacuna(
    ruido: Ruido, vocabulario: Vocabulario
) -> None:
    """`experience`, `ability` e `team` foram prioridade alta na calibração."""
    relatorio = comparar(CURRICULO_PT, VAGA_EN, vocabulario, ruido)
    termos = {lacuna.termo for lacuna in relatorio.lacunas}
    assert not termos & {"experience", "ability", "team", "talent", "career", "opportunities"}


def test_fragmento_de_contracao_nao_vira_termo(ruido: Ruido, vocabulario: Vocabulario) -> None:
    """`We're` é tokenizado como `we` + `re`, e `re` chegou a ser termo de uma vaga."""
    relatorio = comparar(CURRICULO_PT, VAGA_EN, vocabulario, ruido)
    assert "re" not in {lacuna.termo for lacuna in relatorio.lacunas}


def test_curriculo_em_portugues_cobre_vaga_em_ingles(
    ruido: Ruido, vocabulario_do_repositorio: Vocabulario
) -> None:
    """Tradução não é lacuna, e quem resolve isso é o vocabulário (ADR 0001).

    O currículo diz "engenheiro de dados", "modelagem" e "dados"; a vaga pede
    `data engineering`, `modeling` e `data`. Sem os grupos PT↔EN isso vira
    lacuna — e vira errado, porque a pessoa tem a competência.
    """
    relatorio = comparar(CURRICULO_PT, VAGA_EN, vocabulario_do_repositorio, ruido)
    termos = {lacuna.termo for lacuna in relatorio.lacunas}
    assert not termos & {"data", "engineering", "engineers", "data engineering", "modeling"}


def test_o_ruido_em_ingles_tambem_desinfla_o_denominador(
    ruido: Ruido, vocabulario_do_repositorio: Vocabulario
) -> None:
    """O mesmo efeito do grupo em português, medido na vaga em inglês."""
    com_ruido = comparar(CURRICULO_PT, VAGA_EN, vocabulario_do_repositorio, Ruido.vazio())
    sem_ruido = comparar(CURRICULO_PT, VAGA_EN, vocabulario_do_repositorio, ruido)

    assert sem_ruido.termos_da_vaga < com_ruido.termos_da_vaga / 2
    assert sem_ruido.cobertura > com_ruido.cobertura
