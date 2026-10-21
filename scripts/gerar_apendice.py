"""Gera o apêndice do TCC a partir do gabarito.

Fonte única (ADR-0005): o apêndice não é transcrito à mão, de modo que não pode divergir
do que os testes do motor verificam.

Uso:  python scripts/gerar_apendice.py > apendice-gabarito.md
"""

from pathlib import Path
import sys
import yaml

GABARITO = Path(__file__).resolve().parents[1] / "gabarito"


def main() -> None:
    print("# APÊNDICE A – GABARITO DOS CENÁRIOS CONTROLADOS\n")
    for arquivo in sorted(GABARITO.glob("*.yaml")):
        cenario = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
        cdu = cenario["caso_de_uso"]
        print(f"## {cenario['cenario']} – {cenario['titulo']}\n")
        print(f"**Caso de uso:** {cdu['codigo']} – {cdu['nome']}  ")
        print(f"**Derivado em:** {cenario['data_derivacao']}\n")
        print(cenario["exercita"].strip() + "\n")

        print("| ID | Técnica | Entrada | Classe | Resultado esperado | Justificativa |")
        print("| --- | --- | --- | --- | --- | --- |")
        for caso in cenario["casos_esperados"]:
            entrada = ", ".join(f"{k} = {v!r}" for k, v in caso["entrada"].items())
            just = " ".join(caso["justificativa"].split())
            print(
                f"| {caso['id']} | {caso['tecnica']} | {entrada} | {caso['classe']} "
                f"| {caso['resultado_esperado']} | {just} |"
            )
        print()

        for item in cenario.get("inaplicabilidades_esperadas") or []:
            motivo = " ".join(item["motivo"].split())
            print(f"**{item['tecnica']} inaplicável a `{item['variavel']}`:** {motivo}\n")


if __name__ == "__main__":
    sys.exit(main())
