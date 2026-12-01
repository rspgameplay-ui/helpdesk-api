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

    solicitante = models.CharField(max_length=100)
    titulo = models.CharField(max_length=100)
    descricao = models.TextField()
    prioridade = models.CharField(max_length=10, choices=PRIORIDADES, default="media")
    status = models.CharField(max_length=20, choices=STATUS, default="aberto")
    tempo_estimado_horas = models.PositiveIntegerField(default=1)
    aberto_em = models.DateTimeField(auto_now_add=True)
    tecnico = models.CharField(max_length=100, blank=True, default="")

    class Meta:
        ordering = ["-aberto_em"]

    def __str__(self):
        return f"#{self.pk} {self.titulo}"
