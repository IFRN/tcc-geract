"""Motor de geração de casos de teste pelas técnicas PCE e AVL.

Recebe o caso de uso no formato do gabarito e devolve a lista de casos de teste. Não acessa
banco nem nada fora da biblioteca padrão, e a saída sai sempre na mesma ordem (RNF01).
"""

from decimal import Decimal, ROUND_FLOOR

CONJUNTO = "conjunto_de_valores"
TEXTO = "texto_com_tamanho"

#valor que fica no lugar de um valor fora do conjunto. a escolha é arbitrária (L3), então
#o motor usa um nome fixo e o gabarito do c4 usa o mesmo.
VALOR_FORA_DO_CONJUNTO = "valor_invalido"

MOTIVO_AVL_SEM_ORDEM = (
    "A análise do valor limite explora os limitantes das classes de equivalência, e a "
    "recomendação sobre conjuntos vale apenas para conjuntos ordenados. Um conjunto de valores "
    "sem ordem não tem primeiro nem último elemento, de modo que não há limites a explorar."
)


#1. gerar_casos é a função principal. Ela calcula o valor nominal de cada variável, chama o PCE e o AVL, numera os casos e marca a redundância.
def gerar_casos(caso_de_uso):
    #pega a lista de variáveis de entrada do caso de uso.
    variaveis = caso_de_uso["variaveis_entrada"]
    #pra cada variável de entrada, calcula o valor nominal dela. vira um dicionário {nome: valor}.
    nominal = {v["nome"]: valor_nominal(v) for v in variaveis}

    #junta os casos do PCE com os casos do AVL, nessa ordem.
    casos = casos_pce(variaveis, nominal) + casos_avl(variaveis, nominal)

    #numera os casos em ordem: CT-001, CT-002...
    for numero, atual in enumerate(casos, start=1):
        atual["id"] = f"CT-{numero:03d}"
    #preenche a lista de redundância de cada caso.
    marcar_redundancia(casos)
    return casos


#inaplicabilidades devolve a lista de variáveis de entrada que não podem ser testadas pelo AVL, com o motivo.
def inaplicabilidades(caso_de_uso):
    #pra cada variável de entrada do tipo conjunto, o AVL não se aplica. guarda o nome e o motivo.
    return [
        {"variavel": v["nome"], "tecnica": "AVL", "motivo": MOTIVO_AVL_SEM_ORDEM}
        for v in caso_de_uso["variaveis_entrada"]
        if v["tipo"] == CONJUNTO
    ]


#valor nominal é o valor usado nas outras variáveis enquanto uma delas é variada (P7). Para faixa, é o ponto médio arredondado para baixo no múltiplo do incremento (P1). Para texto, é o comprimento mínimo (P4). Para conjunto, é o primeiro valor admitido (L1).
#exemplo: se a variável é um inteiro de 1 a 10, o nominal é 5; se é um texto de 3 a 8 caracteres, o nominal é 3; se é um conjunto de valores admitidos [A, B, C], o nominal é A.
def valor_nominal(v):
    """Valor usado nas outras variáveis enquanto uma delas é variada (P7)."""
    #conjunto: o nominal é o primeiro valor admitido. sai daqui. 
    if v["tipo"] == CONJUNTO:
        return v["condicoes"]["valores_admitidos"][0]

    #pega o menor e o maior valor do domínio (ou o menor e o maior tamanho, se for texto).
    minimo, maximo = limites(v)
    #texto: o nominal é o comprimento mínimo. sai daqui.
    if v["tipo"] == TEXTO:
        return int(minimo)

    #faixa numérica: ponto médio entre o menor e o maior valor.
    passo = incremento(v)
    meio = (minimo + maximo) / 2
    #arredonda o ponto médio para baixo, num múltiplo exato do incremento.
    return (meio / passo).to_integral_value(rounding=ROUND_FLOOR) * passo


