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


class ExtracaoVazia(ErroDeLeitura):
    """O arquivo abriu, mas não saiu texto nenhum dele.

    É o erro que impede a pior saída possível da ferramenta: **100% de cobertura
    sobre nada**. Um currículo que não produz termo algum não é um currículo em
    branco a ser comparado; é uma extração que falhou, e seguir adiante com ela
    daria um relatório confiante e falso.
    """


class ProtegidoPorSenha(ErroDeLeitura):
    """O arquivo exige senha para abrir, e a ferramenta não pede senha.

    Separado de `ExtracaoVazia` porque o conserto é outro e é simples: salvar uma
    cópia sem proteção. Dizer "não saiu texto" aqui mandaria a pessoa procurar um
    problema que não existe.
    """


class VocabularioInvalido(ErroDeUso):
    """O YAML de vocabulário ou de ruído não pôde ser lido.

    Separado de `ErroDeLeitura` porque o conserto é outro: aqui o arquivo é da
    ferramenta, e a pessoa edita; lá o arquivo é dela, e ela escolhe outro.
    """
