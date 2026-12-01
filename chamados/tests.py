from rest_framework.test import APITestCase

from .models import Chamado

BASE = {"solicitante": "Ana", "titulo": "Sem internet", "descricao": "A rede caiu no 3o andar"}


class ChamadoTests(APITestCase):
    def test_titulo_curto(self):
        r = self.client.post("/api/chamados/", {**BASE, "titulo": "abc"})
        self.assertEqual(r.status_code, 400)

    def test_descricao_curta(self):
        r = self.client.post("/api/chamados/", {**BASE, "descricao": "curta"})
        self.assertEqual(r.status_code, 400)

    def test_criar_e_filtrar(self):
        self.client.post("/api/chamados/", {**BASE, "prioridade": "alta"})
        self.client.post("/api/chamados/", {**BASE, "prioridade": "baixa"})
        r = self.client.get("/api/chamados/?prioridade=alta")
        self.assertEqual(len(r.json()), 1)
        r = self.client.get("/api/chamados/?status=aberto")
        self.assertEqual(len(r.json()), 2)

    def test_assumir(self):
        c = Chamado.objects.create(**BASE)
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": "Rui"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "em_atendimento")

    def test_assumir_resolvido_409(self):
        c = Chamado.objects.create(**BASE, status="resolvido")
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": "Rui"})
        self.assertEqual(r.status_code, 409)
