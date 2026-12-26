"""Calibração opcional contra currículo e vaga **reais** (Fase 2).

Este arquivo **pula inteiro** quando a pasta de calibração não existe, e é assim
que ele tem que ser: currículo e vaga reais não entram no repositório (RNF-03),
então nem a máquina de outra pessoa nem a CI têm o que ler aqui. Quem quiser
rodá-lo aponta a variável de ambiente:

```bash
ATS_DIFF_CALIBRACAO=/caminho/fora/do/repo uv run pytest tests/test_calibracao_real.py -v
```

A pasta precisa de um `curriculo.<ext>` e ao menos um `vaga-*.<ext>`.

## O que este arquivo afirma, e o que não afirma

Ele **não** afirma números. Cobertura depende de qual vaga está na pasta, e um
limiar fixo aqui viraria um teste que quebra quando a pessoa troca de vaga — que
é justamente o uso normal da ferramenta.

Ele afirma **invariantes**: propriedades que têm que valer para qualquer par real
de currículo e vaga. São elas que pegam o defeito que o texto sintético do
`test_calibracao.py` não pega, porque documento real tem acento de verdade,
extração de PDF de verdade e repetição de verdade.

## O que a calibração de 2026-12-25 encontrou

Rodada contra o currículo real e três vagas do LinkedIn, a ferramenta deu:

| Vaga | Cobertura | Lacunas de prioridade alta |
|---|---|---|
| Databricks, em português | 58,8% | nenhuma |
| Databricks, **em inglês** | **8,0%** | `work`, `ability`, `team`, `experience`, `talent`… |
| Power BI, português institucional | 21,6% | `ia`, `accenture`, `brasil`, `desconto`, `grandes`… |

A primeira linha é saudável. As outras duas são o ADR 0005 se repetindo em
terreno que ele não cobriu: o `ruido.yaml` é quase todo em português, e vaga em
inglês passa inteira. Isso **não** está consertado, e não é este arquivo que
conserta — está registrado nas issues, e a asserção que faltaria aqui é o
critério de pronto delas.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from ats_diff.adaptadores.leitor import carregar_ruido, carregar_vocabulario, ler_texto
from ats_diff.core import comparar, contar_termos
from tests.conftest import PASTA_DE_VOCABULARIO

VARIAVEL = "ATS_DIFF_CALIBRACAO"
TERMOS_MINIMOS = 30


def _pasta() -> Path | None:
    bruto = os.environ.get(VARIAVEL)
    if not bruto:
        return None
    pasta = Path(bruto)
    return pasta if pasta.is_dir() else None


pytestmark = pytest.mark.skipif(
    _pasta() is None,
    reason=f"calibração real: defina {VARIAVEL} com a pasta de currículo e vagas, fora do repo",
)


def _curriculos() -> list[Path]:
    pasta = _pasta()
    return sorted(pasta.glob("curriculo.*")) if pasta else []


def _vagas() -> list[Path]:
    pasta = _pasta()
    return sorted(pasta.glob("vaga-*.*")) if pasta else []


@pytest.fixture
def curriculo() -> Path:
    arquivos = _curriculos()
    if not arquivos:
        pytest.skip("a pasta de calibração não tem nenhum curriculo.<ext>")
    return arquivos[0]


def test_o_curriculo_real_produz_termos(curriculo: Path) -> None:
    """A primeira coisa que pode dar errado, e a mais silenciosa.

    PDF sem camada de texto levanta `ExtracaoVazia`, e isso tem teste próprio. O
    que este caso pega é o degrau abaixo: extração que *funciona* e devolve pouco
    — meia dúzia de tokens de cabeçalho — e que seguiria adiante produzindo um
    relatório confiante sobre quase nada.
    """
    ruido = carregar_ruido(PASTA_DE_VOCABULARIO)
    assert len(contar_termos(ler_texto(curriculo), ruido)) >= TERMOS_MINIMOS


def test_o_curriculo_cobre_a_si_mesmo_por_inteiro(curriculo: Path) -> None:
    """O cenário C5 sobre texto real: cobertura 100% e nenhuma lacuna.

    Comparar um documento consigo mesmo é o teste mais forte que existe para a
    simetria da normalização, e só vale sobre texto real: se uma acentuação, um
    hífen ou um plural fosse tratado de um jeito na vaga e de outro no currículo,
    o número cairia abaixo de 100 aqui — e em nenhum texto sintético, onde a
    gente escreve as duas pontas e acerta as duas sem querer.
    """
    texto = ler_texto(curriculo)
    relatorio = comparar(
        texto,
        texto,
        carregar_vocabulario(PASTA_DE_VOCABULARIO),
        carregar_ruido(PASTA_DE_VOCABULARIO),
    )
    assert relatorio.cobertura == pytest.approx(100.0)
    assert not relatorio.lacunas


@pytest.mark.parametrize("vaga", _vagas(), ids=lambda caminho: caminho.stem)
def test_toda_vaga_real_produz_relatorio_coerente(curriculo: Path, vaga: Path) -> None:
    """Invariantes de contagem: o relatório não pode se contradizer.

    Cobertura entre 0 e 100, coberto nunca maior que o total, e lacuna existindo
    exatamente quando sobrou termo descoberto. São óbvios no papel e é por isso
    que valem: defeito de aritmética em relatório é o que ninguém confere a olho.
    """
    relatorio = comparar(
        ler_texto(curriculo),
        ler_texto(vaga),
        carregar_vocabulario(PASTA_DE_VOCABULARIO),
        carregar_ruido(PASTA_DE_VOCABULARIO),
    )
    assert 0.0 <= relatorio.cobertura <= 100.0
    assert relatorio.termos_cobertos <= relatorio.termos_da_vaga
    assert relatorio.citacoes_cobertas <= relatorio.citacoes_da_vaga
    descobertos = relatorio.termos_da_vaga - relatorio.termos_cobertos
    assert bool(relatorio.lacunas) == (descobertos > 0)


@pytest.mark.parametrize("vaga", _vagas(), ids=lambda caminho: caminho.stem)
def test_o_formato_de_origem_nao_muda_o_resultado(vaga: Path) -> None:
    """A afirmação que a Fase 2 fez: `.pdf`, `.docx` e `.txt` dão o mesmo número.

    Pula quando há um formato só na pasta — não dá para comparar o que não existe.
    Pôr o mesmo currículo em dois formatos é o jeito de ligar este caso.
    """
    arquivos = _curriculos()
    if len(arquivos) < 2:
        pytest.skip("só há um formato de currículo na pasta; nada a comparar")

    grupos = carregar_vocabulario(PASTA_DE_VOCABULARIO)
    ruido = carregar_ruido(PASTA_DE_VOCABULARIO)
    texto_da_vaga = ler_texto(vaga)
    coberturas = {
        arquivo.suffix: comparar(ler_texto(arquivo), texto_da_vaga, grupos, ruido).cobertura
        for arquivo in arquivos
    }
    assert len(set(coberturas.values())) == 1, coberturas
