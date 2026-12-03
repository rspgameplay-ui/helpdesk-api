
from django.db import models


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

    solicitante = models.CharField(
        max_length=100,
        verbose_name="Solicitante",
        help_text="Nome da pessoa que abriu o chamado."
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

    tecnico = models.CharField(
        max_length=100,
        blank=True,
        default="",
        verbose_name="Técnico responsável",
        help_text="Nome do técnico responsável pelo atendimento."
    )

    class Meta:
        ordering = ["-aberto_em"]

    def __str__(self):
        return f"#{self.pk} {self.titulo}"
