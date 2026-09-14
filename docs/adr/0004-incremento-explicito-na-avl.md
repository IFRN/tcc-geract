# ADR-0004: Incremento explícito na Análise de Valor Limite

**Status:** Accepted  
**Date:** 2026-09-07

## Context

O planejamento descrevia a derivação da AVL como "limite − 1, limite e limite + 1", regra correta apenas para domínios inteiros, que eram os únicos presentes nos exemplos. Em domínio decimal a mesma fórmula produz valores incorretos: para uma faixa de 0,00 a 5.000,00, o valor 4.999 seria apresentado como imediatamente abaixo do limite superior, quando de fato pertence ao interior da classe válida — o caso deixaria de exercitar o limite sem que nada indicasse o problema.

Numa ferramenta de propósito didático, uma derivação com a forma correta e o efeito errado é mais danosa que a ausência da derivação, porque ensina a técnica de modo incorreto.

## Decision

A Condição de Entrada do tipo faixa numérica passa a ter um campo Incremento, com valor padrão 1, representando a menor variação representável no domínio. A AVL deriva `limite − incremento`, `limite` e `limite + incremento`.

## Alternatives considered

- **Restringir a faixa numérica a inteiros** — mais barato e honesto se declarado como
  limitação, mas excluiria moeda, nota, percentual e peso, presentes em praticamente qualquer
  CDU realista.
- **Inferir o incremento pela quantidade de casas decimais dos limites** — dispensaria o campo,
  porém erra quando o limite é escrito sem as casas decimais (5000 em vez de 5000,00) e torna a
  regra implícita, contrariando o propósito de explicitar o raciocínio ao Estudante.

## Consequences

- Um campo opcional a mais no template; o Estudante que trabalha com inteiros não o percebe.
- A fundamentação teórica passa a poder explicitar que a AVL depende da granularidade do
  domínio, ponto usualmente omitido em materiais introdutórios que só usam exemplos inteiros.
- A validação precisa incluir ao menos um Cenário Controlado de domínio decimal.
