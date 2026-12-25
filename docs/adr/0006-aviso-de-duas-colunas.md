# ADR 0006 — PDF de duas colunas: avisar, não consertar

- **Estado:** aceita · **Data:** 2026-12-25

## Contexto

A Fase 2 passou a ler PDF. PDF guarda texto posicionado, não texto em ordem de
leitura: cada fragmento tem coordenada, e quem lê precisa deduzir a ordem. Para
currículo de uma coluna a dedução acerta, e o `test_pdf.py` prova isso. Para
currículo de **duas colunas** — barra lateral de habilidades à esquerda,
experiência à direita, que é um dos modelos mais vendidos por gerador de
currículo — ela erra: as duas colunas dividem a mesma linha de base, então a
extração emite as duas metades como se fossem uma linha só, intercalando-as.

O estrago é **assimétrico**, e essa é a informação que importa:

| O que é extraído | O que acontece |
|---|---|
| Termo de palavra solta | **Sobrevive.** `delta` e `lake` continuam no texto, com a contagem certa. |
| Expressão de duas e três palavras | **Morre**, quando ela atravessa a quebra de linha da coluna estreita: entre `Delta` e `Lake` passa a linha inteira da outra coluna. |

O relatório, então, sai parcialmente certo: a cobertura por palavra solta vale, a
parte de expressão não. E nada na saída dizia qual parte era qual — que é
exatamente o silêncio que este projeto combate desde o ADR 0005.

Agravante: a detecção **não é possível sobre o texto que o relatório usa**. Na
extração normal as duas colunas chegam coladas por um espaço só, indistinguíveis
de uma frase comum. A calha entre as colunas só existe no texto extraído com o
alinhamento horizontal preservado.

## Decisão

A ferramenta **avisa** quando há indício de extração em duas colunas, e segue
produzindo o relatório.

O aviso nomeia as duas metades — o que caiu e o que continua de pé — e aponta
`ats-diff termos --arquivo <arquivo>`, que é a prova a olho. Um aviso que só
dissesse "pode estar errado" faria a pessoa descartar um relatório cuja maior
parte está certa.

A detecção é uma **heurística sobre a calha**, em `adaptadores/colunas.py`: conta
as linhas que têm frase dos dois lados de um vão horizontal largo, e dispara
quando elas são ao menos três e ao menos 30% das linhas não vazias. Os dois
limiares e a exigência de **três palavras do lado direito** existem contra um
falso positivo concreto, o mais provável num currículo de verdade: cargo à
esquerda e período à direita (`Engenheiro de Dados — Empresa A        2020 -
2023`) abre uma calha enorme e é decoração de uma coluna só.

A heurística roda sobre uma **segunda extração**, em modo alinhado, feita só para
inspeção. Ela nunca alimenta o relatório: o modo alinhado enche a linha de espaço
para reproduzir a posição na página, e é justamente o espaçamento que o
`test_pdf.py` existe para não deixar ninguém "consertar".

## Alternativas recusadas

- **Reconstruir a ordem de leitura por coordenada.** É o conserto de verdade:
  agrupar fragmentos em blocos por posição, inferir as colunas, ordenar. É um
  projeto — segmentação de layout —, não um item de fase, e traria uma classe
  nova de defeito silencioso: ordem remontada errado não parece errada em lugar
  nenhum. Fora do MVP, e não entra sem necessidade provada por currículo real.
- **Recusar o PDF de duas colunas.** Desproporcional. Os termos de palavra solta
  — a maior parte do sinal — estão corretos, e recusar o arquivo tiraria da
  pessoa um relatório útil por causa de uma parte dele.
- **Pedir que a pessoa converta para uma coluna.** É conselho, não ferramenta, e
  resolve o caso em que ela tem o arquivo original editável. No caso em que não
  tem, não sobra nada.
- **Detectar sobre o texto já extraído, sem a segunda passagem.** Tentado e
  impossível, não só caro: o sinal não está lá (ver Contexto).
- **Ligar o modo alinhado para tudo.** Trocaria um problema conhecido e avisado
  por espaçamento artificial em todo PDF, contra o `test_pdf.py`.

## Consequências

- Nasce `adaptadores/colunas.py`, puro, e a tabela `DETECTORES` em `leitor.py`:
  extensão → o que inspecionar. O `.docx` não tem linha nela, porque ele guarda a
  ordem de leitura no próprio XML e não sofre deste problema.
- `avisos_de(caminho)` fica **fora** de `ler_texto`. O aviso é sobre a extração,
  não sobre o conteúdo; devolvê-lo junto do texto obrigaria todo chamador a lidar
  com um par onde hoje há uma string, e faria `.txt` pagar por um custo que só o
  PDF tem.
- Falha do detector nunca vira erro de uso: se o arquivo não abre, quem diz isso
  é `ler_pdf`, com a mensagem certa. Aviso que falha é um aviso a menos.
- No `--formato json` o aviso entra **dentro** do JSON, na chave `avisos`.
  Imprimi-lo fora sujaria a saída que outro programa lê; omiti-lo esconderia de
  quem automatiza a ressalva que esta ADR manda declarar.
- É heurística, e assume os dois erros: currículo de duas colunas cuja barra
  lateral é curta pode não disparar o aviso (falso negativo), e algum layout
  exótico pode disparar sem motivo. A escolha de limiar privilegiou o falso
  negativo: aviso que aparece em currículo normal é aviso que a pessoa aprende a
  ignorar, e aí ele deixa de valer no dia em que estiver certo.
- `tests/test_colunas.py` prova o estrago, e não só a heurística: a expressão que
  se forma no PDF de uma coluna não se forma no de duas. Se um dia o extrator
  passar a reconstruir a ordem de leitura, esse teste cai — e esse é o sinal para
  revisar esta ADR, em vez de descobrir tarde.
