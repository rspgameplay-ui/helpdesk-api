from rest_framework.routers import DefaultRouter

from django.urls import path

from .views import ChamadoViewSet, resumo

router = DefaultRouter()
router.register("chamados", ChamadoViewSet, basename="chamado")

urlpatterns = [
    path("chamados/resumo/", resumo, name="chamados-resumo"),
] + router.urls
