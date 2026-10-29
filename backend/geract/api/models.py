from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q


class CasoDeUso(models.Model):
    codigo = models.CharField(max_length=255, unique=True)
    nome = models.CharField(max_length=255)
    ator_principal = models.CharField(max_length=255)
    fluxo_normal = models.TextField()
    evento_disparador = models.TextField(blank=True)
    pre_condicao = models.TextField(blank=True)
    fluxos_alternativos = models.TextField(blank=True)
    pos_condicao_sucesso = models.TextField(blank=True)
    pos_condicao_falha = models.TextField(blank=True)

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

    def delete(self, *args, **kwargs):
        # Variáveis e condições referenciam exceções com PROTECT. Remover essas
        # referências antes evita que o Django bloqueie a exclusão da própria exceção.
        with transaction.atomic():
            Condicao.objects.filter(variavel__caso_de_uso=self).delete()
            self.variaveis.all().delete()
            return super().delete(*args, **kwargs)


class RegraNegocio(models.Model):
    caso_de_uso = models.ForeignKey(
        CasoDeUso, on_delete=models.CASCADE, related_name="regras_negocio"
    )
    codigo = models.CharField(max_length=255)
    descricao = models.TextField()
    ordem = models.IntegerField()

    class Meta:
        ordering = ["ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["caso_de_uso", "codigo"],
                name="regra_codigo_unico_no_caso_de_uso",
            ),
        ]

    def __str__(self):
        return self.codigo


class Excecao(models.Model):
    caso_de_uso = models.ForeignKey(
        CasoDeUso, on_delete=models.CASCADE, related_name="excecoes"
    )
    codigo = models.CharField(max_length=255)
    descricao = models.TextField()
    regra_origem = models.ForeignKey(
        RegraNegocio,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="excecoes",
    )
    ordem = models.IntegerField()

    class Meta:
        ordering = ["ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["caso_de_uso", "codigo"],
                name="excecao_codigo_unico_no_caso_de_uso",
            ),
        ]

    def __str__(self):
        return self.codigo

    def clean(self):
        super().clean()
        if self.regra_origem_id and self.regra_origem.caso_de_uso_id != self.caso_de_uso_id:
            raise ValidationError(
                {"regra_origem": "A regra de negócio deve pertencer ao mesmo caso de uso."}
            )


class VariavelEntrada(models.Model):
    class Tipo(models.TextChoices):
        FAIXA_NUMERICA = "faixa_numerica", "Faixa numérica"
        CONJUNTO_DE_VALORES = "conjunto_de_valores", "Conjunto de valores"
        TEXTO_COM_TAMANHO = "texto_com_tamanho", "Texto com tamanho"

    caso_de_uso = models.ForeignKey(
        CasoDeUso, on_delete=models.CASCADE, related_name="variaveis"
    )
    nome = models.CharField(max_length=255)
    tipo = models.CharField(max_length=32, choices=Tipo.choices)
    obrigatoria = models.BooleanField(default=False)
    incremento = models.DecimalField(
        max_digits=18, decimal_places=6, null=True, blank=True
    )
    saida_ausencia = models.ForeignKey(
        Excecao,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    regra_origem = models.ForeignKey(
        RegraNegocio,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="variaveis",
    )
    ordem = models.IntegerField()

    class Meta:
        ordering = ["ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["caso_de_uso", "nome"],
                name="variavel_nome_unico_no_caso_de_uso",
            ),
            models.CheckConstraint(
                condition=Q(tipo="faixa_numerica", incremento__isnull=False)
                | Q(~Q(tipo="faixa_numerica"), incremento__isnull=True),
                name="variavel_incremento_so_em_faixa_numerica",
            ),
            models.CheckConstraint(
                condition=Q(obrigatoria=True, saida_ausencia__isnull=False)
                | Q(obrigatoria=False, saida_ausencia__isnull=True),
                name="variavel_obrigatoria_sse_saida_ausencia",
            ),
        ]

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        if self.tipo == self.Tipo.FAIXA_NUMERICA and self.incremento is None:
            self.incremento = 1
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if self.saida_ausencia_id and self.saida_ausencia.caso_de_uso_id != self.caso_de_uso_id:
            raise ValidationError(
                {"saida_ausencia": "A exceção deve pertencer ao mesmo caso de uso."}
            )
        if self.regra_origem_id and self.regra_origem.caso_de_uso_id != self.caso_de_uso_id:
            raise ValidationError(
                {"regra_origem": "A regra de negócio deve pertencer ao mesmo caso de uso."}
            )


class Condicao(models.Model):
    class Tipo(models.TextChoices):
        LIMITE_INFERIOR = "limite_inferior", "Limite inferior"
        LIMITE_SUPERIOR = "limite_superior", "Limite superior"
        TAMANHO_MINIMO = "tamanho_minimo", "Tamanho mínimo"
        TAMANHO_MAXIMO = "tamanho_maximo", "Tamanho máximo"
        VALOR_ADMITIDO = "valor_admitido", "Valor admitido"

    variavel = models.ForeignKey(
        VariavelEntrada, on_delete=models.CASCADE, related_name="condicoes"
    )
    tipo = models.CharField(max_length=32, choices=Tipo.choices)
    valor_numerico = models.DecimalField(
        max_digits=18, decimal_places=6, null=True, blank=True
    )
    valor_texto = models.CharField(max_length=255, null=True, blank=True)
    saida_esperada = models.ForeignKey(
        Excecao,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="condicoes",
    )
    ordem = models.IntegerField()

    class Meta:
        ordering = ["ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["variavel", "tipo"],
                condition=Q(
                    tipo__in=[
                        "limite_inferior",
                        "limite_superior",
                        "tamanho_minimo",
                        "tamanho_maximo",
                    ]
                ),
                name="condicao_tipo_unico_por_variavel",
            ),
            models.CheckConstraint(
                condition=Q(
                    tipo__in=[
                        "limite_inferior",
                        "limite_superior",
                        "tamanho_minimo",
                        "tamanho_maximo",
                    ],
                    valor_numerico__isnull=False,
                    valor_texto__isnull=True,
                )
                | Q(
                    tipo="valor_admitido",
                    valor_texto__isnull=False,
                    valor_numerico__isnull=True,
                ),
                name="condicao_exatamente_um_valor",
            ),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} de {self.variavel}"

    def clean(self):
        super().clean()
        if self.saida_esperada_id and self.saida_esperada.caso_de_uso_id != self.variavel.caso_de_uso_id:
            raise ValidationError(
                {"saida_esperada": "A exceção deve pertencer ao mesmo caso de uso da variável."}
            )
        tipo_variavel = self.variavel.tipo
        if tipo_variavel == VariavelEntrada.Tipo.FAIXA_NUMERICA:
            permitidos = {Condicao.Tipo.LIMITE_INFERIOR, Condicao.Tipo.LIMITE_SUPERIOR}
        elif tipo_variavel == VariavelEntrada.Tipo.TEXTO_COM_TAMANHO:
            permitidos = {Condicao.Tipo.TAMANHO_MINIMO, Condicao.Tipo.TAMANHO_MAXIMO}
        else:
            permitidos = {Condicao.Tipo.VALOR_ADMITIDO}
        if self.tipo not in permitidos:
            raise ValidationError(
                {"tipo": "Tipo de condição incompatível com o tipo da variável."}
            )
