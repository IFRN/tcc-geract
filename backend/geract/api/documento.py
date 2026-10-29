"""Documento de Casos de Teste em Markdown.

Recebe o caso de uso (no formato do gabarito), os casos gerados pelo motor e as técnicas não
aplicáveis, e monta o texto que o aluno exporta. Não acessa banco.

O documento começa com a especificação do caso de uso, para que os casos de teste possam ser
rastreados até o fluxo, as regras e as exceções de onde saíram.
"""

TIPOS = {
    "faixa_numerica": "Faixa numérica",
    "conjunto_de_valores": "Conjunto de valores",
    "texto_com_tamanho": "Texto com tamanho",
}

ROTULOS_SAIDA = {
    "fora_do_intervalo": "fora do intervalo",
    "fora_do_tamanho": "fora do tamanho",
    "fora_do_conjunto": "fora do conjunto",
    "abaixo": "abaixo do limite",
    "acima": "acima do limite",
    "ausente": "ausente",
}


def documento_markdown(caso_de_uso, casos, inaplicaveis):
    linhas = [
        "# Documento de Casos de Teste",
        "",
        f"## {caso_de_uso['codigo']} – {caso_de_uso['nome']}",
        "",
    ]
    linhas += _identificacao(caso_de_uso)
    linhas += _texto_livre("Fluxo normal", caso_de_uso.get("fluxo_normal"))
    linhas += _texto_livre("Fluxos alternativos", caso_de_uso.get("fluxos_alternativos"))
    linhas += _pos_condicoes(caso_de_uso)
    linhas += _tabela_regras(caso_de_uso.get("regras_negocio", []))
    linhas += _tabela_excecoes(caso_de_uso.get("excecoes", []))
    linhas += _tabela_variaveis(caso_de_uso.get("variaveis_entrada", []))

    linhas += ["## Casos de teste", ""]
    linhas += [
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


def _identificacao(caso):
    campos = [
        ("Ator principal", caso.get("ator_principal")),
        ("Evento disparador", caso.get("evento_disparador")),
        ("Pré-condição", caso.get("pre_condicao")),
    ]
    linhas = [f"- **{nome}:** {valor}" for nome, valor in campos if valor]
    return linhas + [""] if linhas else []


def _texto_livre(titulo, texto):
    if not texto:
        return []
    return [f"### {titulo}", "", texto, ""]


def _pos_condicoes(caso):
    campos = [
        ("Em caso de sucesso", caso.get("pos_condicao_sucesso")),
        ("Em caso de falha", caso.get("pos_condicao_falha")),
    ]
    itens = [f"- **{nome}:** {valor}" for nome, valor in campos if valor]
    return ["### Pós-condições", "", *itens, ""] if itens else []


def _tabela_regras(regras):
    if not regras:
        return []
    linhas = ["### Regras de negócio", "", "| Código | Descrição |", "| --- | --- |"]
    linhas += [f"| {_celula(r['codigo'])} | {_celula(r['descricao'])} |" for r in regras]
    return linhas + [""]


def _tabela_excecoes(excecoes):
    if not excecoes:
        return []
    linhas = ["### Exceções", "", "| Código | Descrição | Origem |", "| --- | --- | --- |"]
    linhas += [
        f"| {_celula(e['codigo'])} | {_celula(e['descricao'])} | {e.get('origem') or '—'} |"
        for e in excecoes
    ]
    return linhas + [""]


def _tabela_variaveis(variaveis):
    if not variaveis:
        return []
    linhas = [
        "### Variáveis de entrada",
        "",
        "| Variável | Tipo | Obrigatória | Condições | Saídas esperadas |",
        "| --- | --- | --- | --- | --- |",
    ]
    for v in variaveis:
        linhas.append(
            f"| {_celula(v['nome'])} | {TIPOS.get(v['tipo'], v['tipo'])} "
            f"| {'Sim' if v['obrigatoria'] else 'Não'} "
            f"| {_celula(_condicoes(v))} | {_celula(_saidas(v)) or '—'} |"
        )
    return linhas + [""]


def _condicoes(v):
    c = v.get("condicoes") or {}
    if v["tipo"] == "faixa_numerica":
        partes = [
            f"limite inferior {_numero(c.get('limite_inferior'))}",
            f"limite superior {_numero(c.get('limite_superior'))}",
            f"incremento {_numero(c.get('incremento', 1))}",
        ]
    elif v["tipo"] == "texto_com_tamanho":
        partes = [
            f"mínimo {_numero(c.get('tamanho_minimo'))} caracteres",
            f"máximo {_numero(c.get('tamanho_maximo'))} caracteres",
        ]
    else:
        partes = [", ".join(f'"{valor}"' for valor in c.get("valores_admitidos", []))]
    return "; ".join(partes)


def _saidas(v):
    return "; ".join(
        f"{ROTULOS_SAIDA.get(chave, chave)}: {codigo}"
        for chave, codigo in (v.get("saida_esperada") or {}).items()
    )


def _numero(valor):
    if valor is None:
        return "—"
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


def _celula(texto):
    return str(texto or "").replace("|", "\\|").replace("\n", " ")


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
