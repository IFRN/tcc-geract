from decimal import Decimal
from pathlib import Path

import yaml
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from rest_framework.test import APIClient

from geract.api.models import CasoDeUso, Condicao, Excecao, RegraNegocio, VariavelEntrada
from geract.core.gerador import gerar_casos

GABARITO = Path(__file__).resolve().parents[3] / "gabarito"


def criar_caso(codigo="CDU-01"):
    return CasoDeUso.objects.create(
        codigo=codigo,
        nome="Cadastrar",
        ator_principal="Estudante",
        fluxo_normal="Fluxo normal",
    )


class RestricoesDeVariavelEntradaTest(TestCase):
    def setUp(self):
        self.caso = criar_caso()

    def test_incremento_padrao_em_faixa_numerica(self):
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )
        self.assertEqual(variavel.incremento, Decimal("1"))

    def test_incremento_nulo_em_outros_tipos(self):
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="nome",
            tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
            ordem=1,
        )
        self.assertIsNone(variavel.incremento)

    def test_incremento_preenchido_fora_de_faixa_numerica_falha(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            VariavelEntrada.objects.create(
                caso_de_uso=self.caso,
                nome="nome",
                tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
                incremento=Decimal("1"),
                ordem=1,
            )

    def test_obrigatoria_exige_saida_ausencia(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            VariavelEntrada.objects.create(
                caso_de_uso=self.caso,
                nome="nome",
                tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
                obrigatoria=True,
                ordem=1,
            )

    def test_nome_unico_no_caso_de_uso(self):
        VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            VariavelEntrada.objects.create(
                caso_de_uso=self.caso,
                nome="idade",
                tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
                ordem=2,
            )


class RestricoesDeCondicaoTest(TestCase):
    def setUp(self):
        self.caso = criar_caso()
        self.variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )

    def test_limite_unico_por_tipo_e_variavel(self):
        Condicao.objects.create(
            variavel=self.variavel,
            tipo=Condicao.Tipo.LIMITE_INFERIOR,
            valor_numerico=Decimal("18"),
            ordem=1,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Condicao.objects.create(
                variavel=self.variavel,
                tipo=Condicao.Tipo.LIMITE_INFERIOR,
                valor_numerico=Decimal("20"),
                ordem=2,
            )

    def test_valores_admitidos_sao_ilimitados(self):
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="cor",
            tipo=VariavelEntrada.Tipo.CONJUNTO_DE_VALORES,
            ordem=2,
        )
        for ordem, valor in enumerate(["azul", "verde", "vermelho"], start=1):
            Condicao.objects.create(
                variavel=variavel,
                tipo=Condicao.Tipo.VALOR_ADMITIDO,
                valor_texto=valor,
                ordem=ordem,
            )
        self.assertEqual(variavel.condicoes.count(), 3)

    def test_exatamente_um_campo_de_valor(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Condicao.objects.create(
                variavel=self.variavel,
                tipo=Condicao.Tipo.LIMITE_SUPERIOR,
                valor_numerico=Decimal("65"),
                valor_texto="65",
                ordem=1,
            )


class ExclusaoTest(TestCase):
    def test_excluir_caso_remove_toda_a_arvore(self):
        caso = criar_caso()
        regra = RegraNegocio.objects.create(
            caso_de_uso=caso, codigo="RN01", descricao="Idade mínima", ordem=1
        )
        excecao = Excecao.objects.create(
            caso_de_uso=caso,
            codigo="E01",
            descricao="Idade abaixo do mínimo",
            regra_origem=regra,
            ordem=1,
        )
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            obrigatoria=True,
            saida_ausencia=excecao,
            regra_origem=regra,
            ordem=1,
        )
        Condicao.objects.create(
            variavel=variavel,
            tipo=Condicao.Tipo.LIMITE_INFERIOR,
            valor_numerico=Decimal("18"),
            saida_esperada=excecao,
            ordem=1,
        )

        caso.delete()

        self.assertFalse(Excecao.objects.exists())
        self.assertFalse(VariavelEntrada.objects.exists())
        self.assertFalse(Condicao.objects.exists())
        self.assertFalse(RegraNegocio.objects.exists())

    def test_excecao_referenciada_por_condicao_nao_e_excluida_isolada(self):
        caso = criar_caso()
        excecao = Excecao.objects.create(
            caso_de_uso=caso, codigo="E01", descricao="Fora da faixa", ordem=1
        )
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )
        Condicao.objects.create(
            variavel=variavel,
            tipo=Condicao.Tipo.LIMITE_INFERIOR,
            valor_numerico=Decimal("18"),
            saida_esperada=excecao,
            ordem=1,
        )

        with self.assertRaises(ProtectedError):
            excecao.delete()


