"""Normalização e extração (RF-01 a RF-03).

A ideia que faz esta parte funcionar: **a chave de comparação não precisa ser uma
palavra correta, precisa ser consistente**. "kubernetes" reduz para uma chave que
não é português nem inglês, e isso é irrelevante — currículo e vaga reduzem do
mesmo jeito, então casam. O que a pessoa lê no relatório é a forma original mais
frequente, não a chave.

As palavras vazias daqui são **gramaticais** — artigo, preposição, conjunção —, e
só isso. Elas não mudam por vaga lida e não são decisão de ninguém. O ruído de
anúncio ("desenvolver", "wellhub", "responsabilidades") é decisão de domínio e
mora em `vocabulario/ruido.yaml`, pelo ADR 0005: chega aqui como um `Ruido`.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - só para o verificador de tipos
    from ats_diff.core.ruido import Ruido

# Palavras vazias de português e inglês: vaga brasileira mistura os dois idiomas.
# Em texto corrido, para serem fáceis de revisar; separadas em tempo de importação.
_VAZIAS_PT = (
    "a as o os um uma uns umas de do da dos das em no na nos nas por para com sem sobre"
    " e ou mas que se ao aos pelo pela como mais menos muito pouco ja nao sim ser"
    " seu sua seus suas voce voces nosso nossa nossos nossas este esta esse essa isso"
    " ate entre desta deste dessa desse onde quando quem qual quais ha sao esta estao"
)
_VAZIAS_EN = (
    "the of and or to in on for with without at by from is are be been as that this"
    " these those an it its will shall can may should would our your their you we they"
    " what which who when where how do does did have has had not no yes all any each"
    # Acrescentadas em 2026-12-25: a calibração contra vaga em inglês mostrou
    # `into`, `now`, `over` e `most` como lacuna de prioridade alta. Elas são
    # gramaticais — por isso moram aqui, e não no `ruido.yaml` (ADR 0005).
    " into over under above through within across per via about between during before"
    " after against upon among toward towards out up also such other another own"
    " same only very too just now then there here again once one while than whether because"
    " however therefore both few some many much several most every am was were being"
    " having must might could ought them us him her his she he me my mine yours ours"
    " theirs itself himself herself yourself themselves ourselves whom whose if else"
    # Fragmento de contração: `We're` é tokenizado como `we` + `re`, porque o
    # apóstrofo não é caractere de palavra. `re` chegou a ser termo de uma vaga
    # real. Lista curada e não regra sobre apóstrofo, pelo motivo do ADR 0005:
    # a regra atropelaria `client's` → `client`, que é extração correta.
    " re ll ve nt don doesn didn isn aren wasn weren won hasn haven hadn couldn"
    " shouldn wouldn ain"
)

PALAVRAS_VAZIAS = frozenset(f"{_VAZIAS_PT} {_VAZIAS_EN}".split())

PALAVRA = re.compile(r"[a-z0-9][a-z0-9+#./-]*")
SO_LETRAS = re.compile(r"^[a-z]+$")
TAMANHO_MINIMO = 2

# Resto de URL (ADR 0007). O tokenizador aceita ponto e barra de propósito, para
# não partir `node.js` nem `ci/cd` — e o preço era `www.linkedin.com/jobs/view/4503720793`
# virar um termo. Ponto **e** barra na mesma palavra é o que separa um caso do
# outro: `ci/cd` e `spark/pyspark` não têm ponto, `node.js` não tem barra.
PROTOCOLOS = frozenset({"http", "https"})

# Número puro (ADR 0007, questão Q5 do SPEC). `10500.00`, de "Salário: 10500.00",
# virava lacuna. Aceita decimal e o sufixo de `100%` e `3+`.
SO_NUMERO = re.compile(r"^[0-9]+([.,][0-9]+)*[+%]?$")
# Questão Q2: duas ocorrências já indicam expressão deliberada numa vaga curta.
REPETICOES_PARA_EXPRESSAO = 2
TAMANHOS_DE_EXPRESSAO = (2, 3)


def normalizar(texto: str) -> str:
    """Minúsculas e sem acento (RF-01, cenário C1)."""
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", texto.lower())
        if not unicodedata.combining(caractere)
    )


def chave(palavra: str) -> str:
    """A forma usada para comparar. Pode não ser uma palavra; precisa ser estável.

    Só mexe em palavra formada apenas por letras: `node.js` e `ci/cd` ficam
    intactos, porque ali o `s` final não é plural. Por que não um stemmer de
    verdade: ADR 0004.
    """
    if not SO_LETRAS.match(palavra) or len(palavra) <= 3:
        return palavra
    if palavra.endswith("ss"):
        return palavra
    if palavra.endswith("s"):
        return palavra[:-1]
    return palavra


def palavras_cruas(texto: str) -> list[str]:
    """As palavras do texto, normalizadas e sem as vazias gramaticais.

    A pontuação de borda cai fora: `Grafana.` no fim da frase é o termo `grafana`,
    e manter o ponto faria o relatório pedir um termo que não existe. Ainda **com**
    o ruído de anúncio: quem filtra isso é `palavras_de`.
    """
    limpas = (palavra.rstrip("./-") for palavra in PALAVRA.findall(normalizar(texto)))
    return [
        palavra
        for palavra in limpas
        if len(palavra) >= TAMANHO_MINIMO
        and palavra not in PALAVRAS_VAZIAS
        and not e_resto_de_url(palavra)
    ]


def e_resto_de_url(palavra: str) -> bool:
    """Um endereço que sobrou do texto da vaga, e nunca uma tecnologia (ADR 0007)."""
    return palavra in PROTOCOLOS or ("." in palavra and "/" in palavra)


def e_numero_puro(palavra: str) -> bool:
    """Só dígitos, com decimal ou sufixo. `27001` é número puro; `s3` e `3d` não."""
    return SO_NUMERO.match(palavra) is not None


def palavras_de(texto: str, ruido: Ruido | None = None) -> list[str]:
    """As palavras que viram termo, na forma original, já sem o ruído de anúncio.

    O descarte é aqui, na extração, e não no relatório (decisão Q13): palavra de
    ruído não entra no denominador da cobertura, senão o número continua diluído
    por "wellhub" e "previdência privada". O que foi descartado continua
    inspecionável por `palavras_descartadas`.
    """
    if ruido is None:
        return palavras_cruas(texto)
    return [palavra for palavra in palavras_cruas(texto) if not ruido.contem(chave(palavra))]


def palavras_isoladas(texto: str, ruido: Ruido | None = None) -> list[str]:
    """As palavras que viram termo **sozinhas**. Número puro fica de fora (ADR 0007).

    A divergência entre esta função e `palavras_de` é a decisão da questão Q5, e
    é toda a sutileza dela: `10500.00` não é competência de ninguém e não pode
    ser lacuna, mas `27001` precisa continuar existindo para que `iso 27001` se
    forme como expressão. Então o número sai da contagem de termo e permanece na
    **sequência**, que é de onde `_janelas` tira a vizinhança.

    Descartar o número na sequência também teria aproximado `iso` de qualquer
    palavra que viesse depois do número, inventando uma expressão que o texto
    não tem.
    """
    return [palavra for palavra in palavras_de(texto, ruido) if not e_numero_puro(palavra)]


def palavras_descartadas(texto: str, ruido: Ruido) -> Counter[str]:
    """O que o ruído tirou, por chave — a janela de `termos --com-ruido`.

    Sem isto o arquivo de ruído viraria caixa-preta, e é justamente contra o
    silêncio da normalização que o comando `termos` existe.
    """
    return Counter(
        chave(palavra) for palavra in palavras_cruas(texto) if ruido.contem(chave(palavra))
    )


def termos_de(texto: str, ruido: Ruido | None = None) -> list[str]:
    """As chaves de comparação, em ordem de aparição (RF-02).

    Sobre `palavras_isoladas`, e não sobre `palavras_de`: número puro não é termo
    (ADR 0007). A expressão, que é montada em `_janelas`, continua vendo o número.
    """
    return [chave(palavra) for palavra in palavras_isoladas(texto, ruido)]


def contar_termos(texto: str, ruido: Ruido | None = None) -> Counter[str]:
    """Quantas vezes cada chave aparece. A contagem é o que define a prioridade."""
    return Counter(termos_de(texto, ruido))


def formas_de(texto: str, ruido: Ruido | None = None) -> dict[str, str]:
    """Para cada chave, a forma original mais frequente — é o que o relatório mostra.

    Sem isso, o relatório mandaria a pessoa procurar "kubernete" no currículo.
    """
    por_chave: dict[str, Counter[str]] = {}
    for palavra in palavras_isoladas(texto, ruido):
        por_chave.setdefault(chave(palavra), Counter())[palavra] += 1
    return {
        chave_do_termo: contagem.most_common(1)[0][0]
        for chave_do_termo, contagem in por_chave.items()
    }


def expressoes_frequentes(
    texto: str, minimo: int = REPETICOES_PARA_EXPRESSAO, ruido: Ruido | None = None
) -> Counter[str]:
    """Expressões de duas e três palavras que se repetem (RF-03).

    "infraestrutura como codigo" vale mais que as três palavras soltas, e é assim
    que a vaga escreve. A expressão é montada com as chaves, pelo mesmo motivo.
    """
    contagem: Counter[str] = Counter(
        chaves for chaves, _ in _janelas(texto, ruido)
    )
    return Counter({expressao: vezes for expressao, vezes in contagem.items() if vezes >= minimo})


def formas_de_expressao(texto: str, ruido: Ruido | None = None) -> dict[str, str]:
    """Para cada expressão, a forma original mais frequente.

    O mesmo defeito que `formas_de` corrige na palavra solta existia aqui: sem
    isto o relatório manda procurar "engenheiro dado databrick" no currículo.
    """
    por_chave: dict[str, Counter[str]] = {}
    for chaves, originais in _janelas(texto, ruido):
        por_chave.setdefault(chaves, Counter())[originais] += 1
    return {
        expressao: contagem.most_common(1)[0][0] for expressao, contagem in por_chave.items()
    }


def _janelas(texto: str, ruido: Ruido | None) -> list[tuple[str, str]]:
    """Cada expressão de duas e três palavras, como (chaves juntas, original junto).

    Os dois lados saem da mesma varredura de propósito: se a chave e a forma de
    exibição fossem montadas em passagens separadas, elas poderiam divergir — e a
    divergência só apareceria no relatório, tarde demais.
    """
    palavras = palavras_de(texto, ruido)
    chaves = [chave(palavra) for palavra in palavras]
    return [
        (" ".join(chaves[inicio : inicio + tamanho]), " ".join(palavras[inicio : inicio + tamanho]))
        for tamanho in TAMANHOS_DE_EXPRESSAO
        for inicio in range(len(chaves) - tamanho + 1)
    ]
