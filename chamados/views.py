from django.db.models import Count, Sum
from django.db.models.deletion import ProtectedError
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Categoria, Chamado, Cliente, Tecnico
from .serializers import (
    AssumirChamadoSerializer,
    CategoriaSerializer,
    ChamadoSerializer,
    ClienteSerializer,
    TecnicoSerializer,
)


class ProtegeExclusaoMixin:
    """Devolve 409 (e não 500) ao apagar um registro referenciado por outros."""

    nome_registro = "registro"

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as erro:
            total = len(erro.protected_objects)
            return Response(
                {
                    "detail": (
                        f"Não é possível apagar este {self.nome_registro}: "
                        f"ele está em uso por {total} chamado(s). "
                        "Remova ou reatribua os chamados antes."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )


class CategoriaViewSet(ProtegeExclusaoMixin, viewsets.ModelViewSet):
    serializer_class = CategoriaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "descricao"]
    ordering_fields = ["nome", "sla_horas"]
    nome_registro = "categoria"

    def get_queryset(self):
        return Categoria.objects.annotate(total_chamados=Count("chamados"))


class ClienteViewSet(ProtegeExclusaoMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "email", "empresa"]
    ordering_fields = ["nome", "cadastrado_em"]
    nome_registro = "cliente"


class TecnicoViewSet(viewsets.ModelViewSet):
    """Chamados atribuídos usam SET_NULL: apagar o técnico não bloqueia."""

    queryset = Tecnico.objects.all()
    serializer_class = TecnicoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "email", "especialidade"]
    ordering_fields = ["nome", "admissao"]


class ChamadoViewSet(viewsets.ModelViewSet):
    serializer_class = ChamadoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["titulo", "descricao", "cliente__nome"]
    ordering_fields = ["aberto_em", "prioridade", "status"]

    def get_queryset(self):
        qs = Chamado.objects.select_related("cliente", "categoria", "tecnico")
        params = self.request.query_params
        for campo in ("prioridade", "status", "categoria", "cliente", "tecnico"):
            valor = params.get(campo)
            if valor:
                qs = qs.filter(**{campo: valor})
        return qs

    def list(self, request, *args, **kwargs):
        # Filtro por id inválido (ex.: ?categoria=abc) vira 400 e não 500.
        for campo in ("categoria", "cliente", "tecnico"):
            valor = request.query_params.get(campo)
            if valor and not valor.isdigit():
                return Response(
                    {campo: ["Informe o id (número) do registro."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return super().list(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def assumir(self, request, pk=None):
        chamado = self.get_object()
        entrada = AssumirChamadoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        if chamado.status == "resolvido":
            return Response(
                {"detail": "Chamado já resolvido não pode ser assumido."},
                status=status.HTTP_409_CONFLICT,
            )
        chamado.tecnico = entrada.validated_data["tecnico"]
        chamado.status = "em_atendimento"
        chamado.save()
        return Response(self.get_serializer(chamado).data)


@api_view(["GET"])
def resumo(request):
    """Totais de chamados por status, prioridade e categoria."""
    por_status = dict(
        Chamado.objects.values_list("status").annotate(t=Count("id")).order_by()
    )
    por_prioridade = dict(
        Chamado.objects.values_list("prioridade").annotate(t=Count("id")).order_by()
    )
    por_categoria = [
        {
            "categoria": c.nome,
            "total": c.total,
            "horas_estimadas": c.horas or 0,
        }
        for c in Categoria.objects.annotate(
            total=Count("chamados"), horas=Sum("chamados__tempo_estimado_horas")
        ).filter(total__gt=0)
    ]
    return Response(
        {
            "total": Chamado.objects.count(),
            "por_status": por_status,
            "por_prioridade": por_prioridade,
            "por_categoria": por_categoria,
        }
    )