class UnicidadeDeCodigoTest(TestCase):
    def test_codigo_do_caso_de_uso_unico_na_plataforma(self):
        criar_caso("CDU-01")
        with self.assertRaises(IntegrityError), transaction.atomic():
            criar_caso("CDU-01")

    def test_codigo_de_regra_pode_repetir_entre_casos(self):
        RegraNegocio.objects.create(
            caso_de_uso=criar_caso("CDU-01"), codigo="RN01", descricao="A", ordem=1
        )
        RegraNegocio.objects.create(
            caso_de_uso=criar_caso("CDU-02"), codigo="RN01", descricao="B", ordem=1
        )
        self.assertEqual(RegraNegocio.objects.filter(codigo="RN01").count(), 2)

    def test_codigo_de_excecao_repetido_no_mesmo_caso_falha(self):
        caso = criar_caso()
        Excecao.objects.create(caso_de_uso=caso, codigo="E01", descricao="A", ordem=1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Excecao.objects.create(caso_de_uso=caso, codigo="E01", descricao="B", ordem=2)


class ValidacaoDeAplicacaoTest(TestCase):
    """Restrições 1, 5 e 6: cruzam tabelas, então ficam em clean(), não no banco."""

    def setUp(self):
        self.caso1 = criar_caso("CDU-01")
        self.caso2 = criar_caso("CDU-02")
        self.regra2 = RegraNegocio.objects.create(
            caso_de_uso=self.caso2, codigo="RN01", descricao="A", ordem=1
        )
        self.excecao2 = Excecao.objects.create(
            caso_de_uso=self.caso2, codigo="E01", descricao="A", ordem=1
        )
        self.variavel1 = VariavelEntrada.objects.create(
            caso_de_uso=self.caso1,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )

    def test_excecao_com_regra_de_outro_caso_e_rejeitada(self):
        excecao = Excecao(
            caso_de_uso=self.caso1, codigo="E01", descricao="A", regra_origem=self.regra2, ordem=1
        )
        with self.assertRaises(ValidationError):
            excecao.clean()

    def test_variavel_com_saida_de_outro_caso_e_rejeitada(self):
        variavel = VariavelEntrada(
            caso_de_uso=self.caso1,
            nome="nome",
            tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
            obrigatoria=True,
            saida_ausencia=self.excecao2,
            ordem=2,
        )
        with self.assertRaises(ValidationError):
            variavel.clean()

    def test_variavel_com_regra_de_outro_caso_e_rejeitada(self):
        self.variavel1.regra_origem = self.regra2
        with self.assertRaises(ValidationError):
            self.variavel1.clean()

    def test_condicao_com_saida_de_outro_caso_e_rejeitada(self):
        condicao = Condicao(
            variavel=self.variavel1,
            tipo=Condicao.Tipo.LIMITE_INFERIOR,
            valor_numerico=Decimal("18"),
            saida_esperada=self.excecao2,
            ordem=1,
        )
        with self.assertRaises(ValidationError):
            condicao.clean()

    def test_tipo_de_condicao_incompativel_com_a_variavel_e_rejeitado(self):
        condicao = Condicao(
            variavel=self.variavel1,
            tipo=Condicao.Tipo.TAMANHO_MINIMO,
            valor_numerico=Decimal("5"),
            ordem=1,
        )
        with self.assertRaises(ValidationError):
            condicao.clean()

    def test_tipo_de_condicao_compativel_passa_na_validacao(self):
        condicao = Condicao(
            variavel=self.variavel1,
            tipo=Condicao.Tipo.LIMITE_INFERIOR,
            valor_numerico=Decimal("18"),
            ordem=1,
        )
        condicao.clean()


class RestricoesCompletasDeValorTest(TestCase):
    """Complementa a restrição 2 nos dois sentidos e a restrição 7 no sentido inverso."""

    def setUp(self):
        self.caso = criar_caso()
        self.variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            ordem=1,
        )

    def test_limite_sem_valor_numerico_falha(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Condicao.objects.create(
                variavel=self.variavel,
                tipo=Condicao.Tipo.LIMITE_INFERIOR,
                ordem=1,
            )

    def test_valor_admitido_com_valor_numerico_falha(self):
        conjunto = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="cor",
            tipo=VariavelEntrada.Tipo.CONJUNTO_DE_VALORES,
            ordem=2,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Condicao.objects.create(
                variavel=conjunto,
                tipo=Condicao.Tipo.VALOR_ADMITIDO,
                valor_numerico=Decimal("1"),
                ordem=1,
            )

    def test_nao_obrigatoria_com_saida_de_ausencia_falha(self):
        excecao = Excecao.objects.create(
            caso_de_uso=self.caso, codigo="E01", descricao="Ausente", ordem=1
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            VariavelEntrada.objects.create(
                caso_de_uso=self.caso,
                nome="nome",
                tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
                obrigatoria=False,
                saida_ausencia=excecao,
                ordem=2,
            )


class ComportamentoDeReferenciasTest(TestCase):
    def setUp(self):
        self.caso = criar_caso()
        self.regra = RegraNegocio.objects.create(
            caso_de_uso=self.caso, codigo="RN01", descricao="A", ordem=1
        )

    def test_excluir_regra_zera_a_origem_da_excecao_e_da_variavel(self):
        excecao = Excecao.objects.create(
            caso_de_uso=self.caso, codigo="E01", descricao="A", regra_origem=self.regra, ordem=1
        )
        variavel = VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="idade",
            tipo=VariavelEntrada.Tipo.FAIXA_NUMERICA,
            regra_origem=self.regra,
            ordem=1,
        )

        self.regra.delete()

        excecao.refresh_from_db()
        variavel.refresh_from_db()
        self.assertIsNone(excecao.regra_origem)
        self.assertIsNone(variavel.regra_origem)

    def test_excecao_de_ausencia_referenciada_nao_e_excluida_isolada(self):
        excecao = Excecao.objects.create(
            caso_de_uso=self.caso, codigo="E01", descricao="Ausente", ordem=1
        )
        VariavelEntrada.objects.create(
            caso_de_uso=self.caso,
            nome="nome",
            tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
            obrigatoria=True,
            saida_ausencia=excecao,
            ordem=1,
        )
        with self.assertRaises(ProtectedError):
            excecao.delete()

    def test_listas_seguem_a_ordem_explicita(self):
        for nome, ordem in [("c", 3), ("a", 1), ("b", 2)]:
            VariavelEntrada.objects.create(
                caso_de_uso=self.caso,
                nome=nome,
                tipo=VariavelEntrada.Tipo.TEXTO_COM_TAMANHO,
                ordem=ordem,
            )
        self.assertEqual(
            [v.nome for v in self.caso.variaveis.all()],
            ["a", "b", "c"],
        )


def caso_do_gabarito(nome_arquivo):
    with (GABARITO / nome_arquivo).open(encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)["caso_de_uso"]


class ApiCasosDeUsoTest(TestCase):
    def setUp(self):
        self.cliente = APIClient()
        self.caso = caso_do_gabarito("c2-login.yaml")

    def test_cadastro_e_leitura_do_caso(self):
        resposta = self.cliente.post("/api/casos-de-uso/", self.caso, format="json")
        self.assertEqual(resposta.status_code, 201)

        leitura = self.cliente.get("/api/casos-de-uso/CDU-001/")
        self.assertEqual(leitura.status_code, 200)
        self.assertEqual(leitura.json()["nome"], "Realizar login")
        self.assertEqual(len(leitura.json()["variaveis_entrada"]), 2)

    def test_cadastro_recusa_campo_obrigatorio_ausente(self):
        sem_fluxo = dict(self.caso)
        del sem_fluxo["fluxo_normal"]
        resposta = self.cliente.post("/api/casos-de-uso/", sem_fluxo, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("fluxo_normal", resposta.json()["erros"][0])

    def test_cadastro_recusa_codigo_repetido(self):
        self.cliente.post("/api/casos-de-uso/", self.caso, format="json")
        resposta = self.cliente.post("/api/casos-de-uso/", self.caso, format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_rascunho_sem_variaveis_e_salvo_mas_nao_gera(self):
        rascunho = dict(self.caso, variaveis_entrada=[])
        self.assertEqual(self.cliente.post("/api/casos-de-uso/", rascunho, format="json").status_code, 201)
        resposta = self.cliente.get("/api/casos-de-uso/CDU-001/casos/")
        self.assertEqual(resposta.status_code, 422)

    def test_documento_em_markdown(self):
        self.cliente.post("/api/casos-de-uso/", self.caso, format="json")
        resposta = self.cliente.get("/api/casos-de-uso/CDU-001/documento/")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("text/markdown", resposta["Content-Type"])
        self.assertIn("| CT-001 |", resposta.content.decode("utf-8"))

    def test_exclusao_remove_o_caso(self):
        self.cliente.post("/api/casos-de-uso/", self.caso, format="json")
        self.assertEqual(self.cliente.delete("/api/casos-de-uso/CDU-001/").status_code, 204)
        self.assertEqual(self.cliente.get("/api/casos-de-uso/CDU-001/").status_code, 404)


class ApiIdaEVoltaTest(TestCase):
    """Gravar o caso pela API e gerar a partir do banco tem de dar o mesmo resultado que
    chamar o motor direto com o dicionário do gabarito."""

    def test_motor_pela_api_igual_ao_motor_direto(self):
        cliente = APIClient()
        for arquivo in sorted(GABARITO.glob("*.yaml")):
            with self.subTest(cenario=arquivo.name):
                caso = caso_do_gabarito(arquivo.name)
                resposta = cliente.post("/api/casos-de-uso/", caso, format="json")
                self.assertEqual(resposta.status_code, 201, resposta.content)

                pela_api = cliente.get(f"/api/casos-de-uso/{caso['codigo']}/casos/").json()["casos"]
                self.assertEqual(pela_api, gerar_casos(caso))


class FrontEApiRascunhoTest(TestCase):
    def setUp(self):
        self.cliente = APIClient()

    def test_pagina_do_front_e_servida_na_raiz(self):
        resposta = self.cliente.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("text/html", resposta["Content-Type"])
        self.assertIn("GeraCT", resposta.content.decode("utf-8"))

    def test_rascunho_com_limite_em_branco_e_salvo(self):
        caso = caso_do_gabarito("c1-idade.yaml")
        caso["variaveis_entrada"][0]["condicoes"]["limite_superior"] = None
        resposta = self.cliente.post("/api/casos-de-uso/", caso, format="json")
        self.assertEqual(resposta.status_code, 201, resposta.content)
        variavel = resposta.json()["variaveis_entrada"][0]
        self.assertEqual(variavel["condicoes"]["limite_superior"], None)
        self.assertEqual(variavel["condicoes"]["limite_inferior"], 12)

    def test_rascunho_sem_condicoes_nao_gera_mas_e_lido(self):
        caso = caso_do_gabarito("c1-idade.yaml")
        caso["variaveis_entrada"] = [{"nome": "idade", "tipo": "faixa_numerica", "obrigatoria": False,
                                      "origem": None, "condicoes": {}, "saida_esperada": {}}]
        self.assertEqual(self.cliente.post("/api/casos-de-uso/", caso, format="json").status_code, 201)
        self.assertEqual(self.cliente.get("/api/casos-de-uso/CDU-002/").status_code, 200)
        self.assertEqual(self.cliente.get("/api/casos-de-uso/CDU-002/casos/").status_code, 422)

    def test_casos_trazem_variavel_e_posicao(self):
        self.cliente.post("/api/casos-de-uso/", caso_do_gabarito("c2-login.yaml"), format="json")
        casos = self.cliente.get("/api/casos-de-uso/CDU-001/casos/").json()["casos"]
        self.assertIsNone(casos[0]["variavel"])
        avl = [c for c in casos if c["tecnica"] == "AVL"]
        self.assertEqual([c["posicao"] for c in avl[:4]], ["lo-", "lo", "hi", "hi+"])
        self.assertEqual(avl[0]["variavel"], "usuario")

    def test_renomear_cdu_troca_o_codigo(self):
        caso = caso_do_gabarito("c1-idade.yaml")
        self.cliente.post("/api/casos-de-uso/", caso, format="json")
        renomeado = dict(caso, codigo="CDU-999")
        resposta = self.cliente.post("/api/casos-de-uso/", renomeado, format="json")
        self.assertEqual(resposta.status_code, 201)
        self.cliente.delete("/api/casos-de-uso/CDU-002/")
        self.assertEqual(self.cliente.get("/api/casos-de-uso/CDU-999/").status_code, 200)


class DocumentoComEspecificacaoTest(TestCase):
    def test_documento_traz_fluxo_regras_excecoes_e_variaveis(self):
        cliente = APIClient()
        cliente.post("/api/casos-de-uso/", caso_do_gabarito("c2-login.yaml"), format="json")
        texto = cliente.get("/api/casos-de-uso/CDU-001/documento/").content.decode("utf-8")
        self.assertIn("### Fluxo normal", texto)
        self.assertIn("### Regras de negócio", texto)
        self.assertIn("### Exceções", texto)
        self.assertIn("### Variáveis de entrada", texto)
        self.assertIn("| usuario | Texto com tamanho | Sim | mínimo 5 caracteres; máximo 20 caracteres |", texto)
        self.assertIn("| ID | Técnica | Entrada |", texto)
