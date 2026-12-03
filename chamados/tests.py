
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

    def test_representacao_do_chamado(self):
        chamado = Chamado.objects.create(**BASE)
        self.assertEqual(str(chamado), f"#{chamado.pk} Sem internet")

    def test_ordenacao_do_model(self):
        self.assertEqual(Chamado._meta.ordering, ["-aberto_em"])

    def test_metadados_dos_campos(self):
        campos = {
            "solicitante": "Solicitante",
            "titulo": "Título",
            "descricao": "Descrição",
            "prioridade": "Prioridade",
            "status": "Status",
            "tempo_estimado_horas": "Tempo estimado (horas)",
            "aberto_em": "Aberto em",
            "tecnico": "Técnico responsável",
        }

        for nome, esperado in campos.items():
            campo = Chamado._meta.get_field(nome)
            self.assertEqual(campo.verbose_name, esperado)
            self.assertTrue(campo.help_text)

    def test_opcoes_de_prioridade_e_status(self):
        prioridade = Chamado._meta.get_field("prioridade")
        status = Chamado._meta.get_field("status")

        self.assertEqual(prioridade.choices, Chamado.PRIORIDADES)
        self.assertEqual(status.choices, Chamado.STATUS)


class AssumirChamadoTests(APITestCase):
    def setUp(self):
        self.chamado = Chamado.objects.create(**BASE)
        self.url = f"/api/chamados/{self.chamado.pk}/assumir/"

    def test_assumir_persiste_tecnico_sem_espacos_e_preserva_demais_campos(self):
        antes = Chamado.objects.values().get(pk=self.chamado.pk)
        r = self.client.post(self.url, {"tecnico": "  Rui  "}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["tecnico"], "Rui")
        self.assertEqual(r.json()["status"], "em_atendimento")
        depois = Chamado.objects.values().get(pk=self.chamado.pk)
        self.assertEqual(depois, {**antes, "tecnico": "Rui", "status": "em_atendimento"})

    def test_sem_tecnico_retorna_400_sem_alterar_chamado(self):
        for dados in ({}, {"tecnico": ""}, {"tecnico": "   "}, {"tecnico": None}):
            with self.subTest(dados=dados):
                r = self.client.post(self.url, dados, format="json")
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.json(), {"tecnico": ["Este campo é obrigatório."]})
                self.chamado.refresh_from_db()
                self.assertEqual(self.chamado.status, "aberto")
                self.assertEqual(self.chamado.tecnico, "")

    def test_resolvido_retorna_409_e_preserva_tecnico_anterior(self):
        self.chamado.status = "resolvido"
        self.chamado.tecnico = "Ana"
        self.chamado.save()
        r = self.client.post(self.url, {"tecnico": "Rui"}, format="json")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {"detail": "Chamado já resolvido não pode ser assumido."})
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, "resolvido")
        self.assertEqual(self.chamado.tecnico, "Ana")

    def test_chamado_inexistente_retorna_404(self):
        self.chamado.delete()
        r = self.client.post(self.url, {"tecnico": "Rui"}, format="json")
        self.assertEqual(r.status_code, 404)

    def test_get_na_acao_retorna_405(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_tecnico_invalido_retorna_400_sem_alterar_chamado(self):
        for tecnico in (True, ["Rui"], {"nome": "Rui"}, "R" * 101):
            with self.subTest(tecnico=tecnico):
                r = self.client.post(self.url, {"tecnico": tecnico}, format="json")
                self.assertEqual(r.status_code, 400)
                self.assertIn("tecnico", r.json())
                self.chamado.refresh_from_db()
                self.assertEqual(self.chamado.status, "aberto")
                self.assertEqual(self.chamado.tecnico, "")

    def test_corpo_json_nao_objeto_retorna_400(self):
        r = self.client.post(self.url, ["Rui"], format="json")
        self.assertEqual(r.status_code, 400)
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, "aberto")
        self.assertEqual(self.chamado.tecnico, "")

    def test_tecnico_com_100_caracteres_e_aceito(self):
        tecnico = "R" * 100
        r = self.client.post(self.url, {"tecnico": tecnico}, format="json")
        self.assertEqual(r.status_code, 200)
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.tecnico, tecnico)
        self.assertEqual(self.chamado.status, "em_atendimento")


class ResumoChamadosTests(APITestCase):
    url = "/api/chamados/resumo/"

    def test_resumo_vazio(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"total": 0, "por_status": {}, "por_prioridade": {}})

    def test_resumo_agrupa_status_e_prioridades_sem_paginacao(self):
        Chamado.objects.bulk_create([
            Chamado(**BASE, status="aberto", prioridade="alta") for _ in range(11)
        ] + [
            Chamado(**BASE, status="em_atendimento", prioridade="media"),
            Chamado(**BASE, status="resolvido", prioridade="critica"),
            Chamado(**BASE, status="resolvido", prioridade="baixa"),
        ])
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {
            "total": 14,
            "por_status": {"aberto": 11, "em_atendimento": 1, "resolvido": 2},
            "por_prioridade": {"alta": 11, "media": 1, "critica": 1, "baixa": 1},
        })

    def test_resumo_reflete_acao_assumir(self):
        chamado = Chamado.objects.create(**BASE)
        r = self.client.post(
            f"/api/chamados/{chamado.pk}/assumir/", {"tecnico": "Rui"}, format="json",
        )
        self.assertEqual(r.status_code, 200)
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {
            "total": 1, "por_status": {"em_atendimento": 1}, "por_prioridade": {"media": 1},
        })

    def test_resumo_nao_aceita_post(self):
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 405)
