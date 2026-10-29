"""Validação do caso de uso antes de salvar e antes de gerar (geract.core.validacao)."""

import copy
from pathlib import Path

import yaml

from geract.core import validacao

GABARITO = Path(__file__).resolve().parents[2] / "gabarito"


def caso_do_gabarito(nome_arquivo):
    with (GABARITO / nome_arquivo).open(encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)["caso_de_uso"]


def test_cenarios_do_gabarito_sao_validos_para_geracao():
    for arquivo in sorted(GABARITO.glob("*.yaml")):
        caso = caso_do_gabarito(arquivo.name)
        assert validacao.erros_para_geracao(caso) == [], arquivo.name


def test_cadastro_exige_campos_obrigatorios():
    caso = copy.deepcopy(caso_do_gabarito("c1-idade.yaml"))
    del caso["fluxo_normal"]
    assert validacao.erros_de_cadastro(caso) == ["O campo fluxo_normal é obrigatório."]


def test_rascunho_sem_variaveis_e_aceito_no_cadastro():
    caso = copy.deepcopy(caso_do_gabarito("c1-idade.yaml"))
    caso["variaveis_entrada"] = []
    assert validacao.erros_de_cadastro(caso) == []


def test_geracao_exige_variavel_com_condicao():
    caso = copy.deepcopy(caso_do_gabarito("c1-idade.yaml"))
    caso["variaveis_entrada"] = []
    erros = validacao.erros_para_geracao(caso)
    assert any("ao menos uma variável" in erro for erro in erros)


def test_faixa_com_limite_inferior_maior_que_superior_e_recusada():
    caso = copy.deepcopy(caso_do_gabarito("c1-idade.yaml"))
    caso["variaveis_entrada"][0]["condicoes"]["limite_inferior"] = 20
    erros = validacao.erros_para_geracao(caso)
    assert any("limite inferior precisa ser menor" in erro for erro in erros)


def test_conjunto_sem_valores_e_recusado_na_geracao():
    caso = copy.deepcopy(caso_do_gabarito("c4-perfil.yaml"))
    caso["variaveis_entrada"][0]["condicoes"]["valores_admitidos"] = []
    erros = validacao.erros_para_geracao(caso)
    assert any("ao menos um valor admitido" in erro for erro in erros)


def test_saida_apontando_para_excecao_inexistente_e_recusada():
    caso = copy.deepcopy(caso_do_gabarito("c1-idade.yaml"))
    caso["variaveis_entrada"][0]["saida_esperada"]["fora_do_intervalo"] = "E99"
    erros = validacao.erros_para_geracao(caso)
    assert any("E99" in erro for erro in erros)


def test_variavel_obrigatoria_sem_saida_de_ausencia_e_recusada():
    caso = copy.deepcopy(caso_do_gabarito("c2-login.yaml"))
    del caso["variaveis_entrada"][0]["saida_esperada"]["ausente"]
    erros = validacao.erros_para_geracao(caso)
    assert any("saída para a ausência de valor" in erro for erro in erros)
