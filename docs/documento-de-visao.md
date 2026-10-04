# Documento de Visão

**Plataforma:** GeraCT

**Repositório:** `tcc-geract`

**Título do TCC:** Geração de casos de teste funcionais a partir de casos de uso estruturados: uma plataforma web de apoio ao ensino de particionamento por classes de equivalência e análise de valor limite

**Autora:** Emanuelly Karine Fernandes dos Santos

**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas — IFRN, Campus Natal-Central

**Orientadora:** Marilia Freire

**Versão:** 1.0 — 07/09/2026

---

## 1. Introdução

### 1.1 Propósito

Este documento estabelece a visão do produto a ser desenvolvido como Trabalho de Conclusão de Curso: quem são seus usuários, qual problema resolve, o que está e o que não está no seu escopo, e sob quais critérios será considerado válido.

### 1.2 Escopo

O produto é uma plataforma web que recebe Casos de Uso preenchidos em template padronizado e gera, a partir das Condições de Entrada declaradas, casos de teste funcionais pelas técnicas de Particionamento por Classes de Equivalência (PCE) e Análise de Valor Limite (AVL), exibindo-os com a respectiva justificativa e exportando-os como documento Markdown.

A plataforma é um MVP acadêmico. A prioridade é a correção da aplicação das técnicas e sua validação, não a amplitude funcional.

### 1.3 Definições

A terminologia do projeto está definida no glossário, em `GLOSSARIO.md`, na raiz do repositório. Os termos ali definidos são usados neste documento com o sentido exato que recebem no glossário.

---

## 2. Posicionamento

### 2.1 Problema

O projeto de casos de teste funcionais exige uma abstração que estudantes em formação frequentemente não dominam: identificar quais são as entradas de um requisito, particionar seu domínio em classes válidas e inválidas, localizar os limites dessas classes e derivar valores representativos. Feito à mão, o processo é lento, exige conhecimento técnico consolidado e está sujeito a erro. A ausência de ferramentas de apoio dedicadas a essa etapa contribui para que os testes sejam negligenciados ou executados de forma ineficaz no ambiente acadêmico.

O problema não é a falta de automação de execução de testes, já que há ferramentas para isso. É a falta de apoio à **etapa anterior**: a derivação dos casos a partir do requisito, que é justamente a etapa conceitual.

### 2.2 Declaração de posicionamento

Para **estudantes de computação aprendendo a projetar testes funcionais**, que **precisam derivar casos de teste a partir de requisitos e não dominam ainda a abstração exigida**, a plataforma é uma **ferramenta web de apoio à derivação de casos de teste** que **aplica PCE e AVL sobre Casos de Uso estruturados e explica, caso por caso, por que cada valor foi escolhido**. Diferente de ferramentas de automação de execução de testes, ela atua na etapa de projeto dos casos e trata a justificativa da derivação como parte do produto, não como metadado.

---

## 3. Usuários

| Categoria | Interesse |
| --- | --- |
| Estudante (usuário primário) | Derivar casos de teste corretos a partir de um requisito e compreender o raciocínio que os produz |



---

## 4. Visão geral do produto

### 4.1 Perspectiva

A plataforma é autônoma: não se integra a sistemas externos, não executa os testes que gera e não depende de serviços de terceiros. Recebe entrada estruturada preenchida manualmente e produz um documento.

### 4.2 Fluxo do produto

```
Estudante
  → preenche o template de CDU, declarando Condições de Entrada e Restrições
  → plataforma valida e estrutura os dados
  → motor verifica a aplicabilidade de cada técnica por tipo de condição
  → aplica PCE e AVL, variando uma condição por vez
  → apresenta os Casos de Teste com classe, resultado esperado e justificativa
  → exporta o Documento de Casos de Teste em Markdown
```

### 4.3 Suposições e dependências

- A entrada é estruturada. A interpretação de requisitos em linguagem natural está fora do escopo, e o Estudante é responsável por traduzir o requisito para o template.
- O motor de geração é determinístico: o mesmo CDU produz sempre o mesmo conjunto de casos.
- Não há autenticação; o ambiente é de uso individual.

---

