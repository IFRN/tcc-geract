# Gabarito

Conjunto de Casos de Teste que cada Cenário Controlado deve produzir, derivado manualmente a
partir das regras descritas na literatura e **antes** da implementação do motor.

É fonte única: os testes automatizados do motor o carregam diretamente e o apêndice do TCC é
gerado a partir dele (ADR-0005). Corrigi-lo é permitido; toda correção é versionada com data e
justificativa na mensagem do commit.

## Procedência

Cada caso traz um campo `base` que indica de onde vem a sua existência. A distinção importa
porque o gabarito é o oráculo da validação: o que é literatura pode ser conferido na fonte, e o
que é decisão de projeto responde por si.

### Regras vindas da literatura

Todas reportadas em DELAMARO, JINO e MALDONADO (2007), que por sua vez as atribui a Myers.

| # | Regra | Fonte |
| --- | --- | --- |
| L1 | Diretrizes para definir as classes: intervalo de valores → uma classe válida e duas inválidas; quantidade de valores → uma válida e duas inválidas; conjunto de valores que o programa pode manipular de forma diferente → uma classe válida por valor e uma inválida com outro valor qualquer; situação do tipo "deve ser de tal forma" → uma válida e uma inválida | p. 12 |
| L2 | Escolher um elemento de cada classe, de forma que cada novo caso cubra o maior número possível de classes válidas; as classes inválidas exigem casos exclusivos, porque um elemento de uma classe inválida pode mascarar a validação de outra | p. 12 |
| L3 | A escolha do elemento de cada classe é arbitrária | p. 13 |
| L4 | Valor limite, intervalo: definir dados para os limites do intervalo e dados imediatamente subsequentes, que explorem as classes inválidas vizinhas. Exemplo: para o intervalo de −1,0 a +1,0, os dados são −1,0; +1,0; −1,001 e +1,001 | p. 14 |
| L5 | Valor limite, quantidade: para uma condição de 1 a 255 valores, definir casos com nenhum valor, somente um valor, 255 valores e 256 valores | p. 14 |
| L6 | Conjunto ordenado: dar maior atenção ao primeiro e ao último elementos | p. 14 |

Duas consequências de L4 e L5 merecem registro, porque determinam a forma do gabarito:

**A análise do valor limite produz quatro dados por intervalo, não seis.** São os dois limites e
os dois imediatamente fora. Os valores imediatamente *dentro* não constam nem da diretriz nem do
exemplo da Tabela 2.3 do livro, que para a condição de 1 a 20 usa exatamente 0, 1, 20 e 21.

**O que é "imediatamente subsequente" depende da precisão do domínio.** No exemplo da literatura,
o vizinho de +1,0 é +1,001 porque a precisão adotada tem três casas decimais. É essa dependência
que o campo `incremento` da plataforma formaliza (ADR-0004).

### Regras de projeto

A literatura prescreve o critério, não o procedimento. Onde ela é omissa, esta derivação adota
as regras abaixo. **Nenhuma delas é literatura**.

| # | Regra | Observação |
| --- | --- | --- |
| P1 | Representante da classe válida de faixa: ponto médio do intervalo, arredondado para baixo até o múltiplo do incremento | Preenche a lacuna de L3. A Tabela 2.2 do livro escolhe 3 para a classe válida de 1 a 20, e não o ponto médio |
| P2 | Representante de classe inválida sem limite externo: limite ± incremento | Preenche a lacuna de L3. A Tabela 2.2 escolhe 0 e 34 para as classes inválidas de 1 a 20 — ou seja, a adjacente embaixo, mas não em cima |
| P3 | O incremento é declarado por variável, com padrão 1 | Formaliza a dependência de precisão implícita em L4 |
| P4 | Em variáveis de texto, as classes incidem sobre o comprimento; o representante da classe válida é o comprimento mínimo | L5 trata de quantidade de valores; aplicá-la a comprimento de texto é extensão da plataforma |
| P5 | Valor de teste de texto: caractere `a` repetido até o comprimento desejado | A literatura não trata da forma do dado |
| P6 | A obrigatoriedade acrescenta uma classe inválida de ausência de valor | Não consta das diretrizes de L1 |
| P7 | Valor Nominal Válido das demais variáveis: ponto médio da faixa, primeiro valor do conjunto, texto no comprimento mínimo | Operacionaliza L2, que exige casos exclusivos sem dizer o que fazer com as outras variáveis |
| P8 | Casos que recaem sobre a mesma entrada são mantidos e marcados como redundantes | Decorre do ADR-0001 |

### Um efeito da P2 que precisa ser declarado no texto

Com a P2, o representante da classe inválida do particionamento coincide sempre com o dado
externo da análise do valor limite. Toda faixa passa a produzir redundância sistemática entre as
duas técnicas.

No exemplo da própria literatura isso não acontece: para a condição de 1 a 20, o particionamento
usa 0 e 34, enquanto o valor limite usa 0 e 21 — a sobreposição ocorre apenas embaixo, e por
acaso. A redundância que este trabalho reporta é, portanto, em boa parte efeito da regra P2, e
não convergência espontânea dos dois critérios. A Seção 4 deve dizer isso, sob pena de atribuir
à técnica um fenômeno que é da implementação.

## Formato

Um arquivo por cenário, com o caso de uso de entrada e a lista de casos esperados. Cada caso
traz técnica, entrada, classe, resultado esperado, justificativa, `base` e marca de redundância.
Nos casos de valor limite, `origem_avl` distingue o dado situado sobre o limite (`sobre`) do
imediatamente externo (`externo`), e `limite` diz a qual dos dois extremos ele se refere.

## Contagem

| Cenário | PCE | AVL | Total | Redundantes |
| --- | --- | --- | --- | --- |
| C1 — idade, faixa inteira | 3 | 4 | 7 | 2 |
| C2 — login, dois textos obrigatórios | 7 | 8 | 15 | 6 |
| C3 — compra, domínio decimal | 4 | 4 | 8 | 2 |
| C4 — perfil, conjunto sem ordem | 5 | 0 | 5 | 0 |
| C5 — nome, comprimento zero | 4 | 4 | 8 | 4 |
| **Total** | **23** | **20** | **43** | **14** |

A quantidade de casos não equivale à de testes executáveis: 14 dos 43 repetem uma entrada já
produzida por outro caso, e restam 29 entradas distintas.