# --- PCE ---------------------------------------------------------------------------------
#2. casos_pce monta, nesta ordem: o caso válido com todas as variáveis no nominal; os casos válidos extras dos conjuntos; e, para cada variável, os inválidos (abaixo, acima e ausência).

def casos_pce(variaveis, nominal):
    #primeiro caso: todas as variáveis no valor nominal, e a classe é válida.
    casos = [caso_valido(variaveis, nominal)]

    #conjuntos: pra cada valor admitido além do primeiro, um caso válido com só essa variável trocada.
    for v in variaveis:
        if v["tipo"] == CONJUNTO:
            for valor in v["condicoes"]["valores_admitidos"][1:]:
                #copia o nominal e troca o valor só dessa variável.
                valores = trocar(nominal, v["nome"], valor)
                #monta a justificativa do caso.
                justificativa = (
                    f"Classe válida própria do valor admitido {valor} de {v['nome']}. "
                    + complemento(nominal)
                )
                casos.append(caso("PCE", variaveis, valores, True, justificativa, da_variavel=v["nome"]))

    #os inválidos, variável por variável, na ordem em que foram declaradas.
    for v in variaveis:
        casos += casos_pce_invalidos(variaveis, v, nominal)

    return casos


def caso_valido(variaveis, nominal):
    #pra cada variável de entrada, monta o trecho "nome = valor" da justificativa.
    partes = [f"{v['nome']} = {descrever(v, nominal[v['nome']])}" for v in variaveis]
    #junta os trechos em uma frase só.
    justificativa = "Classe válida: " + ", ".join(partes) + ", todos dentro do domínio admitido."
    #o caso válido usa o nominal sem mudar nada.
    return caso("PCE", variaveis, nominal, True, justificativa)


def casos_pce_invalidos(variaveis, v, nominal):
    #nome da variável e as saídas dela (as exceções que aparecem quando o valor é inválido).
    nome = v["nome"]
    saidas = v["saida_esperada"]
    casos = []

    #conjunto: só um caso inválido, com um valor que não está no conjunto.
    if v["tipo"] == CONJUNTO:
        #troca o valor dessa variável pelo valor fora do conjunto.
        valores = trocar(nominal, nome, VALOR_FORA_DO_CONJUNTO)
        justificativa = (
            f"Classe inválida: valor fora do conjunto admitido de {nome}. " + complemento(nominal)
        )
        #a saída desse caso é a exceção de "fora do conjunto".
        fora = saidas["fora_do_conjunto"]
        casos.append(caso("PCE", variaveis, valores, False, justificativa, fora, da_variavel=nome))
    else:
        #faixa ou texto: vê qual saída vale para cada lado (abaixo e acima).
        minimo, maximo = limites(v)
        passo = incremento(v)
        saida_abaixo, saida_acima = saidas_de_fora(saidas)

        #caso abaixo do mínimo: um passo antes do menor valor.
        abaixo = minimo - passo
        justificativa = (
            f"Classe inválida abaixo do mínimo de {nome}: {descrever(v, abaixo)}, "
            f"a um passo de {descrever(v, minimo)}. " + complemento(nominal)
        )
        valores = trocar(nominal, nome, abaixo)
        casos.append(caso("PCE", variaveis, valores, False, justificativa, saida_abaixo, da_variavel=nome))

        #caso acima do máximo: um passo depois do maior valor.
        acima = maximo + passo
        justificativa = (
            f"Classe inválida acima do máximo de {nome}: {descrever(v, acima)}, "
            f"a um passo de {descrever(v, maximo)}. " + complemento(nominal)
        )
        valores = trocar(nominal, nome, acima)
        casos.append(caso("PCE", variaveis, valores, False, justificativa, saida_acima, da_variavel=nome))

    #se a variável é obrigatória, também tem um caso de ausência de valor.
    if v["obrigatoria"]:
        # Ausência de valor: texto vazio (comprimento zero) para texto, nulo nos demais.
        ausente = 0 if v["tipo"] == TEXTO else None
        justificativa = (
            f"Classe inválida de ausência de valor em {nome}, decorrente da obrigatoriedade "
            f"da variável. " + complemento(nominal)
        )
        valores = trocar(nominal, nome, ausente)
        casos.append(caso("PCE", variaveis, valores, False, justificativa, saidas["ausente"], da_variavel=nome))

    return casos


