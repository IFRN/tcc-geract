# GeraCT

Plataforma web que gera casos de teste funcionais a partir de Casos de Uso estruturados,
aplicando Particionamento por Classes de Equivalência (PCE) e Análise de Valor Limite (AVL).
O usuário preenche um template de CDU declarando as condições de entrada e suas restrições; a
plataforma deriva as classes válidas e inválidas, os valores de limite e os casos de teste
correspondentes, cada um acompanhado da justificativa que explica por que aquele valor existe.

O público-alvo é o estudante que está aprendendo a projetar testes funcionais. A explicação de
cada caso é parte do produto, não metadado: a plataforma existe para reduzir a barreira
conceitual da etapa de derivação, não para acelerar a execução de testes.

## Trabalho de Conclusão de Curso

**Título:** Geração de casos de teste funcionais a partir de casos de uso estruturados: uma
plataforma web de apoio ao ensino de particionamento por classes de equivalência e análise de
valor limite

**Autora:** Emanuelly Karine Fernandes dos Santos

**Orientadora:** Marilia Freire

**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas — IFRN, Campus Natal-Central

## Ambiente local

> A preencher conforme o ambiente for configurado (a partir de 12/10), mantendo as dependências
> fixadas — o RNF04 exige que o projeto suba a partir deste README, em repositório limpo.

```bash
# backend
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py runserver

# frontend
cd frontend && npm install && npm run dev
```

## Testes

O motor de geração é independente de banco, framework web e interface. Sua suíte é derivada dos
cenários do Gabarito, em `gabarito/`.

```bash
cd backend && pytest
```

## Documentação

- [Documento de Visão](docs/documento-de-visao.md) — usuários, escopo, recursos, requisitos não funcionais e validação
- [Glossário](GLOSSARIO.md) — terminologia do domínio
- [Template de CDU](docs/template-cdu.md) — estrutura de entrada da plataforma
- [Decisões de arquitetura](docs/adr/) — ADRs

## Estrutura

```
backend/    Django; o motor PCE/AVL isolado de banco e web
frontend/   React + TypeScript
gabarito/   cenários controlados em YAML — fonte única da validação
scripts/    geração do apêndice do TCC a partir do gabarito
docs/       documento de visão, template de CDU e ADRs
```
