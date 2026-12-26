from __future__ import annotations

from ats_diff.core import (
    chave,
    contar_termos,
    expressoes_frequentes,
    formas_de,
    formas_de_expressao,
    normalizar,
    palavras_de,
    termos_de,
)


def test_normaliza_maiuscula_e_acento() -> None:
    assert normalizar("Observabilidade") == "observabilidade"
    assert normalizar("Análise de Integração") == "analise de integracao"


def test_mesma_palavra_em_tres_grafias_vira_uma_chave() -> None:
    # Cenário C1: é para isso que a chave existe.
    assert len(set(termos_de("Observabilidade observabilidade observabilidades"))) == 1


def test_palavra_vazia_nao_entra() -> None:
    # Cenário C2.
    extraidas = set(palavras_de("experiência com o time de dados e the best for you"))
    assert "com" not in extraidas
    assert "the" not in extraidas
    assert "dados" in extraidas


def test_chave_nao_mexe_em_termo_com_pontuacao() -> None:
    # O `s` final de node.js não é plural; mexer nele quebraria o termo.
    assert chave("node.js") == "node.js"
    assert chave("ci/cd") == "ci/cd"
    assert "node.js" in palavras_de("node.js e ci/cd")


def test_plural_e_singular_caem_na_mesma_chave() -> None:
    assert chave("filas") == chave("fila")
    assert chave("testes") == chave("teste")
    assert chave("dados") == chave("dado")


def test_chave_pode_nao_ser_palavra_e_isso_e_aceito() -> None:
    """A chave de "kubernetes" não é português nem inglês — e não precisa ser.

    O que importa é que currículo e vaga produzam a mesma, e que a pessoa veja a
    forma original no relatório (ver `formas_de`).
    """
    assert chave("kubernetes") == chave("kubernete")
    assert formas_de("kubernetes kubernetes")[chave("kubernetes")] == "kubernetes"


def test_palavra_curta_e_com_ss_ficam_intactas() -> None:
    assert chave("os") == "os"
    assert chave("class") == "class"


def test_formas_de_devolve_a_grafia_mais_frequente() -> None:
    formas = formas_de("filas filas fila")
    assert formas[chave("fila")] == "filas"


def test_contagem_soma_singular_e_plural() -> None:
    contagem = contar_termos("fila filas filas terraform")
    assert contagem[chave("fila")] == 3
    assert contagem["terraform"] == 1


def test_expressao_repetida_e_capturada() -> None:
    # "como" é palavra vazia, então a expressão extraída não a guarda — e o
    # vocabulário usa a mesma regra, por isso os dois casam.
    texto = "infraestrutura como codigo é central. usamos infraestrutura como codigo sempre."
    assert "infraestrutura codigo" in expressoes_frequentes(texto)


def test_expressao_que_aparece_uma_vez_nao_entra() -> None:
    assert "infraestrutura codigo" not in expressoes_frequentes("infraestrutura como codigo")


def test_texto_vazio_nao_quebra() -> None:
    assert termos_de("") == []
    assert formas_de("") == {}
    assert expressoes_frequentes("") == {}


def test_expressao_e_exibida_na_forma_original() -> None:
    """Decisão Q11: sem isto o relatório manda procurar "engenheiro dado databrick"."""
    texto = "engenheiro de dados sênior; vaga de engenheiro de dados na área."
    formas = formas_de_expressao(texto)
    assert formas["engenheiro dado"] == "engenheiro dados"
    assert "engenheiro dado" in expressoes_frequentes(texto)


def test_chave_e_exibicao_da_expressao_saem_da_mesma_varredura() -> None:
    """Toda chave de expressão repetida tem forma de exibição — não podem divergir."""
    texto = "delta lake e unity catalog; mais delta lake e unity catalog."
    formas = formas_de_expressao(texto)
    assert set(expressoes_frequentes(texto)) <= set(formas)


# --- Resto de URL e número puro (ADR 0007) --------------------------------


def test_endereco_de_url_nao_vira_termo() -> None:
    """A vaga copiada de um site traz a URL junto, e ela não é competência."""
    termos = termos_de("Veja em https://www.linkedin.com/jobs/view/4503720793 e candidate-se")
    assert "https" not in termos
    assert "www.linkedin.com/jobs/view/4503720793" not in termos


def test_a_regra_de_url_nao_atropela_tecnologia_com_ponto_ou_barra() -> None:
    """O caso que a regra precisa NÃO pegar, e por isso ela exige os dois sinais.

    O tokenizador aceita ponto e barra de propósito, para não partir `node.js`
    nem `ci/cd`. Uma regra sobre ponto **ou** barra apagaria metade do
    vocabulário técnico; é a conjunção que separa endereço de tecnologia.
    """
    termos = termos_de("node.js, ci/cd, etl/elt, spark/pyspark, asp.net e c#")
    assert {"node.js", "ci/cd", "etl/elt", "spark/pyspark", "asp.net", "c#"} <= set(termos)


def test_numero_puro_nao_e_termo_sozinho() -> None:
    """Questão Q5: `Salário: 10500.00` virava lacuna de prioridade baixa."""
    termos = termos_de("Salario: 10500.00 por mes, 100% remoto, mais de 814 pessoas")
    assert not {"10500.00", "100", "814"} & set(termos)


def test_numero_continua_formando_expressao() -> None:
    """A outra metade da decisão Q5, e a razão de ela não ser só um filtro.

    Descartar todo número puro resolveria `10500.00` e levaria junto o `27001`
    de "ISO 27001", deixando só `iso`. O número sai da contagem de termo e
    **permanece na sequência**, que é de onde a expressão tira a vizinhança.
    """
    texto = "Certificacao ISO 27001. Auditoria ISO 27001. Controles da ISO 27001."
    assert "iso 27001" in expressoes_frequentes(texto, minimo=2)
    assert "27001" not in termos_de(texto)


def test_numero_dentro_de_nome_de_tecnologia_continua_termo() -> None:
    """`s3`, `ipv6` e `oauth2` têm dígito e não são número puro."""
    termos = set(termos_de("Usamos s3, ipv6, oauth2 e python3"))
    assert {"s3", "ipv6", "oauth2", "python3"} <= termos
