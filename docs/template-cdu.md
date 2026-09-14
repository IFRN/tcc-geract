# Template de Caso de Uso (CDU)

Estrutura de entrada da plataforma GeraCT, derivada do formulário de caso de uso do CPRE Foundation Level (IREB) e estendida com os blocos de Regras de negócio, Exceções identificadas e Condições de Entrada.

A extensão é necessária porque o formulário original não declara o domínio das entradas (nenhum de seus campos informa que idade é um número entre 12 e 18), e sem essa declaração as técnicas de PCE e AVL não têm o que consumir.

Os campos de contexto não são processados pelas técnicas: existem para caracterizar o artefato como Caso de Uso e sustentar a rastreabilidade entre cada Caso de Teste e o elemento do CDU que o originou.


---

## 1. Identificação

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Código | Sim | Único em toda a plataforma (ex.: CDU-001, UC-LOGIN). É a identidade do CDU |
| Nome | Sim | Descrição curta da interação (ex.: Realizar login). Não identifica o CDU |

## 2. Contexto

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Ator principal | Sim | Quem interage com o sistema |
| Evento disparador | Não | Evento que inicia a execução do caso de uso |
| Fluxo normal | Sim | Cenário principal de sucesso; é o que caracteriza o artefato como Caso de Uso |
| Pré-condição | Não | Condições verdadeiras quando o caso de uso é disparado |
| Fluxos alternativos | Não | Passos alternativos ou excepcionais, referenciando os passos do fluxo normal |
| Pós-condição em caso de sucesso | Não | Estado final esperado quando a entrada é aceita — o que o caso de teste válido verifica |
| Pós-condição em caso de falha | Não | Estado final esperado quando a entrada é rejeitada — o que os casos inválidos verificam |

## 3. Regras de negócio

Lista opcional de itens, cada um com **código** e **descrição**. Não é processada pelas técnicas: existe para ajudar a descobrir quais são as Condições de Entrada e quais Exceções decorrem delas. Preencher este bloco antes do próximo é o caminho recomendado.

| Código | Descrição | Gera entrada |
| --- | --- | --- |
| RN01 | O cadastro é permitido apenas para candidatos de 12 a 18 anos | Sim |
| RN02 | Todo acesso ao sistema é registrado em log | Não |

Quando uma regra marcada como geradora não é referenciada por nenhuma Condição de Entrada, a plataforma exibe uma dica apontando a lacuna. A dica não bloqueia a geração.

## 4. Exceções

Lista de itens, cada um com **código** e **descrição**. Opcional, porém necessária para que uma Restrição possa referenciar a saída esperada.

| Código | Descrição | Origem |
| --- | --- | --- |
| E01 | Idade fora do intervalo permitido | RN01 |
| E02 | Campo obrigatório não preenchido | — |

## 5. Condições de Entrada

Lista de itens. É o único bloco processado pelas técnicas — um CDU sem ao menos uma Condição de Entrada com ao menos uma Restrição permanece como rascunho e não gera casos.

Cada item contém:

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Nome | Sim | Nome da variável de entrada (ex.: idade, perfil, senha) |
| Tipo | Sim | Faixa numérica, Conjunto de valores ou Texto com tamanho |
| Obrigatória | Sim | Quando marcada, acrescenta a classe inválida de ausência de valor |
| Restrições | Sim | Conforme o tipo, ver abaixo |
| Saída esperada | Não | Por restrição; referencia o código de uma Exceção |
| Origem | Não | Código da Regra de Negócio que originou a condição |

### Restrições por tipo

**Faixa numérica** — admite PCE e AVL

| Campo | Obrigatório | Padrão |
| --- | --- | --- |
| Limite inferior | Sim | |
| Limite superior | Sim | |
| Incremento | Não | 1 — informar 0,01 em domínios monetários e demais domínios decimais |

**Conjunto de valores** — admite apenas PCE; a AVL é declarada inaplicável, com o motivo

| Campo | Obrigatório |
| --- | --- |
| Valores admitidos | Sim — cada valor origina uma classe válida própria |

**Texto com tamanho** — admite PCE e AVL, esta aplicada ao comprimento e nunca ao conteúdo

| Campo | Obrigatório |
| --- | --- |
| Tamanho mínimo | Sim |
| Tamanho máximo | Sim |

---

## Exemplo preenchido

**Código:** CDU-001
**Nome:** Realizar login
**Ator principal:** Estudante
**Evento disparador:** O usuário solicita acesso ao sistema.
**Fluxo normal:** O usuário informa credenciais e o sistema autentica o acesso.
**Pós-condição em caso de sucesso:** Sessão iniciada e usuário autenticado.
**Pós-condição em caso de falha:** Acesso negado, sessão não iniciada e mensagem exibida.

**Regras de negócio**

| Código | Descrição | Gera entrada |
| --- | --- | --- |
| RN01 | As credenciais devem respeitar os tamanhos definidos pela política de acesso | Sim |
| RN02 | Três tentativas malsucedidas bloqueiam o acesso por 15 minutos | Não |

**Exceções**

| Código | Descrição | Origem |
| --- | --- | --- |
| E01 | Credencial fora do formato esperado | RN01 |
| E02 | Campo obrigatório não preenchido | — |

**Condições de Entrada**

| Nome | Tipo | Obrigatória | Restrições | Saída esperada | Origem |
| --- | --- | --- | --- | --- | --- |
| usuario | Texto com tamanho | Sim | mínimo 5, máximo 20 | E01 quando fora do tamanho; E02 quando ausente | RN01 |
| senha | Texto com tamanho | Sim | mínimo 8, máximo 20 | E01 quando fora do tamanho; E02 quando ausente | RN01 |