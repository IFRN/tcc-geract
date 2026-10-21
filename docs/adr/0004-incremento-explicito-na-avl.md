# ADR-0004: Incremento declarado na Análise de Valor Limite

**Status:** Accepted  
**Date:** 2026-09-07  
**Revisado em:** 2026-10-20

## Context

A Análise de Valor Limite prescreve que se definam dados de teste para os limites do intervalo
e dados imediatamente subsequentes, que explorem as classes inválidas vizinhas. O exemplo da
literatura, para um intervalo válido de −1,0 a +1,0, indica os dados −1,0; +1,0; −1,001 e
+1,001 (DELAMARO; JINO; MALDONADO, 2007, p. 14).

O exemplo revela uma dependência que a diretriz não enuncia: o vizinho de +1,0 é +1,001 porque
a precisão adotada naquele domínio tem três casas decimais. Em outro domínio, o vizinho seria
outro valor. A noção de "imediatamente subsequente" depende, portanto, da granularidade do
domínio, e não é uma constante.

A formulação usual da regra como "limite mais ou menos um" só é correta em domínios inteiros,
onde a menor variação representável vale 1. Aplicada a um domínio monetário de R$ 0,01 a
R$ 5.000,00, ela produziria R$ −0,99 e R$ 5.001,00 como supostos vizinhos dos limites, quando
os vizinhos reais são R$ 0,00 e R$ 5.000,01. Os casos gerados teriam a forma correta e o efeito
errado: em vez de exercitar a fronteira, cairiam longe dela, sem que nada indicasse o problema.

Numa plataforma de propósito didático, uma derivação assim é mais danosa que a ausência da
derivação, porque ensina a técnica de modo incorreto.

## Decision

A variável de entrada do tipo faixa numérica passa a ter um campo **incremento**, com valor
padrão 1, que declara a menor variação representável no domínio.

A derivação por Análise de Valor Limite produz, para cada intervalo, **quatro dados**:

- no limite inferior `Li`: o próprio `Li` e `Li − incremento`;
- no limite superior `Ls`: o próprio `Ls` e `Ls + incremento`.

Os valores imediatamente internos aos limites não são derivados: a diretriz determina os
limites e os dados subsequentes "que explorem as classes inválidas vizinhas", e o exemplo da
Tabela 2.3 do livro, para a condição de 1 a 20, usa exatamente 0, 1, 20 e 21.

Em variáveis do tipo texto com tamanho, a mesma regra incide sobre o comprimento, com
incremento igual a 1.

## Alternatives considered

- **Manter a regra de mais ou menos uma unidade** — mais simples, e correta apenas em domínios
  inteiros. Excluiria na prática moeda, percentual, peso e medida, presentes em praticamente
  qualquer caso de uso realista, ou produziria casos silenciosamente errados para eles.
- **Inferir o incremento pela quantidade de casas decimais dos limites declarados** —
  dispensaria o campo, porém erra quando o limite é escrito sem as casas decimais (5000 em vez
  de 5000,00) e torna implícita uma regra que o propósito didático pede que seja explícita.
- **Derivar seis dados por intervalo**, acrescentando os valores imediatamente internos aos
  limites. Era a formulação da primeira versão deste ADR, revista em 20/10/2026 por não
  corresponder à diretriz nem ao exemplo da literatura adotada.

## Consequences

- Um campo opcional a mais no template; o estudante que trabalha com inteiros não o percebe,
  porque o padrão 1 reproduz o comportamento esperado.
- A fundamentação teórica passa a poder explicitar que a Análise de Valor Limite depende da
  granularidade do domínio, ponto que os materiais introdutórios costumam omitir ao usar apenas
  exemplos inteiros.
- A validação precisa incluir ao menos um cenário de domínio decimal, papel cumprido pelo C3.
- O gabarito e a Seção 3.6.3 descrevem quatro dados por intervalo. A revisão de 20/10/2026
  reduziu o gabarito de 53 para 43 casos.