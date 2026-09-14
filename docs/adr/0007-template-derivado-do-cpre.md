# ADR-0007: Template de CDU derivado do CPRE Foundation Level

**Status:** Accepted  
**Date:** 2026-09-13

## Context

O template de CDU havia sido definido a partir das necessidades do motor de geração, sem vínculo explícito com um padrão estabelecido — o que exigiria justificar sua origem na qualificação. A orientação indicou o formulário de caso de uso do CPRE Foundation Level (IREB), padrão consolidado de engenharia de requisitos.

A comparação evidenciou que nenhum campo do formulário original declara o domínio das entradas: não há onde registrar que `idade` é um número entre 12 e 18. O formulário canônico de caso de uso, isoladamente, não alimenta PCE nem AVL.

## Decision

O template passa a derivar do formulário do CPRE, adotando Ator principal, Evento disparador, Fluxo normal, Pré-condição, Fluxos alternativos e, separadamente, Pós-condição em caso de sucesso e Pós-condição em caso de falha. Os nomes dos campos emprestados seguem os do CPRE.

Não são adotados os campos Extensões, Outros atores e Informações relacionadas.

Permanecem como extensões próprias, ausentes do CPRE: Código do CDU, Regras de Negócio, Exceções identificadas por código e Condições de Entrada.

## Alternatives considered

- **Adotar o formulário integralmente** — Extensões pressupõe relacionamento entre casos de uso, incompatível com a lista plana sem agrupamento; Outros atores e Informações relacionadas são campos livres que não afetam a geração e aumentam o atrito de preenchimento.
- **Manter o template próprio** — funcional, porém sem ancoragem em padrão reconhecido, o que deixaria a estrutura de entrada sem justificativa externa no texto.

## Consequences

- A separação das pós-condições alinha o CDU ao Resultado Esperado binário: a de sucesso é o que o caso válido verifica; a de falha, o que os casos inválidos verificam.
- O texto do TCC passa a poder apresentar o template como derivação de um padrão, e a extensão com Condições de Entrada como contribuição justificada pela ausência de declaração de domínio no formulário original.
- É preciso referenciar corretamente a fonte do CPRE na bibliografia.
- Exceções continuam como lista com código, e não fundidas aos fluxos alternativos como no CPRE: adaptação consciente, necessária para a rastreabilidade até a Saída Esperada.