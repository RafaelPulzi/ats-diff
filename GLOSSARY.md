# ats-diff

Compara um currículo com uma descrição de vaga e aponta os termos que a vaga pede
e o currículo não diz. Este glossário fixa o vocabulário do domínio: quando duas
palavras competem pelo mesmo conceito, aqui está qual vence.

Sem detalhe de implementação. Para *como* algo funciona, veja
[docs/ARQUITETURA.md](docs/ARQUITETURA.md); para *por que*, as ADRs.

## Language

### Os dois documentos

**Currículo**:
O documento da pessoa, que descreve a experiência que ela tem.
_Evitar_: CV, resume, perfil.

**Vaga**:
O documento da empresa, que descreve o que a posição pede.
_Evitar_: job description, JD, anúncio, oportunidade.

### Extração

**Termo**:
Uma unidade de comparação extraída de um documento: uma palavra ou uma expressão
de duas ou três palavras.
_Evitar_: keyword, palavra-chave, token.

**Chave**:
A forma reduzida de um termo, usada para comparar. Não precisa ser uma palavra de
idioma nenhum — `kubernetes` reduz para `kubernete` —, precisa ser estável entre
currículo e vaga. Nunca é mostrada à pessoa (ADR 0004).
_Evitar_: stem, radical, normalização, slug.

**Forma de exibição**:
A grafia original mais frequente de um termo no documento. É o que o relatório
mostra, porque mandar a pessoa procurar `kubernete` no currículo seria inútil.
_Evitar_: label, display, forma bonita.

**Palavra vazia**:
Palavra gramatical de português ou inglês — artigo, preposição, conjunção — que
nunca vira termo. Não muda por vaga lida e não é decisão de ninguém; por isso
mora no código, e não em arquivo.
_Evitar_: stopword, palavra irrelevante.

**Ruído de anúncio**:
Palavra que aparece em todo anúncio de vaga e não distingue nenhum: verbo de
atividade no infinitivo, cabeçalho de secção, benefício, logística de contrato,
prosa institucional. Diferente de palavra vazia, é **decisão de domínio** e mora
em arquivo versionado com motivo (ADR 0005).
_Evitar_: lixo, stopword de vaga, filtro.

**Expressão**:
Termo de duas ou três palavras que se repete no documento — "infraestrutura como
código" vale mais que as três palavras soltas.
_Evitar_: n-grama, bigrama, trigrama, colocação, frase.

### Vocabulário

**Grupo de sinônimos**:
Um conjunto de termos declarado como equivalente **para efeito de triagem**, com
o motivo registrado. Quem pede observabilidade aceita experiência descrita como
monitoramento (ADR 0001).
_Evitar_: alias, mapeamento, equivalência.

**Termo canônico**:
O primeiro termo de um grupo de sinônimos: aquele em que os outros colapsam, e a
forma que o relatório mostra pelo grupo.
_Evitar_: termo principal, representante, chave do grupo.

### Relatório

**Lacuna**:
Um termo que a vaga pede e o currículo não diz. É o que a ferramenta produz —
e onde ela para, porque não escreve currículo (ADR 0003).
_Evitar_: gap, falta, deficiência, fraqueza, recomendação.

**Prioridade**:
A faixa de uma lacuna, derivada de quantas vezes a vaga cita o termo: três ou
mais é alta, duas é média, uma é baixa. A vaga repete o que importa para ela, e
isso é evidência melhor que qualquer peso inventado.
_Evitar_: peso, score, relevância, importância.

**Citação**:
Uma ocorrência de um termo na vaga. É a unidade da prioridade e da cobertura.
_Evitar_: frequência, contagem, hit.

**Cobertura**:
A fração das citações da vaga que o currículo cobre, em porcentagem — ponderada
por citação, não por contagem de termo, e calculada depois do descarte de ruído.
Contar termo tratava `wellhub` e `bigquery` como iguais.
_Evitar_: match, aderência, compatibilidade, score, nota, fit.

**Calha**:
O vão horizontal entre duas colunas de uma página. É o indício que a ferramenta
procura para saber que a extração intercalou as linhas das duas colunas, e o único
lugar onde esse problema é visível (ADR 0006).
_Evitar_: gutter, margem, espaço, separador.

**Aviso de extração**:
Uma ressalva que o relatório faz sobre si mesmo: a leitura deu certo, mas uma
parte do resultado não é confiável, e o aviso diz qual. Não é erro — o relatório
sai do mesmo jeito, porque a outra parte continua valendo (ADR 0006).
_Evitar_: warning, alerta, erro leve.

**Extração vazia**:
Um arquivo que abriu sem erro e do qual não saiu texto nenhum. Não é um
documento em branco a ser comparado: é uma extração que falhou, e por isso é
erro, nunca uma cobertura de 100% sobre nada.
_Evitar_: arquivo vazio, documento em branco, sem conteúdo.
