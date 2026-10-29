"""Compara a saída do motor de geração com o Gabarito.

Os cenários controlados vivem em `gabarito/*.yaml` e são a fonte única da validação
(ADR-0005). Este módulo não contém casos de teste escritos à mão: cada caso esperado no
gabarito vira um teste parametrizado.

O motor ainda não existe. Enquanto `geract.core.gerador` não for implementado, a suíte
é pulada com uma mensagem explícita, em vez de falhar por erro de importação.
"""

from pathlib import Path

import pytest
import yaml

GABARITO = Path(__file__).resolve().parents[2] / "gabarito"

motor = pytest.importorskip(
    "geract.core.gerador",
    reason="motor de geração ainda não implementado",
)


def carregar_cenarios():
    for arquivo in sorted(GABARITO.glob("*.yaml")):
        with arquivo.open(encoding="utf-8") as f:
            yield yaml.safe_load(f)


def casos_parametrizados():
    for cenario in carregar_cenarios():
        for esperado in cenario["casos_esperados"]:
            yield pytest.param(
                cenario["caso_de_uso"],
                esperado,
                id=f"{cenario['cenario']}-{esperado['id']}",
            )


def gerados_por_cenario(caso_de_uso):
    """Executa o motor uma vez por caso de uso e indexa o resultado por id."""
    return {c["id"]: c for c in motor.gerar_casos(caso_de_uso)}


@pytest.mark.parametrize("caso_de_uso, esperado", list(casos_parametrizados()))
def test_caso_do_gabarito(caso_de_uso, esperado):
    gerados = gerados_por_cenario(caso_de_uso)

    assert esperado["id"] in gerados, (
        f"caso ausente: o motor não produziu {esperado['id']} "
        f"({esperado['tecnica']}, {esperado['justificativa'].strip()[:60]}…)"
    )

    obtido = gerados[esperado["id"]]

    assert obtido["tecnica"] == esperado["tecnica"], "técnica divergente"
    assert obtido["entrada"] == esperado["entrada"], "valor divergente"
    assert obtido["classe"] == esperado["classe"], "classificação divergente"
    assert obtido["resultado_esperado"] == esperado["resultado_esperado"], (
        "resultado esperado divergente"
    )


@pytest.mark.parametrize(
    "cenario", [pytest.param(c, id=c["cenario"]) for c in carregar_cenarios()]
)
def test_sem_casos_excedentes(cenario):
    """O motor não deve produzir casos que o gabarito não prevê."""
    esperados = {c["id"] for c in cenario["casos_esperados"]}
    gerados = set(gerados_por_cenario(cenario["caso_de_uso"]))
    excedentes = gerados - esperados
    assert not excedentes, f"casos excedentes: {sorted(excedentes)}"


@pytest.mark.parametrize(
    "cenario", [pytest.param(c, id=c["cenario"]) for c in carregar_cenarios()]
)
def test_inaplicabilidade_declarada(cenario):
    """Quando uma técnica não se aplica, o motor declara o motivo (RF17)."""
    esperadas = cenario.get("inaplicabilidades_esperadas") or []
    if not esperadas:
        pytest.skip("cenário sem inaplicabilidade prevista")

    declaradas = motor.inaplicabilidades(cenario["caso_de_uso"])
    for item in esperadas:
        achada = [
            d
            for d in declaradas
            if d["variavel"] == item["variavel"] and d["tecnica"] == item["tecnica"]
        ]
        assert achada, (
            f"{item['tecnica']} deveria ser declarada inaplicável a "
            f"{item['variavel']}, com o motivo"
        )
        assert achada[0].get("motivo"), "inaplicabilidade declarada sem motivo"


@pytest.mark.parametrize(
    "cenario", [pytest.param(c, id=c["cenario"]) for c in carregar_cenarios()]
)
def test_determinismo(cenario):
    """RNF01: a mesma entrada produz sempre a mesma saída, na mesma ordem."""
    primeira = motor.gerar_casos(cenario["caso_de_uso"])
    segunda = motor.gerar_casos(cenario["caso_de_uso"])
    assert primeira == segunda


def _como_conjunto(valor):
    """O gabarito escreve `redundante_com` como nulo, um id ou uma lista."""
    if valor is None:
        return set()
    if isinstance(valor, str):
        return {valor}
    return set(valor)


@pytest.mark.parametrize("caso_de_uso, esperado", list(casos_parametrizados()))
def test_saida_esperada(caso_de_uso, esperado):
    """Casos inválidos apontam a exceção correta (E01, E02); casos válidos não apontam nenhuma."""
    obtido = gerados_por_cenario(caso_de_uso)[esperado["id"]]
    assert obtido["saida_esperada"] == esperado.get("saida_esperada"), "saída divergente"


@pytest.mark.parametrize("caso_de_uso, esperado", list(casos_parametrizados()))
def test_redundancia(caso_de_uso, esperado):
    """Casos com a mesma entrada são marcados como redundantes entre si."""
    obtido = gerados_por_cenario(caso_de_uso)[esperado["id"]]
    assert set(obtido["redundante_com"] or []) == _como_conjunto(esperado["redundante_com"]), (
        "redundância divergente"
    )


@pytest.mark.parametrize("caso_de_uso, esperado", list(casos_parametrizados()))
def test_justificativa_menciona_variavel(caso_de_uso, esperado):
    """A justificativa é gerada por modelo, então não é comparada palavra por palavra com o
    gabarito. Aqui basta que exista e que cite ao menos uma variável da entrada."""
    obtido = gerados_por_cenario(caso_de_uso)[esperado["id"]]
    justificativa = obtido["justificativa"]
    assert justificativa, "justificativa vazia"
    assert any(nome in justificativa for nome in obtido["entrada"]), (
        "justificativa não menciona nenhuma variável"
    )
