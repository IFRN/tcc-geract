"""Gera o apêndice do TCC a partir do gabarito.

Fonte única (ADR-0005): o apêndice não é transcrito à mão, de modo que não pode divergir
do que os testes do motor verificam.

Uso:  python scripts/gerar_apendice.py > apendice-gabarito.md
"""

from pathlib import Path
import sys
import yaml

GABARITO = Path(__file__).resolve().parents[1] / "gabarito"


def formatar_numero(valor) -> str:
    """Número no padrão brasileiro: 5.000,01; inteiros sem casas decimais."""
    texto = f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return texto[:-3] if texto.endswith(",00") and float(valor) == int(float(valor)) else texto


def formatar_valor(valor) -> str:
    """Como o dado de teste aparece no apêndice.

    Textos gerados pela regra P5 (caractere `a` repetido) são mostrados pelo comprimento,
    para que um valor de 51 caracteres não ocupe a célula inteira.
    """
    if valor is None:
        return "ausente (nulo)"
    if isinstance(valor, str):
        if valor == "":
            return "texto vazio"
        if set(valor) == {"a"}:
            return f"\"a\" × {len(valor)}"
        return valor
    return formatar_numero(valor)


def formatar_entrada(entrada: dict) -> str:
    return "; ".join(f"{k} = {formatar_valor(v)}" for k, v in entrada.items())


def formatar_resultado(caso: dict) -> str:
    saida = caso.get("saida_esperada")
    return f"{caso['resultado_esperado']} ({saida})" if saida else caso["resultado_esperado"]


def formatar_redundancia(caso: dict) -> str:
    red = caso.get("redundante_com")
    if not red:
        return "–"
    return ", ".join(red) if isinstance(red, list) else str(red)


def cenarios():
    for arquivo in sorted(GABARITO.glob("*.yaml")):
        yield yaml.safe_load(arquivo.read_text(encoding="utf-8"))


def main() -> None:
    print("# APÊNDICE A – GABARITO DOS CENÁRIOS CONTROLADOS\n")
    for cenario in cenarios():
        cdu = cenario["caso_de_uso"]
        print(f"## {cenario['cenario']} – {cdu['nome']} ({cdu['codigo']})\n")
        print(" ".join(cenario["exercita"].split()) + "\n")

        print("| ID | Técnica | Entrada | Resultado esperado | Base | Redundante com | Justificativa |")
        print("| --- | --- | --- | --- | --- | --- | --- |")
        for caso in cenario["casos_esperados"]:
            just = " ".join(caso["justificativa"].split())
            print(
                f"| {caso['id']} | {caso['tecnica']} | {formatar_entrada(caso['entrada'])} "
                f"| {formatar_resultado(caso)} | {caso.get('base', '')} "
                f"| {formatar_redundancia(caso)} | {just} |"
            )
        print()

        for item in cenario.get("inaplicabilidades_esperadas") or []:
            motivo = " ".join(item["motivo"].split())
            print(f"**{item['tecnica']} inaplicável a `{item['variavel']}`:** {motivo}\n")


if __name__ == "__main__":
    sys.exit(main())
