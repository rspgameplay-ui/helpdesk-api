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
        self.assertEqual(len(r.json()["results"]), 1)
        r = self.client.get("/api/chamados/?status=aberto")
        self.assertEqual(len(r.json()["results"]), 2)

    def test_assumir(self):
        c = Chamado.objects.create(**BASE)
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": "Rui"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "em_atendimento")

    def test_assumir_resolvido_409(self):
        c = Chamado.objects.create(**BASE, status="resolvido")
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": "Rui"})
        self.assertEqual(r.status_code, 409)

    def test_crud_e_codigos(self):
        r = self.client.post("/api/chamados/", BASE)
        self.assertEqual(r.status_code, 201)
        i = r.json()["id"]
        self.assertEqual(self.client.get(f"/api/chamados/{i}/").status_code, 200)
        self.assertEqual(self.client.put(f"/api/chamados/{i}/", {**BASE, "prioridade": "alta"}).status_code, 200)
        self.assertEqual(self.client.patch(f"/api/chamados/{i}/", {"status": "resolvido"}).status_code, 200)
        self.assertEqual(self.client.post(f"/api/chamados/{i}/").status_code, 405)
        self.assertEqual(self.client.delete(f"/api/chamados/{i}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/chamados/{i}/").status_code, 404)

    def test_resumo(self):
        Chamado.objects.create(**BASE)
        r = self.client.get("/api/chamados/resumo/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 1)

    def test_assumir_sem_tecnico(self):
        c = Chamado.objects.create(**BASE)
        self.assertEqual(self.client.post(f"/api/chamados/{c.id}/assumir/").status_code, 400)

    def test_tempo_estimado_fora_do_limite(self):
        r = self.client.post("/api/chamados/", {**BASE, "tempo_estimado_horas": 500})
        self.assertEqual(r.status_code, 400)

    def test_put_incompleto_400_e_patch_parcial_200(self):
        c = Chamado.objects.create(**BASE)
        r = self.client.put(f"/api/chamados/{c.id}/", {"titulo": "Novo titulo"})
        self.assertEqual(r.status_code, 400)  # PUT exige todos os campos obrigatorios
        r = self.client.patch(f"/api/chamados/{c.id}/", {"titulo": "Novo titulo"})
        self.assertEqual(r.status_code, 200)  # PATCH aceita so o que mudou

    def test_assumir_id_inexistente_404(self):
        r = self.client.post("/api/chamados/9999/assumir/", {"tecnico": "Rui"})
        self.assertEqual(r.status_code, 404)

    def test_busca(self):
        Chamado.objects.create(**BASE)
        Chamado.objects.create(**{**BASE, "titulo": "Teclado quebrado"})
        r = self.client.get("/api/chamados/?search=teclado")
        self.assertEqual(len(r.json()["results"]), 1)

    def test_resumo_nao_aceita_post(self):
        r = self.client.post("/api/chamados/resumo/")
        self.assertEqual(r.status_code, 405)



    def test_titulo_limites(self):
        self.assertEqual(self.client.post("/api/chamados/", {**BASE, "titulo": "a" * 5}).status_code, 201)
        self.assertEqual(self.client.post("/api/chamados/", {**BASE, "titulo": "a" * 100}).status_code, 201)
        self.assertEqual(self.client.post("/api/chamados/", {**BASE, "titulo": "a" * 101}).status_code, 400)

    def test_titulo_com_espacos_nas_pontas(self):
        r = self.client.post("/api/chamados/", {**BASE, "titulo": "  abc  "})
        self.assertEqual(r.status_code, 400)  # strip() deixa so 3 caracteres

    def test_descricao_limite(self):
        self.assertEqual(self.client.post("/api/chamados/", {**BASE, "descricao": "a" * 9}).status_code, 400)
        self.assertEqual(self.client.post("/api/chamados/", {**BASE, "descricao": "a" * 10}).status_code, 201)

    def test_tempo_estimado_limites(self):
        for valor, esperado in [(0, 400), (1, 201), (240, 201), (241, 400)]:
            r = self.client.post("/api/chamados/", {**BASE, "tempo_estimado_horas": valor})
            self.assertEqual(r.status_code, esperado)

    def test_filtro_combinado(self):
        Chamado.objects.create(**BASE, prioridade="alta", status="aberto")
        Chamado.objects.create(**BASE, prioridade="alta", status="resolvido")
        Chamado.objects.create(**BASE, prioridade="baixa", status="aberto")
        r = self.client.get("/api/chamados/?prioridade=alta&status=aberto")
        self.assertEqual(len(r.json()["results"]), 1)

    def test_filtro_valor_inexistente_retorna_lista_vazia(self):
        Chamado.objects.create(**BASE)
        r = self.client.get("/api/chamados/?prioridade=urgentissima")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["results"], [])

    def test_ordenacao_por_status(self):
        Chamado.objects.create(**BASE, status="resolvido")
        Chamado.objects.create(**BASE, status="aberto")
        r = self.client.get("/api/chamados/?ordering=status")
        self.assertEqual(r.json()["results"][0]["status"], "aberto")