## 5. Requisitos Funcionais (RF)

| # | Recurso | Descrição |
| --- | --- | --- |
| R01 | Cadastro de CDU | Preenchimento do template padronizado, identificado por Código único obrigatório e Nome descritivo |
| R02 | Declaração de Condições de Entrada | Registro estruturado de cada variável de entrada com tipo, Restrições, Obrigatoriedade e Saída Esperada opcional por Restrição |
| R03 | Consulta e edição de CDUs | Listagem plana dos CDUs cadastrados, com abertura, edição e exclusão |
| R04 | Geração por PCE | Derivação das classes válidas e inválidas de cada Condição de Entrada e seleção de um valor representativo por classe |
| R05 | Geração por AVL | Derivação dos valores sobre e imediatamente acima e abaixo de cada limitante, para condições de domínio ordenado |
| R06 | Declaração de aplicabilidade | Registro explícito, com motivo, quando uma técnica não se aplica a uma Condição de Entrada |
| R07 | Marca de redundância | Indicação dos casos cujo valor já foi derivado por outra técnica no mesmo CDU |
| R08 | Visualização dos resultados | Apresentação em tabela, agrupada por Condição de Entrada e, dentro dela, por técnica, com PCE antes da AVL |
| R09 | Exportação em Markdown | Geração de um Documento de Casos de Teste por CDU, produzido no backend pelo mesmo motor que alimenta a tela |
| R10 | Persistência dos CDUs | Armazenamento dos CDUs, Condições de Entrada e Restrições, que constituem a única fonte da verdade |
| R11 | Regras de negócio | Declaração opcional de regras identificadas por código, referenciáveis pelas Condições de Entrada e pelas Exceções que delas decorrem |
| R12 | Dica de cobertura | Aviso, não bloqueante, quando uma regra declarada não originou nenhuma Condição de Entrada |
| R13 | Material de apoio às técnicas | Páginas de consulta que explicam o Particionamento por Classes de Equivalência, a Análise de Valor Limite e a ocorrência de casos redundantes, com exemplos resolvidos |

---

## 5.1 Requisitos Não-Funcionais (RNF)


| # | Requisito | Verificação |
| --- | --- | --- |
| RNF01 | Determinismo: a mesma entrada produz sempre a mesma saída, na mesma ordem | Execução repetida do mesmo CDU com comparação das saídas |
| RNF02 | Testabilidade: o motor de geração é implementado sem dependência de banco, framework web ou interface, e coberto por testes automatizados derivados do Gabarito | Suíte de testes do motor executável isoladamente |
| RNF03 | Tempo de resposta: geração síncrona em menos de 2 segundos para um CDU de até 10 Condições de Entrada | Medição sobre os Cenários Controlados |
| RNF04 | Reprodutibilidade: o projeto sobe em ambiente local a partir de instruções documentadas, com dependências fixadas | Execução a partir do repositório limpo, seguindo apenas o README |
| RNF05 | Terminologia consistente: interface, Markdown gerado e texto do TCC usam os termos do glossário, em português | Revisão cruzada contra `GLOSSARIO.md` |


## 6. Restrições

- **Tipos de Condição de Entrada suportados:** faixa numérica, conjunto de valores e texto com
  tamanho. A AVL só se aplica aos domínios ordenados — faixa numérica e comprimento de texto.
- **Uma condição variada por vez:** as demais permanecem no Valor Nominal Válido derivado pela
  plataforma, o que evita mascaramento e mantém o crescimento do número de casos linear.
- **Sem entidade agrupadora:** os CDUs formam lista única e plana, com unicidade global do
  Código.
- **Casos de Teste não são persistidos:** por determinismo do motor, são derivados sob demanda.
- **Tecnologias:** React com TypeScript no front-end, Django/Python no back-end, PostgreSQL
  como banco, Git e GitHub para versionamento.

---

## 7. Fora do escopo

- Interpretação automática de requisitos em linguagem natural.
- Execução dos casos de teste gerados, e portanto o preenchimento do Status de execução.
- Autenticação, perfis e gerenciamento de usuários.
- Colaboração, gerenciamento de projetos ou agrupamento de CDUs.
- Pesquisa e refinamento de usabilidade e experiência do usuário. O caráter didático do produto
  está no conteúdo gerado e no material de apoio, não no refinamento da interface.
