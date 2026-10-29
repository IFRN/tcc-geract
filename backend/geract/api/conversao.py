"""Conversão entre o caso de uso em dicionário (formato do gabarito) e os models do Django.

Gravar: o dicionário vira registros de CasoDeUso, RegraNegocio, Excecao, VariavelEntrada e
Condicao. Ler: os registros voltam a ser o dicionário.

Decisões de mapeamento:
- Saída por limite: cada condição de faixa ou de texto aponta para a exceção do seu lado
  (limite_inferior -> abaixo, limite_superior -> acima). Se as duas apontarem para a mesma
  exceção, o dicionário usa a chave única (fora_do_intervalo ou fora_do_tamanho).
- Conjunto: a exceção de "fora do conjunto" fica em cada condição de valor admitido, porque
  o modelo não tem campo próprio para ela. Todas as condições do conjunto carregam o mesmo.
"""

from decimal import Decimal

from django.db import transaction

from geract.api.models import Condicao, CasoDeUso, Excecao, RegraNegocio, VariavelEntrada
from geract.core.gerador import saidas_de_fora

CAMPOS_TEXTO = (
    "evento_disparador",
    "pre_condicao",
    "fluxos_alternativos",
    "pos_condicao_sucesso",
    "pos_condicao_falha",
)


@transaction.atomic
def criar_caso(dados):
    caso = CasoDeUso(
        codigo=dados["codigo"],
        nome=dados["nome"],
        ator_principal=dados["ator_principal"],
        fluxo_normal=dados["fluxo_normal"],
        **{campo: dados.get(campo) or "" for campo in CAMPOS_TEXTO},
    )
    caso.save()

    regras = {}
    for ordem, regra in enumerate(dados.get("regras_negocio", []), start=1):
        regras[regra["codigo"]] = RegraNegocio.objects.create(
            caso_de_uso=caso,
            codigo=regra["codigo"],
            descricao=regra["descricao"],
            ordem=ordem,
        )

    excecoes = {}
    for ordem, excecao in enumerate(dados.get("excecoes", []), start=1):
        excecoes[excecao["codigo"]] = Excecao.objects.create(
            caso_de_uso=caso,
            codigo=excecao["codigo"],
            descricao=excecao["descricao"],
            regra_origem=regras.get(excecao.get("origem")),
            ordem=ordem,
        )

    for ordem, v in enumerate(dados.get("variaveis_entrada", []), start=1):
        _criar_variavel(caso, v, ordem, regras, excecoes)

    return caso


@transaction.atomic
def substituir_caso(caso, dados):
    # Remover e gravar de novo é mais simples que comparar campo a campo, e o caso de uso
    # inteiro é pequeno. O código não muda, então a URL continua válida.
    caso.delete()
    return criar_caso(dados)


def para_dicionario(caso):
    return {
        "codigo": caso.codigo,
        "nome": caso.nome,
        "ator_principal": caso.ator_principal,
        "fluxo_normal": caso.fluxo_normal,
        **{campo: getattr(caso, campo) for campo in CAMPOS_TEXTO},
        "regras_negocio": [
            {"codigo": r.codigo, "descricao": r.descricao}
            for r in caso.regras_negocio.all()
        ],
        "excecoes": [
            {
                "codigo": e.codigo,
                "descricao": e.descricao,
                "origem": e.regra_origem.codigo if e.regra_origem else None,
            }
            for e in caso.excecoes.all()
        ],
        "variaveis_entrada": [_variavel_para_dicionario(v) for v in caso.variaveis.all()],
    }


def _criar_variavel(caso, v, ordem, regras, excecoes):
    obrigatoria = bool(v.get("obrigatoria"))
    saidas = v.get("saida_esperada") or {}
    ausencia = excecoes[saidas["ausente"]] if obrigatoria else None

    incremento = None
    if v["tipo"] == "faixa_numerica":
        valor_incremento = (v.get("condicoes") or {}).get("incremento")
        incremento = Decimal(str(valor_incremento)) if valor_incremento is not None else Decimal(1)

    variavel = VariavelEntrada.objects.create(
        caso_de_uso=caso,
        nome=v["nome"],
        tipo=v["tipo"],
        obrigatoria=obrigatoria,
        incremento=incremento,
        saida_ausencia=ausencia,
        regra_origem=regras.get(v.get("origem")),
        ordem=ordem,
    )
    _criar_condicoes(variavel, v, excecoes)


