from django.contrib import admin

from .models import Categoria, Chamado, Cliente, Tecnico


class ChamadoInline(admin.TabularInline):
    model = Chamado
    extra = 0
    fields = ("titulo", "prioridade", "status", "aberto_em")
    readonly_fields = ("aberto_em",)
    show_change_link = True


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "sla_horas", "ativa")
    list_filter = ("ativa",)
    search_fields = ("nome", "descricao")


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "email", "empresa", "cadastrado_em")
    list_filter = ("empresa", "cadastrado_em")
    search_fields = ("nome", "email", "empresa")
    inlines = [ChamadoInline]


@admin.register(Tecnico)
class TecnicoAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "email", "especialidade", "ativo", "admissao")
    list_filter = ("ativo", "especialidade")
    search_fields = ("nome", "email", "especialidade")
    inlines = [ChamadoInline]


@admin.register(Chamado)
class ChamadoAdmin(admin.ModelAdmin):
    list_display = ("id", "titulo", "cliente", "categoria", "prioridade", "status", "tecnico", "aberto_em")
    list_filter = ("prioridade", "status", "categoria", "tecnico")
    search_fields = ("titulo", "cliente__nome", "tecnico__nome")
