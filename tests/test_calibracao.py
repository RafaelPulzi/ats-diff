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

from ats_diff.core import Ruido, Vocabulario, comparar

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
