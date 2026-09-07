# Template de Caso de Uso (CDU)

Estrutura de entrada da plataforma GeraCT. Os campos de contexto não são processados pelas
técnicas: existem para caracterizar o artefato como Caso de Uso e sustentar a rastreabilidade
entre cada Caso de Teste e o elemento do CDU que o originou.

---

## 1. Identificação

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Código | Sim | Único em toda a plataforma (ex.: CDU-001, UC-LOGIN). É a identidade do CDU |
| Nome | Sim | Descrição curta da interação (ex.: Realizar login). Não identifica o CDU |

## 2. Contexto

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Ator | Sim | Quem interage com o sistema |
| Fluxo principal | Sim | É o que caracteriza o artefato como Caso de Uso |
| Pré-condições | Não | |
| Fluxos alternativos | Não | |
| Pós-condições | Não | |

## 3. Exceções

Lista de itens, cada um com **código** e **descrição**. Opcional, porém necessária para que uma
Restrição possa referenciar a saída esperada.

| Código | Descrição |
| --- | --- |
| E01 | Idade fora do intervalo permitido |
| E02 | Campo obrigatório não preenchido |

## 4. Condições de Entrada

Lista de itens. É o único bloco processado pelas técnicas — um CDU sem ao menos uma Condição de
Entrada com ao menos uma Restrição permanece como rascunho e não gera casos.

Cada item contém:

| Campo | Obrigatório | Observação |
| --- | --- | --- |
| Nome | Sim | Nome da variável de entrada (ex.: idade, perfil, senha) |
| Tipo | Sim | Faixa numérica, Conjunto de valores ou Texto com tamanho |
| Obrigatória | Sim | Quando marcada, acrescenta a classe inválida de ausência de valor |
| Restrições | Sim | Conforme o tipo, ver abaixo |
| Saída esperada | Não | Por restrição; referencia o código de uma Exceção |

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

**Ator:** Estudante

**Fluxo principal:** O usuário informa credenciais e o sistema autentica o acesso.

**Exceções**

| Código | Descrição |
| --- | --- |
| E01 | Credencial fora do formato esperado |
| E02 | Campo obrigatório não preenchido |

**Condições de Entrada**

| Nome | Tipo | Obrigatória | Restrições | Saída esperada |
| --- | --- | --- | --- | --- |
| usuario | Texto com tamanho | Sim | mínimo 5, máximo 20 | E01 quando fora do tamanho; E02 quando ausente |
| senha | Texto com tamanho | Sim | mínimo 8, máximo 20 | E01 quando fora do tamanho; E02 quando ausente |
