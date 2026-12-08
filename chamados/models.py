
from django.db import models


class Categoria(models.Model):
    nome = models.CharField(
        max_length=60,
        unique=True,
        verbose_name="Nome",
        help_text="Nome da categoria (ex.: Rede, Hardware, Software).",
    )
    descricao = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Descrição",
        help_text="Quando usar esta categoria.",
    )
    sla_horas = models.PositiveIntegerField(
        default=24,
        verbose_name="SLA (horas)",
        help_text="Prazo máximo, em horas, para resolver chamados da categoria.",
    )
    ativa = models.BooleanField(
        default=True,
        verbose_name="Ativa",
        help_text="Categorias inativas não devem receber novos chamados.",
    )

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Cliente(models.Model):
    nome = models.CharField(max_length=100, verbose_name="Nome")
    email = models.EmailField(
        unique=True,
        verbose_name="E-mail",
        help_text="E-mail de contato. Não pode repetir.",
    )
    telefone = models.CharField(max_length=20, blank=True, verbose_name="Telefone")
    empresa = models.CharField(max_length=100, blank=True, verbose_name="Empresa")
    cadastrado_em = models.DateField(auto_now_add=True, verbose_name="Cadastrado em")

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Tecnico(models.Model):
    nome = models.CharField(max_length=100, verbose_name="Nome")
    email = models.EmailField(
        unique=True,
        verbose_name="E-mail",
        help_text="E-mail do técnico. Não pode repetir.",
    )
    especialidade = models.CharField(
        max_length=60,
        verbose_name="Especialidade",
        help_text="Área de atuação (ex.: Redes, Suporte N1).",
    )
    admissao = models.DateField(
        verbose_name="Data de admissão",
        help_text="Quando o técnico entrou na equipe.",
    )
    ativo = models.BooleanField(default=True, verbose_name="Ativo")

    class Meta:
        ordering = ["nome"]
        verbose_name = "técnico"
        verbose_name_plural = "técnicos"

    def __str__(self):
        return self.nome


class Chamado(models.Model):
    PRIORIDADES = [
        ("baixa", "Baixa"),
        ("media", "Média"),
        ("alta", "Alta"),
        ("critica", "Crítica"),
    ]

    STATUS = [
        ("aberto", "Aberto"),
        ("em_atendimento", "Em atendimento"),
        ("resolvido", "Resolvido"),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="chamados",
        verbose_name="Cliente",
        help_text="Quem abriu o chamado.",
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="chamados",
        verbose_name="Categoria",
        help_text="Tipo do problema relatado.",
    )

    titulo = models.CharField(
        max_length=100,
        verbose_name="Título",
        help_text="Título resumido do problema."
    )

    descricao = models.TextField(
        verbose_name="Descrição",
        help_text="Detalhes do problema relatado pelo solicitante."
    )

    prioridade = models.CharField(
        max_length=10,
        choices=PRIORIDADES,
        default="media",
        verbose_name="Prioridade",
        help_text="Nível de prioridade do chamado."
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="aberto",
        verbose_name="Status",
        help_text="Situação atual do chamado."
    )

    tempo_estimado_horas = models.PositiveIntegerField(
        default=1,
        verbose_name="Tempo estimado (horas)",
        help_text="Tempo estimado para resolver o chamado, em horas."
    )

    aberto_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Aberto em",
        help_text="Data e hora de abertura do chamado."
    )

    tecnico = models.ForeignKey(
        Tecnico,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chamados",
        verbose_name="Técnico responsável",
        help_text="Técnico que está atendendo o chamado.",
    )

    class Meta:
        ordering = ["-aberto_em"]

    def __str__(self):
        return f"#{self.pk} {self.titulo}"
