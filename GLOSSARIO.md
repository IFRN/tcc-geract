# Glossary
### Estudante
Usuário primário da plataforma: aluno de graduação em computação que está aprendendo a projetar testes funcionais e ainda não domina a abstração de identificar entradas, classes e limites a partir de um requisito.

### Propósito didático
A plataforma existe para reduzir a barreira conceitual do Estudante, não para acelerar o trabalho de um testador experiente. Consequência: cada caso gerado precisa vir acompanhado da Justificativa que explica por que ele existe (a explicação é o produto).

### Justificativa
Texto curto, gerado junto com cada caso de teste, que declara a técnica aplicada e a razão da escolha daquele valor (ex.: "imediatamente abaixo do limite inferior"). É o elemento que converte a saída da ferramenta em material de aprendizagem.

### Caso de Uso (CDU)
Descrição estruturada de uma interação entre um ator e o sistema, preenchida pelo Estudante a partir de um template padronizado. É o recipiente que agrupa e dá contexto às Condições de Entrada, e a unidade pela qual os resultados são organizados, consultados e exportados.
Fluxos, atores, pré e pós-condições integram o CDU para fins de contexto e rastreabilidade,
mas não são processados pelas técnicas.

### Condição de Entrada
Unidade que as técnicas de teste efetivamente consomem: uma variável de entrada acompanhada do
seu tipo e das restrições sobre o seu domínio. É o termo da literatura (Delamaro, Jino e
Maldonado) e substitui os campos soltos "Entradas", "Regras e validações" e "Limites" do
template preliminar. Um CDU contém uma ou mais Condições de Entrada; nada é gerado a partir de
um CDU que não declare nenhuma.

### Restrição
Limite imposto ao domínio de uma Condição de Entrada (faixa, conjunto de valores admitidos,
obrigatoriedade, tamanho). É a partir das Restrições que as classes válidas e inválidas são
derivadas.

### Tipos de Condição de Entrada
O MVP reconhece três tipos, e o tipo determina quais técnicas se aplicam:

- **Faixa numérica** — domínio ordenado com limite inferior e superior. Admite PCE e AVL.
- **Conjunto de valores** — domínio discreto e sem ordem. Admite apenas PCE.
- **Texto com tamanho** — domínio de texto com comprimento mínimo e máximo. Admite PCE e AVL,
  sendo a AVL aplicada ao comprimento do texto, nunca ao seu conteúdo.

Datas ficam fora do MVP: são conceitualmente uma faixa ordenada, mas exigem tratamento de
formato e calendário sem ganho conceitual para o Estudante.

### Obrigatoriedade
Marca que qualquer Condição de Entrada pode receber, independente do tipo. Quando presente,
acrescenta uma classe inválida de ausência de valor (vazio ou nulo). Não é um tipo.

### Aplicabilidade da técnica
Uma técnica só é aplicada a uma Condição de Entrada cujo tipo a admite. Quando uma técnica não
se aplica, a plataforma declara isso explicitamente no resultado, com o motivo (ex.: AVL exige
domínio ordenado). Omitir silenciosamente contrariaria o Propósito didático: o Estudante leria
a ausência como falha da ferramenta, e não como limite da técnica.

### Classe de Equivalência
Subconjunto do domínio de uma Condição de Entrada cujos elementos são tratados da mesma
maneira pela especificação, de modo que qualquer um deles representa os demais. Classifica-se
como válida ou inválida.

### Valor Limite
Valor situado exatamente sobre um limitante de uma Classe de Equivalência, ou imediatamente
acima ou abaixo dele. Só existe em domínio ordenado.

### Caso de Teste
Registro gerado pela plataforma, identificado pelo par (técnica, valor). O mesmo valor pode
originar dois Casos de Teste distintos quando é derivado tanto por PCE quanto por AVL, porque
os dois critérios chegam a ele por caminhos diferentes e a distinção é o que ensina a diferença
entre as técnicas. Consequência a declarar no texto: a quantidade de Casos de Teste gerados não
equivale à quantidade de testes executáveis.

### Redundância
Marca aplicada a um Caso de Teste cujo valor já foi derivado por outra técnica no mesmo CDU.
Preserva o valor didático das duas derivações e permite reportar quantos casos são redundantes
em execução.

### Valor Nominal Válido
Valor válido representativo de uma Condição de Entrada, derivado automaticamente pela
plataforma e não informado pelo Estudante: ponto médio da faixa, primeiro valor do conjunto,
ou texto no comprimento mínimo. Serve para preencher as demais condições enquanto uma delas
está sendo variada.

### Mascaramento
Situação em que a violação de duas Condições de Entrada no mesmo Caso de Teste impede observar
qual delas provocou a rejeição. É o motivo pelo qual cada classe inválida gera um caso
exclusivo, em que apenas aquela condição é violada e as demais permanecem no Valor Nominal
Válido.

