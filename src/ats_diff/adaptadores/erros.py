"""Os erros dos adaptadores, nomeados pela causa.

Num módulo só porque mais de um adaptador os levanta, e porque uma hierarquia de
exceção espalhada é difícil de ver inteira. Todos descendem de `ErroDeUso`: a
fronteira da CLI captura o tipo-raiz, então subclasse nova não escapa dela.

Nomeados pela **causa provável**, e não por um `ErroGenerico` com mensagens
diferentes, porque o conserto de cada um é outro: arquivo que não existe é um
caminho errado, formato desconhecido é escolher outro arquivo, dependência
ausente é rodar um comando.
"""

from __future__ import annotations

from ats_diff.erros import ErroDeUso


class ErroDeLeitura(ErroDeUso):
    """Não deu para obter texto do arquivo."""


class ArquivoNaoEncontrado(ErroDeLeitura):
    """O caminho não existe, ou não é arquivo."""


class FormatoDesconhecido(ErroDeLeitura):
    """A extensão não tem leitor registrado."""


class DependenciaAusente(ErroDeLeitura):
    """O formato é conhecido, mas a biblioteca que o lê não está instalada."""


class VocabularioInvalido(ErroDeUso):
    """O YAML de vocabulário ou de ruído não pôde ser lido.

    Separado de `ErroDeLeitura` porque o conserto é outro: aqui o arquivo é da
    ferramenta, e a pessoa edita; lá o arquivo é dela, e ela escolhe outro.
    """
