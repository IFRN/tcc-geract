# ADR-0003: Casos de Teste derivados sob demanda, não persistidos

**Status:** Accepted  
**Date:** 2026-09-07

## Context

O planejamento previa armazenar os CDUs e os casos de teste gerados. O motor de geração,
porém, é determinístico: PCE e AVL são aritmética sobre as Restrições declaradas, sem
aleatoriedade nem inferência, de modo que o mesmo CDU produz sempre o mesmo conjunto de casos.

Armazenar os casos significaria persistir informação derivada, com o problema associado de
desatualização silenciosa: ao editar o limite de uma Condição de Entrada, os casos já gravados
passariam a afirmar classificações incorretas. Corrigir isso exigiria invalidação em cascata,
recálculo no salvamento ou restrição à edição de CDUs já processados — complexidade relevante
para um MVP com prazo curto e uma interrupção prevista no cronograma.

## Decision

O CDU, com suas Condições de Entrada e Restrições, é a única fonte da verdade persistida. Os
Casos de Teste são derivados sob demanda, na consulta e na exportação, e não constituem
entidade armazenada.

## Alternatives considered

- **Persistir uma Geração imutável na exportação** — snapshot com data e cópia do CDU. Daria
  histórico sem risco de desatualização, mas acrescenta tabela e serialização sem necessidade
  demonstrada no MVP. Permanece como trabalho futuro caso o histórico seja requisitado.
- **Persistir os casos e sincronizá-los na edição do CDU** — maior custo de implementação e
  maior superfície de erro, sem entregar nada que o recálculo não entregue.

## Consequences

- O objetivo específico "armazenar CDUs e casos de teste gerados" passa a "armazenar os CDUs
  estruturados que originam os casos de teste", e o determinismo do motor é a justificativa a
  registrar na metodologia.
- Não há histórico de gerações anteriores nem comparação entre versões de um mesmo CDU.
- A geração precisa ser rápida o suficiente para rodar a cada abertura do CDU.
- O motor torna-se testável isoladamente: entrada estruturada, saída esperada, sem banco.