### Entrada do Caso de Teste
Conjunto dos valores de todas as Condições de Entrada do CDU naquele caso — não um valor
escalar. Contém o valor sob variação e os Valores Nominais Válidos das demais condições.

### Código do CDU
Identificador do Caso de Uso, obrigatório e único em toda a plataforma (ex.: CDU-001,
UC-LOGIN). É a identidade do CDU e a chave pela qual os resultados são organizados,
consultados e exportados.

### Nome do CDU
Descrição curta da interação (ex.: "Realizar login"). Obrigatório, porém descritivo: não
identifica o CDU. Compõe o nome do arquivo Markdown junto com o Código.

### Resultado Esperado
Desfecho previsto para um Caso de Teste. A plataforma sempre deriva o desfecho binário
(entrada aceita ou rejeitada) a partir da classe do valor.

### Saída Esperada
Detalhamento opcional do Resultado Esperado, informado pelo Estudante por Restrição e não por
Condição de Entrada: mensagem, código de erro ou fluxo de exceção acionado. Permite que a mesma
condição produza saídas distintas conforme a Restrição violada (valor fora da faixa versus
campo obrigatório não preenchido). Quando ausente, vale apenas o desfecho binário.

### Rastreabilidade
Vínculo entre um Caso de Teste e o elemento do CDU que o originou: a Condição de Entrada, a
Restrição violada e, quando informada, a Saída Esperada correspondente ao fluxo de exceção. É o
que sustenta o CDU como fonte real dos testes, e não como recipiente decorativo.

### Status de execução
Não é responsabilidade da plataforma: a execução automática dos testes está fora do escopo.
A coluna aparece apenas em branco no Markdown exportado, para preenchimento manual pelo
Estudante após executar os testes por conta própria.

### Fonte da verdade
O CDU, com suas Condições de Entrada e Restrições, é o único dado persistido. Os Casos de Teste
são informação derivada: o motor é determinístico, então o mesmo CDU produz sempre o mesmo
conjunto de casos, e eles são recalculados a cada consulta ou exportação em vez de armazenados.
Não existe estado duplicado e, portanto, não existe caso desatualizado após a edição de um CDU.

### Documento de Casos de Teste
Artefato entregável, em Markdown, gerado um por CDU e nomeado a partir do Código e do Nome
(ex.: `CDU-001-realizar-login.md`). Reúne a identificação e o contexto do CDU, suas Condições
de Entrada e Restrições e, agrupados por condição e depois por técnica — PCE antes de AVL —,
as classes derivadas e as tabelas de casos. O agrupamento reproduz a ordem do raciocínio que se
quer ensinar: primeiro quais são as classes, depois onde estão os seus limites. O texto é
gerado no backend, pelo mesmo motor que alimenta a tela, para que o arquivo e a interface nunca
divirjam.

### Cenário Controlado
CDU escolhido para a validação da plataforma, com Condições de Entrada conhecidas. O conjunto
de cenários cobre os três tipos de condição, a Obrigatoriedade e ao menos um caso em que a AVL
não se aplica.

### Gabarito
Conjunto de Casos de Teste derivado manualmente para cada Cenário Controlado, aplicando as
regras da literatura, elaborado e datado **antes** da implementação do motor. É o oráculo da
validação: sem ele, a comparação seria circular, pois confrontaria a saída da ferramenta com a
expectativa de quem a escreveu. Os exemplos publicados na literatura entram como os primeiros
cenários do Gabarito.

O Gabarito é fonte única: vive em YAML no diretório `gabarito/`, é carregado diretamente pelos
testes automatizados do motor e origina, por script, o apêndice do TCC. Corrigi-lo é permitido,
desde que a correção fique versionada com data e justificativa.

### Divergência
Diferença entre o Gabarito e a saída do motor. É resultado de pesquisa, não falha: divergências
costumam apontar pontos em que a própria literatura é ambígua, e sua análise integra os
resultados do trabalho.

### Derivação de classes em conjunto de valores
Cada valor admitido de um conjunto origina uma Classe de Equivalência válida própria, porque a
especificação tipicamente trata valores distintos de forma distinta — se os tratasse de modo
idêntico, o campo não precisaria distingui-los. Somam-se uma classe inválida para valores fora
do conjunto e, quando a condição é obrigatória, a classe de ausência. O número de casos cresce
com a quantidade de valores admitidos, o que é a própria intuição que a técnica deve ensinar.

### Valor de teste de texto
Valor concreto formado por um caractere neutro repetido até o comprimento desejado, exibido com
a contagem explícita — por exemplo `"aaaaaaa" (7 caracteres)`. O valor precisa ser concreto para
que o caso seja executável, e a contagem precisa aparecer para que a tabela permaneça legível.
Casos de borda: comprimento derivado igual a zero recebe a marca de Redundância em relação à
classe de ausência; comprimento negativo não gera caso e vira declaração de inaplicabilidade,
com o motivo.

