# ADR-0001: Não deduplicar Casos de Teste entre PCE e AVL

**Status:** Accepted  
**Date:** 2026-09-07

## Context

PCE e AVL são critérios complementares e frequentemente derivam o mesmo valor por caminhos
diferentes. Para a regra "idade entre 12 e 18", o valor 11 é produzido pelo PCE (elemento de
classe inválida inferior) e pela AVL (imediatamente abaixo do limite inferior). Como dado de
teste executável, é o mesmo teste; como derivação, são dois raciocínios distintos.

A plataforma tem propósito didático: o usuário primário é um Estudante que está aprendendo a
distinguir as técnicas. A decisão define a identidade do Caso de Teste, a chave de persistência,
o formato do Markdown exportado e a contagem de casos reportada nos resultados do TCC.

## Decision

Um Caso de Teste é identificado pelo par (técnica, valor). Valores derivados por mais de uma
técnica geram um Caso de Teste por técnica, sem deduplicação. Cada caso recebe uma marca de
Redundância quando o valor já foi derivado por outra técnica no mesmo CDU.

## Alternatives considered

- **Deduplicar por valor** — produziria um conjunto mínimo de testes executáveis, mas esconderia
  do Estudante que dois critérios distintos convergiram no mesmo valor, que é exatamente o
  aprendizado pretendido. Otimiza execução, e execução não é objetivo deste trabalho.
- **Duplicar sem marcar redundância** — mais simples de implementar, porém impede quantificar a
  sobreposição entre as técnicas na análise de resultados.

## Consequences

- A contagem de Casos de Teste gerados não equivale à de testes executáveis, e isso precisa
  estar declarado no texto do TCC para não ser lido como inflação de resultados.
- Torna-se possível reportar a taxa de sobreposição entre PCE e AVL como análise de resultado.
- A persistência precisa de chave composta por CDU, condição, técnica e valor.