- Painel inicial com retomada de sessão e estatísticas de uso. Depende de estado que a
  derivação sob demanda não mantém, e atende à conveniência e não à aprendizagem.
- Exercícios interativos no material de apoio. Implicariam um segundo motor de geração,
  paralelo ao principal.
- Condições de entrada do tipo data, e demais técnicas funcionais como Grafo Causa-Efeito.
- Histórico de gerações e comparação entre versões de um mesmo CDU.

---

## 8. Critérios de aceitação e validação

A plataforma será considerada válida se, para um conjunto de Cenários Controlados que cubra os
três tipos de Condição de Entrada, a Obrigatoriedade e ao menos um caso de inaplicabilidade da
AVL, os casos gerados corresponderem ao Gabarito derivado manualmente da literatura **antes**
da implementação do motor.

As Divergências entre Gabarito e saída do motor serão registradas e analisadas — indicando
causa e correção, ou, quando decorrerem de ambiguidade da própria técnica, discutidas como
resultado.

### 8.1 Cenários Controlados

Cada cenário cobre ao menos uma decisão de projeto não coberta pelos anteriores.

| # | Cenário | O que exercita |
| --- | --- | --- |
| C1 | Faixa `idade entre 12 e 18` — condição única, inteira | Âncora na literatura: gabarito conferível contra a bibliografia |
| C2 | Realizar login — usuário (texto, 5 a 20, obrigatório) e senha (texto, 8 a 20, obrigatório) | Múltiplas condições, Valor Nominal Válido, mascaramento, AVL sobre comprimento |
| C3 | Registrar compra — valor de R$ 0,01 a R$ 5.000,00, incremento 0,01 | Domínio decimal e o campo Incremento |
| C4 | Cadastrar usuário — perfil ∈ {aluno, professor, coordenador} | Uma classe válida por valor e declaração de inaplicabilidade da AVL |
| C5 | Nome — texto de 1 a 50, obrigatório | Comprimento zero derivado pela AVL e sua Redundância com a classe de ausência |

CDU sem Condições de Entrada e condição sem Restrição não integram os Cenários Controlados:
não geram casos, e portanto verificam a regra de aptidão à geração, não a corretude das
técnicas. Pertencem à suíte de testes da aplicação, e os dois planos permanecem separados no
texto para que a validação não pareça inflada.

---

### 8.2 Registro de Divergências

Cada Divergência é registrada com as colunas: Cenário, Condição, Técnica, Esperado, Gerado,
Tipo e Causa, além do desfecho.

- **Tipo** — caso ausente, caso excedente, classificação divergente, valor divergente ou
  justificativa divergente.
- **Causa** — defeito de implementação, erro do Gabarito ou ambiguidade da técnica.

O Gabarito é derivado manualmente e pode conter erro. Corrigi-lo é permitido, porém toda
correção é versionada no repositório, com data e justificativa no histórico: sem esse registro,
qualquer divergência poderia ser atribuída ao Gabarito e a validação voltaria a ser circular.

A causa "ambiguidade da técnica" é a mais relevante como resultado. A literatura determina que
se escolha um elemento de cada classe válida, sem especificar qual — a plataforma adota o ponto
médio, e uma derivação manual tenderia a um valor redondo. Ambas são corretas pelo critério, e
a divergência evidencia que a técnica é subespecificada nesse ponto.

## 9. Riscos

| Risco | Mitigação |
| --- | --- |
| Aumento de escopo | Todo recurso é avaliado contra o fluxo CDU → PCE/AVL → casos → Markdown; o que não o serve fica fora |
| Template de CDU indefinido na implementação | Estrutura do template e das Condições de Entrada validada com a orientação antes de telas e banco |
| Validação circular | Gabarito elaborado e datado antes da implementação, com os exemplos da literatura como primeiros cenários |
| Atraso na implementação | O motor é independente de banco e interface e pode ser implementado e testado isoladamente, antes deles |