### Incremento
Menor variação representável no domínio de uma Condição de Entrada do tipo faixa numérica,
informada pelo Estudante e com padrão 1. A AVL deriva `limite − incremento`, `limite` e
`limite + incremento`. O "± 1" usual não é a regra da técnica: é o incremento de um domínio
inteiro. Sem esse campo, uma faixa monetária de 0,00 a 5.000,00 produziria 4.999 como suposto
valor imediatamente abaixo do limite — um valor que, na verdade, está no meio da classe válida.

### Rascunho e CDU apto à geração
Salvar um CDU é sempre permitido; gerar exige ao menos uma Condição de Entrada com ao menos uma
Restrição. Um CDU que não atinge esse mínimo é um rascunho, e a plataforma não devolve tabela
vazia: informa o que falta, nomeando o item — "a condição `idade` é do tipo faixa e não tem
limites declarados". A mensagem é conteúdo didático, não tratamento de erro, com a mesma
natureza da declaração de inaplicabilidade. A aptidão é derivada do conteúdo do CDU, não
armazenada, e aparece na listagem para o Estudante saber onde parou.

### Exceção do CDU
Item identificado por código e descrição, declarado no CDU (ex.: `E01 — idade fora do intervalo
permitido`). Não é texto corrido: a Saída Esperada de cada Restrição referencia uma Exceção em
vez de repetir seu texto. É o elo que torna a Rastreabilidade navegável — do Caso de Teste para
a Restrição violada, e desta para a Exceção que deve ser acionada.

### Template de CDU
Estrutura de preenchimento, organizada em quatro blocos:

- **Identificação** — Código (obrigatório, único) e Nome (obrigatório).
- **Contexto** — Ator principal e Fluxo normal (obrigatórios; o fluxo normal é o que caracteriza um Caso de Uso), Evento disparador, Pré-condição, Fluxos alternativos e as Pós-condições em caso de sucesso e em caso de falha (opcionais).
- **Exceções** — lista de código e descrição; opcional, porém necessária para referenciar
  Saídas Esperadas.
- **Condições de Entrada** — lista; cada item com nome, tipo, Obrigatoriedade, as Restrições
  próprias do tipo (limites e Incremento; valores admitidos; tamanho mínimo e máximo) e, por
  Restrição, uma Saída Esperada opcional referenciando uma Exceção.

Os campos de contexto não são processados pelas técnicas: existem para caracterizar o artefato
como Caso de Uso e sustentar a Rastreabilidade.

A estrutura deriva do formulário de caso de uso do CPRE Foundation Level (IREB), estendida com os blocos de Regras de Negócio, Exceções e Condições de Entrada. Os nomes dos campos emprestados seguem os do CPRE: o que a literatura em português costuma chamar de "fluxo principal" aparece como Fluxo normal, e "ator" como Ator principal. Não foram adotados os campos Extensões, Outros atores e Informações relacionadas.

### Pós-condição em caso de sucesso e em caso de falha

Estados finais esperados do CDU, declarados separadamente. Correspondem ao Resultado Esperado binário: a pós-condição de sucesso é o que o caso válido verifica, e a de falha é o que os casos inválidos verificam. Declará-las em campos distintos, como faz o CPRE, evita que a distinção se perca num campo único de pós-condições.

### GeraCT
Nome da plataforma. Formado por "gera" e "CT", a sigla de Caso de Teste já usada na
identificação dos casos (CT-001, CT-002). No texto do TCC aparece como "a plataforma,
denominada GeraCT" na primeira ocorrência e como GeraCT nas demais. Repositório:
`tcc-geract`.

### Regra de Negócio

Afirmação sobre o domínio declarada no CDU, identificada por código e descrição, na mesma estrutura das Exceções (ex.: RN01 — o cadastro é permitido apenas para candidatos de 12 a 18 anos). Não é processada pelas técnicas: existe para ajudar o Estudante a descobrir quais são as Condições de Entrada e quais Exceções decorrem delas. Condições de Entrada e Exceções podem referenciar a Regra de Negócio que as originou.

Distingue-se da Restrição: a Regra de Negócio é o enunciado do domínio; a Restrição é o limite formal sobre uma variável, derivado dele. Uma Regra pode originar várias Restrições, ou nenhuma — "o sistema deve registrar log de acesso" é regra legítima e não impõe limite a nenhum dado informado pelo usuário.

### Dica de cobertura

Aviso que a plataforma exibe quando uma Regra de Negócio declarada não originou nenhuma Condição de Entrada, convidando o Estudante a verificar se ela impõe algum limite sobre um dado informado. Nunca bloqueia a geração, e o Estudante pode marcar a Regra como não geradora de entrada — sem isso, toda regra de fluxo produziria alarme falso e o aviso passaria a ser ignorado. É a forma preferida de orientar: uma lacuna concreta e nomeada, em vez de um texto instrutivo genérico na interface.