def _criar_condicoes(variavel, v, excecoes):
    condicoes = v.get("condicoes") or {}
    saidas = v.get("saida_esperada") or {}

    if v["tipo"] == "conjunto_de_valores":
        saida = excecoes.get(saidas.get("fora_do_conjunto"))
        for ordem, valor in enumerate(condicoes.get("valores_admitidos", []), start=1):
            Condicao.objects.create(
                variavel=variavel,
                tipo="valor_admitido",
                valor_texto=valor,
                saida_esperada=saida,
                ordem=ordem,
            )
        return

    if v["tipo"] == "faixa_numerica":
        tipo_inferior, tipo_superior = "limite_inferior", "limite_superior"
    else:
        tipo_inferior, tipo_superior = "tamanho_minimo", "tamanho_maximo"

    saida_abaixo, saida_acima = saidas_de_fora(saidas)
    lados = [
        (tipo_inferior, condicoes.get(tipo_inferior), saida_abaixo),
        (tipo_superior, condicoes.get(tipo_superior), saida_acima),
    ]
    ordem = 1
    for tipo, valor, codigo in lados:
        # Rascunho pode ter um limite ainda em branco. Sem valor, a condição não é gravada.
        if valor is None:
            continue
        Condicao.objects.create(
            variavel=variavel,
            tipo=tipo,
            valor_numerico=Decimal(str(valor)),
            saida_esperada=excecoes.get(codigo),
            ordem=ordem,
        )
        ordem += 1


def _variavel_para_dicionario(v):
    condicoes = list(v.condicoes.all())
    saidas = {}
    dados = {}

    if v.tipo == "conjunto_de_valores":
        dados["valores_admitidos"] = [c.valor_texto for c in condicoes]
        if condicoes and condicoes[0].saida_esperada:
            saidas["fora_do_conjunto"] = condicoes[0].saida_esperada.codigo
    else:
        por_tipo = {c.tipo: c for c in condicoes}
        if v.tipo == "faixa_numerica":
            tipo_inferior, tipo_superior = "limite_inferior", "limite_superior"
            dados["incremento"] = _numero(v.incremento, inteiro=False)
            chave_fora = "fora_do_intervalo"
            inteiro = False
        else:
            tipo_inferior, tipo_superior = "tamanho_minimo", "tamanho_maximo"
            chave_fora = "fora_do_tamanho"
            inteiro = True

        # Um limite que ainda não foi gravado (rascunho) volta como None.
        inferior = por_tipo.get(tipo_inferior)
        superior = por_tipo.get(tipo_superior)
        dados[tipo_inferior] = _numero(inferior.valor_numerico, inteiro) if inferior else None
        dados[tipo_superior] = _numero(superior.valor_numerico, inteiro) if superior else None

        codigo_abaixo = inferior.saida_esperada.codigo if inferior and inferior.saida_esperada else None
        codigo_acima = superior.saida_esperada.codigo if superior and superior.saida_esperada else None
        if codigo_abaixo == codigo_acima:
            if codigo_abaixo:
                saidas[chave_fora] = codigo_abaixo
        else:
            if codigo_abaixo:
                saidas["abaixo"] = codigo_abaixo
            if codigo_acima:
                saidas["acima"] = codigo_acima

    if v.obrigatoria and v.saida_ausencia:
        saidas["ausente"] = v.saida_ausencia.codigo

    return {
        "nome": v.nome,
        "tipo": v.tipo,
        "obrigatoria": v.obrigatoria,
        "origem": v.regra_origem.codigo if v.regra_origem else None,
        "condicoes": dados,
        "saida_esperada": saidas,
    }


def _numero(valor, inteiro):
    if valor is None:
        return None
    return int(valor) if inteiro else float(valor)