# --- AVL ---------------------------------------------------------------------------------
#3. casos_avl_da_variavel cria os quatro casos AVL de uma variável, em quatro chamadas à vista, uma por linha, cada uma com a sua justificativa.

def casos_avl(variaveis, nominal):
    casos = []
    #pra cada variável de entrada que não é conjunto, junta os quatro casos AVL dela.
    for v in variaveis:
        if v["tipo"] != CONJUNTO:
            casos += casos_avl_da_variavel(variaveis, v, nominal)
    return casos


def casos_avl_da_variavel(variaveis, v, nominal):
    #nome da variável, o menor e o maior valor, o passo e as saídas de cada lado.
    nome = v["nome"]
    minimo, maximo = limites(v)
    passo = incremento(v)
    saida_abaixo, saida_acima = saidas_de_fora(v["saida_esperada"])
    #a frase que diz que as outras variáveis estão no nominal, se houver outras.
    complementar = complemento(nominal)

    # Na mesma ordem do gabarito: externo inferior, sobre inferior, sobre superior, externo superior.
    #primeiro caso: um passo abaixo do limite inferior (inválido, explora a classe vizinha).
    externo_inferior = caso(
        "AVL",
        variaveis,
        trocar(nominal, nome, minimo - passo),
        False,
        f"Dado imediatamente abaixo do limite inferior de {nome} "
        f"({descrever(v, minimo - passo)}), que explora a classe inválida vizinha. " + complementar,
        saida_abaixo,
        da_variavel=nome,
        posicao="lo-",
    )
    #segundo caso: exatamente no limite inferior (válido).
    sobre_inferior = caso(
        "AVL",
        variaveis,
        trocar(nominal, nome, minimo),
        True,
        f"Dado situado exatamente sobre o limite inferior de {nome} "
        f"({descrever(v, minimo)}). " + complementar,
        da_variavel=nome,
        posicao="lo",
    )
    #terceiro caso: exatamente no limite superior (válido).
    sobre_superior = caso(
        "AVL",
        variaveis,
        trocar(nominal, nome, maximo),
        True,
        f"Dado situado exatamente sobre o limite superior de {nome} "
        f"({descrever(v, maximo)}). " + complementar,
        da_variavel=nome,
        posicao="hi",
    )
    #quarto caso: um passo acima do limite superior (inválido, explora a classe vizinha).
    externo_superior = caso(
        "AVL",
        variaveis,
        trocar(nominal, nome, maximo + passo),
        False,
        f"Dado imediatamente acima do limite superior de {nome} "
        f"({descrever(v, maximo + passo)}), que explora a classe inválida vizinha. " + complementar,
        saida_acima,
        da_variavel=nome,
        posicao="hi+",
    )
    return [externo_inferior, sobre_inferior, sobre_superior, externo_superior]


# --- Peças comuns ------------------------------------------------------------------------

def limites(v):
    """Menor e maior valor do domínio. Em texto, são os comprimentos mínimo e máximo."""
    #as condições da variável, como o dicionário veio do caso de uso.
    c = v["condicoes"]
    #texto: os limites são os tamanhos mínimo e máximo.
    if v["tipo"] == TEXTO:
        return Decimal(c["tamanho_minimo"]), Decimal(c["tamanho_maximo"])
    #faixa: os limites são os valores inferior e superior. usa str pra não herdar a imprecisão do float.
    return Decimal(str(c["limite_inferior"])), Decimal(str(c["limite_superior"]))


def incremento(v):
    """Menor passo do domínio (P3, padrão 1). Em texto, o passo é de um caractere."""
    #texto: cada passo é um caractere.
    if v["tipo"] == TEXTO:
        return Decimal(1)
    #faixa: usa o incremento declarado, ou 1 se não tiver.
    return Decimal(str(v["condicoes"].get("incremento", 1)))


