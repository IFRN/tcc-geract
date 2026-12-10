# GeraCT

Plataforma web que gera casos de teste funcionais a partir de Casos de Uso estruturados, aplicando Particionamento por Classes de Equivalência (PCE) e Análise de Valor Limite (AVL). O usuário preenche um template de CDU declarando as variáveis de entrada e suas condições; a plataforma deriva as classes válidas e inválidas, os valores de limite e os casos de teste correspondentes, cada um acompanhado da justificativa que explica por que aquele valor existe.

O público-alvo é o estudante que está aprendendo a projetar testes funcionais. A explicação de cada caso é parte do produto, não metadado: a plataforma existe para reduzir a barreira conceitual da etapa de derivação, não para acelerar a execução de testes.

## Trabalho de Conclusão de Curso

**Título:** Geração de casos de teste funcionais a partir de casos de uso estruturados: uma plataforma web de apoio ao ensino de particionamento por classes de equivalência e análise de valor limite

**Autora:** Emanuelly Karine Fernandes dos Santos

**Orientadora:** Marilia Freire

**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas — IFRN, Campus Natal-Central

## Pré-requisitos

- Python 3.12 (o projeto usa Django 5.2, que exige Python 3.10 ou superior)
- Docker, para subir o PostgreSQL. Os testes do Django e o servidor precisam dele.

## Banco de dados (PostgreSQL)

O banco roda em um container Docker, na porta `5433` para não conflitar com um PostgreSQL já instalado na `5432`:

```bash
docker run -d --name geract-pg \
  -e POSTGRES_USER=geract \
  -e POSTGRES_PASSWORD=<escolha-uma-senha> \
  -e POSTGRES_DB=geract \
  -p 5433:5432 postgres:16
```

O `docker run` só é necessário na primeira vez. Depois de reiniciar o computador, o container fica parado; para religá-lo:

```bash
docker start geract-pg
```

Depois de criar o container, configure as variáveis de conexão. O `settings.py` carrega automaticamente o arquivo `.env` na raiz do repositório, sem sobrescrever variáveis já definidas no ambiente:

| Variável | Padrão | Valor para o container acima |
| --- | --- | --- |
| `POSTGRES_DB` | `geract` | `geract` |
| `POSTGRES_USER` | `geract` | `geract` |
| `POSTGRES_PASSWORD` | vazio | a senha escolhida |
| `POSTGRES_HOST` | `localhost` | `localhost` |
| `POSTGRES_PORT` | `5432` | `5433` |

Crie o arquivo `.env` na raiz (já ignorado pelo Git):

```bash
POSTGRES_PASSWORD=<escolha-uma-senha>
POSTGRES_USER=geract
POSTGRES_PORT=5433
```

## Ambiente Python

A partir da raiz do repositório:

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

## Rodar com o front

O front é um arquivo único, `frontend/index.html`, e o próprio Django o serve na mesma origem da API. Não há build nem `npm`.

```bash
cd backend
python manage.py migrate
python manage.py carregar_exemplos     # opcional: cria os cinco cenários do gabarito
python manage.py runserver
```

Abra `http://127.0.0.1:8000/`. A lista de CDUs, o editor, os casos gerados e a exportação em Markdown usam a API.

## Rodar sem o front (só a API)

Use os mesmos passos de banco e migração, e não precisa abrir a página. Os endpoints ficam em `http://127.0.0.1:8000/api/`:

| Método e caminho | O que faz |
| --- | --- |
| `GET /api/casos-de-uso/` | lista os CDUs (código e nome) |
| `POST /api/casos-de-uso/` | cadastra um CDU (rascunho permitido) |
| `GET /api/casos-de-uso/<codigo>/` | lê um CDU |
| `PUT /api/casos-de-uso/<codigo>/` | substitui um CDU |
| `DELETE /api/casos-de-uso/<codigo>/` | exclui um CDU |
| `GET /api/casos-de-uso/<codigo>/casos/` | gera os casos de teste (422 se o CDU ainda não puder ser gerado) |
| `GET /api/casos-de-uso/<codigo>/documento/` | documento de casos de teste em Markdown |

Exemplo, com os cenários já carregados:

```bash
curl http://127.0.0.1:8000/api/casos-de-uso/CDU-001/casos/
```

## Testes

Há duas suítes, com requisitos diferentes:

```bash
cd backend

# Motor, validação e gabarito. Não precisa de banco nem do Django.
pytest

# API e modelos do Django. Precisa do PostgreSQL rodando.
python manage.py test geract.api
```

Para rodar tudo, execute as duas.

### Testar o motor isoladamente

O `pytest` roda apenas `backend/tests/`, que contém a suíte do gabarito (`test_gabarito.py`) e a validação do caso de uso (`test_validacao.py`). Nenhum desses testes inicia o Django nem acessa o banco, então o motor pode ser verificado sozinho.

Para cada caso esperado de cada cenário em `gabarito/`, a suíte do gabarito confere:

- **id**: o motor gera um caso com o mesmo identificador;
- **técnica**: PCE ou AVL;
- **entrada**: os valores de cada variável;
- **classe**: válida ou inválida;
- **resultado esperado**: aceito ou rejeitado;
- **saída de exceção**: E01, E02 etc. (casos válidos não têm saída);
- **redundância**: os casos com a mesma entrada estão marcados entre si;
- **justificativa**: existe e menciona pelo menos uma variável do caso. O texto não é comparado palavra por palavra.

Também há testes que conferem que o motor não gera casos a mais e que a mesma entrada produz sempre a mesma saída.

Para rodar só um cenário, use o nome dele com `-k`. Por exemplo, o login (C2):

```bash
pytest -k C2
```

Para chamar o motor direto num terminal Python, a partir de `backend/`:

```python
import yaml
from geract.core.gerador import gerar_casos

with open("../gabarito/c2-login.yaml", encoding="utf-8") as arquivo:
    caso = yaml.safe_load(arquivo)["caso_de_uso"]

for c in gerar_casos(caso):
    print(c["id"], c["tecnica"], c["entrada"], c["classe"], c["saida_esperada"])
```

A função recebe o caso de uso no mesmo formato do gabarito e devolve uma lista de dicionários, cada um com `id`, `tecnica`, `entrada`, `classe`, `resultado_esperado`, `saida_esperada`, `justificativa`, `variavel`, `posicao` e `redundante_com`.

## Documentação

- [Documento de Visão](docs/documento-de-visao.md) — usuários, escopo, recursos, requisitos não funcionais e validação
- [Glossário](GLOSSARIO.md) — terminologia do domínio
- [Template de CDU](docs/template-cdu.md) — estrutura de entrada da plataforma
- [Decisões de arquitetura](docs/adr/) — ADRs
- Diagramas em Mermaid: [arquitetura em camadas](docs/arquitetura-camadas.mmd), [fluxo da plataforma](docs/fluxo-geract.mmd) e [modelo de dados](docs/modelo-dados.mmd)

## Apêndice do TCC

O apêndice com o gabarito dos cenários é gerado a partir de `gabarito/`, sem transcrição manual (ADR-0005). A partir da raiz do repositório:

```bash
python scripts/gerar_apendice.py > apendice-gabarito.md
```

## Estrutura

```
backend/    Django (config/) e domínio da aplicação (geract/core/, geract/api/)
frontend/   HTML único (index.html), servido pelo Django
gabarito/   cenários controlados em YAML — fonte única da validação
scripts/    geração do apêndice do TCC a partir do gabarito
docs/       documento de visão, template de CDU, ADRs e diagramas
```
