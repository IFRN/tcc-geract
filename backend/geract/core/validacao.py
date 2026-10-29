"""Validação do caso de uso no formato do gabarito.

Há duas perguntas diferentes:
- `erros_de_cadastro`: o caso pode ser salvo? Vale também para rascunho: só exige os campos
  obrigatórios e que os códigos não se repitam.
- `erros_para_geracao`: o motor consegue gerar casos? Exige RNG01 (ao menos uma variável com
  condição), condições coerentes e saídas para todas as classes inválidas.

Cada função devolve uma lista de mensagens. Lista vazia quer dizer que não há erro.
"""

from decimal import Decimal, InvalidOperation

CAMPOS_OBRIGATORIOS = ("codigo", "nome", "ator_principal", "fluxo_normal")
TIPOS = ("faixa_numerica", "conjunto_de_valores", "texto_com_tamanho")


def erros_de_cadastro(caso):
    erros = []

    for campo in CAMPOS_OBRIGATORIOS:
        if not caso.get(campo):
            erros.append(f"O campo {campo} é obrigatório.")

    regras = caso.get("regras_negocio", [])
    excecoes = caso.get("excecoes", [])
    variaveis = caso.get("variaveis_entrada", [])

    codigos_regra = [r["codigo"] for r in regras]
    codigos_excecao = [e["codigo"] for e in excecoes]
    erros += _repetidos("regra de negócio", codigos_regra)
    erros += _repetidos("exceção", codigos_excecao)

    for excecao in excecoes:
        origem = excecao.get("origem")
        if origem and origem not in codigos_regra:
            erros.append(f"A exceção {excecao['codigo']} aponta para a regra {origem}, que não existe.")

    nomes = [v.get("nome") for v in variaveis]
    erros += _repetidos("variável de entrada", nomes)

    for v in variaveis:
        nome = v.get("nome")
        if v.get("tipo") not in TIPOS:
            erros.append(f"A variável {nome} tem um tipo inválido: {v.get('tipo')}.")
        origem = v.get("origem")
        if origem and origem not in codigos_regra:
            erros.append(f"A variável {nome} aponta para a regra {origem}, que não existe.")

    return erros


def erros_para_geracao(caso):
    erros = erros_de_cadastro(caso)

    variaveis = caso.get("variaveis_entrada", [])
    if not any(v.get("condicoes") for v in variaveis):
        erros.append("O caso de uso precisa de ao menos uma variável de entrada com ao menos uma condição.")
        return erros

    codigos_excecao = {e["codigo"] for e in caso.get("excecoes", [])}
    for v in variaveis:
        erros += _erros_de_condicoes(v)
        erros += _erros_de_saidas(v, codigos_excecao)

    return erros


def _erros_de_condicoes(v):
    nome = v["nome"]
    c = v.get("condicoes") or {}
    tipo = v.get("tipo")

    if tipo == "faixa_numerica":
        inferior = _numero(c.get("limite_inferior"))
        superior = _numero(c.get("limite_superior"))
        if inferior is None or superior is None:
            return [f"A faixa {nome} precisa de limite_inferior e limite_superior numéricos."]
        if inferior >= superior:
            return [f"Na faixa {nome}, o limite inferior precisa ser menor que o superior."]
        incremento = c.get("incremento", 1)
        if _numero(incremento) is None or _numero(incremento) <= 0:
            return [f"O incremento da faixa {nome} precisa ser um número maior que zero."]
        return []

    if tipo == "texto_com_tamanho":
        minimo = _numero(c.get("tamanho_minimo"))
        maximo = _numero(c.get("tamanho_maximo"))
        if minimo is None or maximo is None:
            return [f"O texto {nome} precisa de tamanho_minimo e tamanho_maximo numéricos."]
        if minimo < 0 or minimo > maximo:
            return [f"No texto {nome}, o tamanho mínimo precisa estar entre zero e o máximo."]
        return []

    if tipo == "conjunto_de_valores":
        valores = c.get("valores_admitidos") or []
        if not valores:
            return [f"O conjunto {nome} precisa de ao menos um valor admitido."]
        return _repetidos(f"valores admitidos de {nome}", valores)

    return []


def _erros_de_saidas(v, codigos_excecao):
    nome = v["nome"]
    saidas = v.get("saida_esperada") or {}
    erros = []

    if v["tipo"] == "conjunto_de_valores":
        if "fora_do_conjunto" not in saidas:
            erros.append(f"O conjunto {nome} precisa de saída para valor fora do conjunto.")
    elif v["tipo"] in ("faixa_numerica", "texto_com_tamanho"):
        abaixo = saidas.get("abaixo")
        acima = saidas.get("acima")
        fora = [chave for chave in saidas if chave not in ("ausente", "abaixo", "acima")]
        if not ((abaixo and acima) or fora):
            erros.append(f"A variável {nome} precisa de saída para os valores fora do intervalo.")

    if v.get("obrigatoria") and "ausente" not in saidas:
        erros.append(f"A variável obrigatória {nome} precisa de saída para a ausência de valor.")

    for codigo in saidas.values():
        if codigo and codigo not in codigos_excecao:
            erros.append(f"A variável {nome} aponta para a exceção {codigo}, que não existe.")

    return erros


def _repetidos(descricao, valores):
    erros = []
    vistos = set()
    for valor in valores:
        if valor in vistos:
            erros.append(f"Valor repetido em {descricao}: {valor}.")
        vistos.add(valor)
    return erros


def _numero(valor):
    if valor is None or isinstance(valor, bool):
        return None
    try:
        return Decimal(str(valor))
    except InvalidOperation:
        return None
