from django.contrib import admin

from .models import Chamado


@admin.register(Chamado)
class ChamadoAdmin(admin.ModelAdmin):
    list_display = ("id", "titulo", "solicitante", "prioridade", "status", "tecnico", "aberto_em")
    list_filter = ("prioridade", "status")
    search_fields = ("titulo", "solicitante", "tecnico")
