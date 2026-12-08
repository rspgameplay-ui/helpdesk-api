from rest_framework.routers import DefaultRouter

from django.urls import path

from .views import CategoriaViewSet, ChamadoViewSet, ClienteViewSet, TecnicoViewSet, resumo

router = DefaultRouter()
router.register("chamados", ChamadoViewSet, basename="chamado")
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("clientes", ClienteViewSet, basename="cliente")
router.register("tecnicos", TecnicoViewSet, basename="tecnico")

urlpatterns = [
    path("chamados/resumo/", resumo, name="chamados-resumo"),
] + router.urls
