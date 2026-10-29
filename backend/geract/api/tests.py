from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from geract.api.models import CasoDeUso, Condicao, Excecao, RegraNegocio, VariavelEntrada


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
