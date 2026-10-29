"""Documento de Casos de Teste em Markdown.

Recebe o caso de uso, os casos gerados pelo motor e as técnicas não aplicáveis, e monta o
texto que o aluno exporta. Não acessa banco.
"""


def documento_markdown(caso_de_uso, casos, inaplicaveis):
    linhas = [
        "# Documento de Casos de Teste",
        "",
        f"**Caso de uso:** {caso_de_uso['codigo']} – {caso_de_uso['nome']}",
        "",
        f"**Ator principal:** {caso_de_uso['ator_principal']}",
        "",
        "## Casos de teste",
        "",
        "| ID | Técnica | Entrada | Classe | Resultado | Saída | Redundante com |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for caso in casos:
        linhas.append(
            f"| {caso['id']} | {caso['tecnica']} | {_entrada(caso['entrada'])} | {caso['classe']} "
            f"| {caso['resultado_esperado']} | {caso['saida_esperada'] or '—'} "
            f"| {_redundancia(caso)} |"
        )

    linhas += ["", "## Justificativas", ""]
    for caso in casos:
        linhas.append(f"- **{caso['id']}:** {caso['justificativa']}")

    if inaplicaveis:
        linhas += ["", "## Técnicas não aplicáveis", ""]
        for item in inaplicaveis:
            linhas.append(f"- **{item['tecnica']} em {item['variavel']}:** {item['motivo']}")

    return "\n".join(linhas) + "\n"


def _entrada(entrada):
    partes = [f"{nome} = {_mostrar(valor)}" for nome, valor in entrada.items()]
    return "; ".join(partes).replace("|", "\\|")


def _mostrar(valor):
    if valor is None:
        return "nulo"
    if valor == "":
        return '`""`'
    if isinstance(valor, float) and valor.is_integer():
        return f"`{int(valor)}`"
    return f"`{valor}`"


def _redundancia(caso):
    ids = caso["redundante_com"] or []
    return ", ".join(ids) if ids else "—"
