# ADR-0005: Gabarito como fonte única, em YAML

**Status:** Accepted  
**Date:** 2026-09-07

## Context

O Gabarito tem três usos simultâneos: oráculo da validação, suíte de testes automatizados do motor (RNF02) e apêndice do TCC. Mantê-lo em dois formatos — um documento legível para o texto e um conjunto de fixtures para os testes — levaria à divergência entre eles: uma correção aplicada aos testes durante o desenvolvimento não se refletiria no apêndice, e o trabalho seria entregue com um anexo que não corresponde ao que foi efetivamente verificado.

É o mesmo problema de informação duplicada tratado no ADR-0003, agora em documentação.

## Decision

O Gabarito existe uma única vez, em arquivos YAML no diretório `gabarito/`, um por Cenário Controlado, contendo o CDU de entrada e os Casos de Teste esperados. Os testes automatizados o carregam diretamente como parametrização, e o apêndice em Markdown é gerado a partir dele por script. Correções são permitidas e versionadas, com data e justificativa no histórico.

## Alternatives considered

- **Gabarito em Markdown com fixtures separadas** — mais confortável de ler e escrever, ao custo
  de duas cópias da mesma informação, que divergem sob pressão de prazo.
- **Gabarito apenas como documento, sem testes automatizados** — eliminaria o RNF02 e deixaria
  um trabalho sobre geração de casos de teste sem testes no próprio código, difícil de sustentar
  em defesa.

## Consequences

- O apêndice do TCC não é transcrito manualmente, portanto não pode discordar do que o código
  verifica — ponto a registrar na metodologia.
- É preciso escrever e manter um script de geração do apêndice.
- O YAML precisa permanecer legível para que a orientação consiga conferir um cenário sem abrir
  um ambiente de desenvolvimento.
