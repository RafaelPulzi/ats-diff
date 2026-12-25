"""CLI do ats-diff."""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from ats_diff import __version__
from ats_diff.adaptadores.leitor import (
    avisos_de,
    carregar_ruido,
    carregar_vocabulario,
    ler_texto,
)
from ats_diff.core import (
    Prioridade,
    Relatorio,
    Ruido,
    comparar,
    contar_termos,
    expressoes_frequentes,
    formas_de,
    formas_de_expressao,
    palavras_descartadas,
)
from ats_diff.core.vocabulario import Vocabulario
from ats_diff.erros import ErroDeUso

app = typer.Typer(help="Compara currículo com vaga e aponta o que falta.", no_args_is_help=True)
console = Console()

PASTA_DE_VOCABULARIO = Path("vocabulario")
CORES = {Prioridade.ALTA: "red", Prioridade.MEDIA: "yellow", Prioridade.BAIXA: "dim"}
SAIDA_DE_ERRO = 1
TERMOS_MOSTRADOS = 40


@contextmanager
def fronteira_de_erro() -> Iterator[None]:
    """Transforma erro de uso numa linha e num código de saída.

    Erro de uso é problema no arquivo ou na configuração que a pessoa escreveu, e
    a resposta certa é uma frase dizendo o que fazer. Qualquer outra exceção é
    defeito do programa, e aí o rastro de pilha é informação útil: essa sobe.

    Captura o tipo-raiz `ErroDeUso`, e não uma lista de subclasses, para que leitor
    novo e validação nova não exijam edição aqui.
    """
    try:
        yield
    except ErroDeUso as erro:
        console.print(f"[red]erro:[/] {erro}")
        raise typer.Exit(SAIDA_DE_ERRO) from None


class Formato(StrEnum):
    TABELA = "tabela"
    JSON = "json"


@app.command()
def versao() -> None:
    """Mostra a versão instalada."""
    console.print(f"ats-diff {__version__}")


@app.command("comparar")
def comparar_arquivos(
    curriculo: Annotated[Path, typer.Option("--curriculo", help="Arquivo do currículo.")],
    vaga: Annotated[Path, typer.Option("--vaga", help="Arquivo com a descrição da vaga.")],
    formato: Annotated[
        Formato, typer.Option(help="Saída para pessoa ou para máquina.")
    ] = Formato.TABELA,
    vocabulario: Annotated[
        Path, typer.Option(help="Pasta dos grupos de sinônimos e do ruído.")
    ] = PASTA_DE_VOCABULARIO,
) -> None:
    """Compara e mostra cobertura e lacunas (RF-05, RF-06)."""
    with fronteira_de_erro():
        grupos, ruido = _carregar(vocabulario)
        relatorio = comparar(ler_texto(curriculo), ler_texto(vaga), grupos, ruido)
        avisos = avisos_de(curriculo) + avisos_de(vaga)

    if formato is Formato.JSON:
        console.print_json(json.dumps(_como_json(relatorio, avisos), ensure_ascii=False))
        return

    _avisar(avisos)
    _avisar_conflitos(relatorio)
    console.print(
        f"cobertura: [bold]{relatorio.cobertura:.0f}%[/] (ponderada por citação) · "
        f"{relatorio.termos_cobertos} de {relatorio.termos_da_vaga} termos da vaga"
    )
    if not relatorio.lacunas:
        console.print("[green]nenhuma lacuna[/] — a vaga não pede termo que o currículo não diga")
        return

    tabela = Table(title="Falta no currículo (por prioridade)")
    tabela.add_column("Prioridade")
    tabela.add_column("Termo")
    tabela.add_column("Citações na vaga", justify="right")
    for lacuna in relatorio.lacunas:
        cor = CORES[lacuna.prioridade]
        tabela.add_row(
            f"[{cor}]{lacuna.prioridade.value}[/]", lacuna.termo, str(lacuna.citacoes_na_vaga)
        )
    console.print(tabela)
    console.print(f"\n[dim]{len(relatorio.lacunas_altas)} de prioridade alta[/]")


