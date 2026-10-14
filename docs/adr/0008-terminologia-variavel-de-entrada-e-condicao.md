# ADR-0008: Terminologia variável de entrada e condição

**Status:** Accepted  
**Date:** 2026-10-13

## Context

A orientação acadêmica solicitou distinguir o dado informado pelo usuário do limite
estabelecido para esse dado. Na terminologia de Myers et al. (2004), condição de entrada
designa o limite; no modelo do GeraCT, porém, o conceito que se cadastra é a própria variável,
como `idade`, enquanto seus limites — por exemplo, mínimo 12 e máximo 18 — são declarados
separadamente. A nomenclatura anterior podia confundir a variável com as condições que
restringem seu domínio.

## Decision

- Usar **Variável de Entrada** para o dado informado pelo usuário, com nome, tipo e indicação
  de obrigatoriedade.
- Usar **Condição** para cada limite ou regra declarada sobre o domínio da variável.
- Atualizar a terminologia visível na interface, nos documentos, no material de apoio, nas
  justificativas geradas e no documento de casos de teste exportado.
- Manter termos como **Restrições tecnológicas** e a seção **Restrições** do documento de
  visão quando “restrição” tiver outro sentido.
- Não renomear identificadores internos, classes, models, campos de banco, migrations ou
  rotas de API.

## Consequences

- Textos, documentação e artefatos exportados usam **Variável de Entrada** e **Condição**.
- O código mantém seus nomes internos existentes; a mudança é terminológica e não altera o
  comportamento do motor ou os dados persistidos.
- Requisitos de geração referenciam a existência de ao menos uma Variável de Entrada com ao
  menos uma Condição declarada.
