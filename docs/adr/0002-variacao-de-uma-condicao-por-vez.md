# ADR-0002: Variar uma Condição de Entrada por vez

**Status:** Accepted  
**Date:** 2026-09-07

## Context

Um CDU realista tem mais de uma Condição de Entrada — um login tem ao menos usuário e senha. A fundamentação teórica adotada (Delamaro, Jino e Maldonado) determina que cada caso cubra o maior número possível de classes válidas, e que classes inválidas gerem casos exclusivos, porque um elemento inválido pode mascarar a validação de outro. Essa regra pressupõe combinação entre condições, enquanto o formato preliminar de caso de teste do planejamento supunha um valor escalar de uma única condição.

Era preciso decidir a estratégia de combinação antes de modelar o banco e a tabela de saída.

## Decision

Para cada CDU: um Caso de Teste válido com todas as Condições de Entrada em valor válido; e, para cada classe inválida de cada condição, um caso exclusivo em que somente aquela condição é violada, permanecendo as demais no Valor Nominal Válido derivado pela plataforma. A AVL segue a mesma estratégia, variando o limite de uma condição por vez.

## Alternatives considered

- **Combinação exaustiva das classes** — cobertura maior, porém crescimento exponencial no
  número de casos, inviável de apresentar de forma didática e incompatível com o prazo do MVP.
- **Tratar cada condição isolada, ignorando as demais** — mais simples, mas produziria casos
  incompletos (um login sem senha informada não é executável) e deixaria a regra de
  mascaramento citada na fundamentação sem implementação correspondente.
- **Pedir o valor nominal ao Estudante** — daria controle, ao custo de mais campos no template
  e mais chance de preenchimento inconsistente.

## Consequences

- A entrada de um Caso de Teste passa a ser um conjunto de pares condição/valor, não um valor
  escalar: muda o formato da tabela de saída e o esquema de persistência.
- O número de casos cresce linearmente com o número de classes inválidas.
- A plataforma precisa derivar o Valor Nominal Válido para os três tipos de condição.
- A justificativa de cada caso deve mencionar que as demais entradas estão em valor válido.