def saidas_de_fora(saidas):
    """Devolve (saída abaixo do mínimo, saída acima do máximo).

    Pelo formato do gabarito, uma única chave (fora_do_intervalo, fora_do_tamanho) vale para
    os dois lados. Se houver as chaves `abaixo` e `acima`, cada lado usa a sua própria saída.
    """
    #procura a saída "geral" de fora: é a chave que não é ausente, abaixo nem acima.
    fora = next(
        (saida for chave, saida in saidas.items() if chave not in ("ausente", "abaixo", "acima")),
        None,
    )
    #se tiver abaixo ou acima, usa essa. senão, cai na saída geral.
    return saidas.get("abaixo", fora), saidas.get("acima", fora)


def trocar(valores, nome, novo):
    #copia o dicionário pra não mexer no nominal original.
    copia = dict(valores)
    #troca o valor só dessa variável.
    copia[nome] = novo
    return copia


def descrever(v, quantidade):
    """Como o valor aparece na justificativa."""
    #conjunto: o valor já é um texto, então mostra como está.
    if v["tipo"] == CONJUNTO:
        return quantidade
    #texto: mostra em caracteres, com singular ou plural.
    if v["tipo"] == TEXTO:
        n = int(quantidade)
        return f"{n} caractere" if n == 1 else f"{n} caracteres"
    #faixa: número com vírgula decimal, sem zeros sobrando no fim.
    texto = f"{float(quantidade):.10f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def para_entrada(v, quantidade):
    """Transforma o valor interno no valor que vai na entrada do caso de teste."""
    #ausência (None) e conjunto já são o valor final, então devolve como está.
    if quantidade is None or v["tipo"] == CONJUNTO:
        return quantidade
    #texto: vira uma sequência de "a" com o comprimento pedido.
    if v["tipo"] == TEXTO:
        return "a" * int(quantidade)
    #faixa: vira float, que é o que o gabarito usa.
    return float(quantidade)


def complemento(nominal):
    """Lembra que as outras variáveis estão no valor nominal (ADR-0002)."""
    #se só tem uma variável, não há outras pra mencionar.
    if len(nominal) <= 1:
        return ""
    return "As demais variáveis permanecem no valor nominal."

#4. caso é a única função que monta o dicionário final. Ela converte o valor interno para o que vai na entrada: texto vira "a" * n, número vira float.
def caso(tecnica, variaveis, valores, valida, justificativa, saida=None, da_variavel=None, posicao=None):
    #monta a entrada: pra cada variável, converte o valor interno pro valor de entrada.
    entrada = {v["nome"]: para_entrada(v, valores[v["nome"]]) for v in variaveis}
    return {
        "tecnica": tecnica,
        #qual variável este caso varia (None no caso válido comum).
        "variavel": da_variavel,
        #em que lado do limite o valor cai, só para o AVL (lo-, lo, hi, hi+).
        "posicao": posicao,
        "entrada": entrada,
        #classe e resultado: válido é aceito, inválido é rejeitado.
        "classe": "valida" if valida else "invalida",
        "resultado_esperado": "aceito" if valida else "rejeitado",
        #caso válido não tem saída. caso inválido aponta pra exceção dele.
        "saida_esperada": None if valida else saida,
        #tira espaços e quebras de linha sobrando da justificativa.
        "justificativa": justificativa.strip(),
    }


def marcar_redundancia(casos):
    """P8: casos com a mesma entrada são redundantes entre si."""
    #pra cada caso, procura os outros casos com a mesma entrada.
    for atual in casos:
        iguais = [
            outro["id"]
            for outro in casos
            if outro is not atual and outro["entrada"] == atual["entrada"]
        ]
        #se achou algum, guarda a lista de ids. se não, fica None.
        atual["redundante_com"] = iguais or None
