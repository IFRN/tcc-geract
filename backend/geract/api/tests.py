from decimal import Decimal

from django.core.exceptions import ValidationError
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
