from django.db.models import Count
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Chamado
from .serializers import ChamadoSerializer


class ChamadoViewSet(viewsets.ModelViewSet):
    serializer_class = ChamadoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["titulo", "descricao", "solicitante"]
    ordering_fields = ["aberto_em", "prioridade", "status"]

    def get_queryset(self):
        qs = Chamado.objects.all()
        prioridade = self.request.query_params.get("prioridade")
        status_ = self.request.query_params.get("status")
        if prioridade:
            qs = qs.filter(prioridade=prioridade)
        if status_:
            qs = qs.filter(status=status_)
        return qs

    @action(detail=True, methods=["post"])
    def assumir(self, request, pk=None):
        chamado = self.get_object()
        tecnico = (request.data.get("tecnico") or "").strip()
        if not tecnico:
            return Response(
                {"tecnico": ["Este campo é obrigatório."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if chamado.status == "resolvido":
            return Response(
                {"detail": "Chamado já resolvido não pode ser assumido."},
                status=status.HTTP_409_CONFLICT,
            )
        chamado.tecnico = tecnico
        chamado.status = "em_atendimento"
        chamado.save()
        return Response(self.get_serializer(chamado).data)


@api_view(["GET"])
def resumo(request):
    """Rota auxiliar (function-based): totais de chamados por status e prioridade."""
    por_status = dict(
        Chamado.objects.values_list("status").annotate(t=Count("id")).order_by()
    )
    por_prioridade = dict(
        Chamado.objects.values_list("prioridade").annotate(t=Count("id")).order_by()
    )
    return Response(
        {
            "total": Chamado.objects.count(),
            "por_status": por_status,
            "por_prioridade": por_prioridade,
        }
    )
