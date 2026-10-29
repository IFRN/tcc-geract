from pathlib import Path

from django.db import IntegrityError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from geract.api.conversao import criar_caso, para_dicionario, substituir_caso
from geract.api.documento import documento_markdown
from geract.api.models import CasoDeUso
from geract.core import validacao
from geract.core.gerador import gerar_casos, inaplicabilidades


@api_view(["GET", "POST"])
def casos_de_uso(request):
    if request.method == "GET":
        return Response([
            {"codigo": c.codigo, "nome": c.nome}
            for c in CasoDeUso.objects.order_by("codigo")
        ])

    dados = request.data
    erros = validacao.erros_de_cadastro(dados)
    if erros:
        return Response({"erros": erros}, status=400)

    try:
        caso = criar_caso(dados)
    except IntegrityError:
        return Response(
            {"erros": [f"Já existe um caso de uso com o código {dados['codigo']}."]},
            status=400,
        )
    return Response(para_dicionario(caso), status=201)


@api_view(["GET", "PUT", "DELETE"])
def caso_de_uso(request, codigo):
    caso = get_object_or_404(CasoDeUso, codigo=codigo)

    if request.method == "GET":
        return Response(para_dicionario(caso))

    if request.method == "DELETE":
        caso.delete()
        return Response(status=204)

    # O código da URL é o que vale, mesmo que o corpo traga outro.
    dados = dict(request.data, codigo=codigo)
    erros = validacao.erros_de_cadastro(dados)
    if erros:
        return Response({"erros": erros}, status=400)

    caso = substituir_caso(caso, dados)
    return Response(para_dicionario(caso))


@api_view(["GET"])
def casos_gerados(request, codigo):
    dados = para_dicionario(get_object_or_404(CasoDeUso, codigo=codigo))
    erros = validacao.erros_para_geracao(dados)
    if erros:
        return Response({"erros": erros}, status=422)

    return Response({
        "casos": gerar_casos(dados),
        "inaplicabilidades": inaplicabilidades(dados),
    })


@api_view(["GET"])
def documento(request, codigo):
    dados = para_dicionario(get_object_or_404(CasoDeUso, codigo=codigo))
    erros = validacao.erros_para_geracao(dados)
    if erros:
        return Response({"erros": erros}, status=422)

    texto = documento_markdown(dados, gerar_casos(dados), inaplicabilidades(dados))
    return HttpResponse(texto, content_type="text/markdown; charset=utf-8")


# O front é um HTML único, servido pelo próprio Django na mesma origem da API.
FRONTEND = Path(__file__).resolve().parents[3] / "frontend" / "index.html"


def interface(request):
    return HttpResponse(FRONTEND.read_text(encoding="utf-8"), content_type="text/html; charset=utf-8")
