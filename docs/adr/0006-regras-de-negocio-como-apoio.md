# ADR-0006: Regras de negócio como apoio à derivação, não como entrada do motor

**Status:** Accepted  
**Date:** 2026-09-13

## Context

O template preliminar do CDU trazia um campo "Regras e validações" em texto livre, removido quando a Condição de Entrada passou a ser a unidade consumida pelas técnicas: um texto livre teria de ser interpretado por adivinhação pelo motor.

Em feedback sobre o repositório e o planejamento, a orientação observou que pensar nas regras de negócio do CDU antes de preencher a tabela de Condições de Entrada ajuda a definir tanto as entradas quanto as saídas esperadas, e sugeriu que isso pudesse ser ao menos uma dica oferecida ao estudante.

O ponto é legítimo e não conflita com a remoção anterior: a regra de negócio volta com outro papel, o de ajudar o Estudante a **descobrir** as condições, e não o de alimentar o motor.

## Decision

O CDU passa a ter uma lista opcional de Regras de Negócio, identificadas por código e
descrição, na mesma estrutura já adotada para as Exceções. Condições de Entrada e Exceções
podem referenciar a Regra que as originou.

A orientação ao Estudante é dada como Dica de cobertura: quando uma Regra declarada não
originou nenhuma Condição de Entrada, a plataforma aponta a lacuna nomeando a regra. A dica
nunca bloqueia a geração, e o Estudante pode marcar uma Regra como não geradora de entrada.

## Alternatives considered

- **Campo de texto livre, apenas como contexto** — restauraria o campo removido sem
  rastreabilidade e sem uso pela plataforma.
- **Dica estática na interface** — um texto instruindo a pensar nas regras antes de preencher
  não custa nada e também não entrega quase nada: deixa de ser lido após as primeiras vezes e
  não aponta lacuna alguma no CDU concreto que o Estudante tem diante de si.

## Consequences

- Completa a cadeia de rastreabilidade: Regra de Negócio → Condição de Entrada → Caso de Teste
  → Exceção esperada.
- Sem a marcação de regra não geradora, regras de fluxo produziriam alarme falso e a dica
  passaria a ser ignorada, anulando seu propósito.
- O glossário precisa distinguir Regra de Negócio de Restrição, sob pena de o Estudante
  declarar limites no lugar errado.
- Acrescenta um bloco ao template e um campo de referência em Condições e Exceções, reaproveitando
  o padrão das Exceções.