@app.command("termos")
def termos(
    arquivo: Annotated[Path, typer.Option("--arquivo", help="Texto a inspecionar.")],
    com_ruido: Annotated[
        bool,
        typer.Option(
            "--com-ruido", help="Mostra também o que o ruído de anúncio descartou, e por quê."
        ),
    ] = False,
    vocabulario: Annotated[
        Path, typer.Option(help="Pasta dos grupos de sinônimos e do ruído.")
    ] = PASTA_DE_VOCABULARIO,
) -> None:
    """Mostra o que a extração entendeu, para conferir a olho (RF-06).

    Existe porque normalização agressiva junta termo distinto em silêncio — e o
    único jeito de perceber é olhar. `--com-ruido` estende isso ao descarte do
    ADR 0005: sem essa janela, o arquivo de ruído viraria caixa-preta, e é no
    que ela mostra que o arquivo cresce.
    """
    with fronteira_de_erro():
        grupos, ruido = _carregar(vocabulario)
        ruido = ruido.sem_os_conflitos(grupos)
        texto = ler_texto(arquivo)
        _avisar(avisos_de(arquivo))

    como_escrito = formas_de(texto, ruido)
    tabela = Table(title=f"Termos extraídos de {arquivo.name}")
    tabela.add_column("Termo")
    tabela.add_column("Vezes", justify="right")
    for chave_do_termo, vezes in contar_termos(texto, ruido).most_common(TERMOS_MOSTRADOS):
        tabela.add_row(como_escrito.get(chave_do_termo, chave_do_termo), str(vezes))
    console.print(tabela)

    repetidas = expressoes_frequentes(texto, ruido=ruido)
    if repetidas:
        como_escrita = formas_de_expressao(texto, ruido)
        console.print(
            "\nexpressões repetidas: "
            + ", ".join(sorted(como_escrita.get(chave, chave) for chave in repetidas))
        )

    if com_ruido:
        _mostrar_descartes(texto, ruido)


def _avisar(avisos: tuple[str, ...]) -> None:
    """Mostra os limites de extração antes da tabela (ADR 0006).

    Antes, e não depois: o aviso muda como se lê o que vem a seguir, e aviso
    embaixo de uma tabela de quarenta linhas é aviso que ninguém viu.
    """
    for aviso in avisos:
        console.print(f"[yellow]aviso:[/] {aviso}")


def _mostrar_descartes(texto: str, ruido: Ruido) -> None:
    descartadas = palavras_descartadas(texto, ruido)
    if not descartadas:
        console.print("\n[dim]nada foi descartado como ruído de anúncio[/]")
        return
    tabela = Table(title="Descartado como ruído de anúncio (ADR 0005)")
    tabela.add_column("Termo")
    tabela.add_column("Vezes", justify="right")
    tabela.add_column("Categoria")
    for chave_do_termo, vezes in descartadas.most_common():
        tabela.add_row(chave_do_termo, str(vezes), ruido.categoria(chave_do_termo) or "")
    console.print(tabela)
    console.print(
        "\n[dim]termo técnico nesta tabela é erro do ruido.yaml — tire a linha de lá[/]"
    )


def _carregar(pasta: Path) -> tuple[Vocabulario, Ruido]:
    if not pasta.is_dir():
        return Vocabulario.vazio(), Ruido.vazio()
    return carregar_vocabulario(pasta), carregar_ruido(pasta)


def _avisar_conflitos(relatorio: Relatorio) -> None:
    """Diz em voz alta quando os dois arquivos discordam (decisão Q14)."""
    if not relatorio.conflitos_de_vocabulario:
        return
    console.print(
        "[yellow]aviso:[/] "
        + ", ".join(relatorio.conflitos_de_vocabulario)
        + " está no ruido.yaml e também num grupo de sinônimo — o grupo venceu"
    )


def _como_json(relatorio: Relatorio, avisos: tuple[str, ...] = ()) -> dict[str, object]:
    """O relatório para máquina. Os avisos entram **no JSON**, não no console.

    Imprimir o aviso fora do JSON sujaria a saída que outro programa vai ler, e
    omiti-lo esconderia de quem automatiza justamente a ressalva que o ADR 0006
    manda declarar.
    """
    return {
        "cobertura": round(relatorio.cobertura, 1),
        "avisos": list(avisos),
        "termos_da_vaga": relatorio.termos_da_vaga,
        "termos_cobertos": relatorio.termos_cobertos,
        "citacoes_da_vaga": relatorio.citacoes_da_vaga,
        "citacoes_cobertas": relatorio.citacoes_cobertas,
        "conflitos_de_vocabulario": list(relatorio.conflitos_de_vocabulario),
        "lacunas": [lacuna.model_dump(mode="json") for lacuna in relatorio.lacunas],
    }
