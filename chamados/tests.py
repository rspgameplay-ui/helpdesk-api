from rest_framework.test import APITestCase

from .models import Categoria, Chamado, Cliente, Tecnico

CAMPOS = {"titulo": "Sem internet", "descricao": "A rede caiu no 3o andar"}


class BaseTestCase(APITestCase):
    """Cria um cliente, uma categoria e um técnico para cada teste."""

    def setUp(self):
        self.cliente = Cliente.objects.create(nome="Ana", email="ana@empresa.com")
        self.categoria = Categoria.objects.create(nome="Rede", sla_horas=4)
        self.tecnico = Tecnico.objects.create(
            nome="Rui", email="rui@helpdesk.com",
            especialidade="Redes", admissao="2024-03-01",
        )
        # Corpo de requisição (ids) e argumentos para o ORM (objetos).
        self.BASE = {**CAMPOS, "cliente": self.cliente.id, "categoria": self.categoria.id}
        self.MODELO = {**CAMPOS, "cliente": self.cliente, "categoria": self.categoria}

    def novo(self, **extra):
        return Chamado.objects.create(**self.MODELO, **extra)


class ChamadoTests(BaseTestCase):
    def test_titulo_curto(self):
        r = self.client.post("/api/chamados/", {**self.BASE, "titulo": "abc"})
        self.assertEqual(r.status_code, 400)

    def test_descricao_curta(self):
        r = self.client.post("/api/chamados/", {**self.BASE, "descricao": "curta"})
        self.assertEqual(r.status_code, 400)

    def test_criar_e_filtrar(self):
        self.client.post("/api/chamados/", {**self.BASE, "prioridade": "alta"})
        self.client.post("/api/chamados/", {**self.BASE, "prioridade": "baixa"})
        r = self.client.get("/api/chamados/?prioridade=alta")
        self.assertEqual(len(r.json()["results"]), 1)
        r = self.client.get("/api/chamados/?status=aberto")
        self.assertEqual(len(r.json()["results"]), 2)

    def test_assumir(self):
        c = self.novo()
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": self.tecnico.id})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "em_atendimento")
        self.assertEqual(r.json()["tecnico"], self.tecnico.id)
        self.assertEqual(r.json()["tecnico_nome"], "Rui")

    def test_assumir_resolvido_409(self):
        c = self.novo(status="resolvido")
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": self.tecnico.id})
        self.assertEqual(r.status_code, 409)

    def test_crud_e_codigos(self):
        r = self.client.post("/api/chamados/", self.BASE)
        self.assertEqual(r.status_code, 201)
        i = r.json()["id"]
        self.assertEqual(self.client.get(f"/api/chamados/{i}/").status_code, 200)
        self.assertEqual(self.client.put(f"/api/chamados/{i}/", {**self.BASE, "prioridade": "alta"}).status_code, 200)
        self.assertEqual(self.client.patch(f"/api/chamados/{i}/", {"status": "resolvido"}).status_code, 200)
        self.assertEqual(self.client.post(f"/api/chamados/{i}/").status_code, 405)
        self.assertEqual(self.client.delete(f"/api/chamados/{i}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/chamados/{i}/").status_code, 404)

    def test_resumo(self):
        self.novo()
        r = self.client.get("/api/chamados/resumo/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 1)

    def test_assumir_sem_tecnico(self):
        c = self.novo()
        self.assertEqual(self.client.post(f"/api/chamados/{c.id}/assumir/").status_code, 400)

    def test_representacao_do_chamado(self):
        chamado = self.novo()
        self.assertEqual(str(chamado), f"#{chamado.pk} Sem internet")

    def test_ordenacao_do_model(self):
        self.assertEqual(Chamado._meta.ordering, ["-aberto_em"])

    def test_metadados_dos_campos(self):
        campos = {
            "cliente": "Cliente",
            "categoria": "Categoria",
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


class ChaveEstrangeiraTests(BaseTestCase):
    def test_post_devolve_ids_e_nomes(self):
        r = self.client.post("/api/chamados/", self.BASE)
        self.assertEqual(r.status_code, 201)
        corpo = r.json()
        self.assertEqual(corpo["cliente"], self.cliente.id)
        self.assertEqual(corpo["cliente_nome"], "Ana")
        self.assertEqual(corpo["categoria"], self.categoria.id)
        self.assertEqual(corpo["categoria_nome"], "Rede")
        self.assertIsNone(corpo["tecnico"])

    def test_cliente_inexistente_retorna_400_com_mensagem(self):
        r = self.client.post("/api/chamados/", {**self.BASE, "cliente": 9999})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"cliente": ["Cliente com id 9999 não existe."]})

    def test_categoria_inexistente_retorna_400_com_mensagem(self):
        r = self.client.post("/api/chamados/", {**self.BASE, "categoria": 9999})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"categoria": ["Categoria com id 9999 não existe."]})

    def test_cliente_e_categoria_sao_obrigatorios(self):
        r = self.client.post("/api/chamados/", CAMPOS)
        self.assertEqual(r.status_code, 400)
        self.assertIn("cliente", r.json())
        self.assertIn("categoria", r.json())

    def test_id_nao_numerico_retorna_400(self):
        r = self.client.post("/api/chamados/", {**self.BASE, "categoria": "abc"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"categoria": ["Informe o id (número) do registro."]})

    def test_assumir_com_tecnico_inexistente_retorna_400(self):
        c = self.novo()
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": 9999})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"tecnico": ["Técnico com id 9999 não existe."]})

    def test_assumir_com_tecnico_inativo_retorna_400(self):
        self.tecnico.ativo = False
        self.tecnico.save()
        c = self.novo()
        r = self.client.post(f"/api/chamados/{c.id}/assumir/", {"tecnico": self.tecnico.id})
        self.assertEqual(r.status_code, 400)

    def test_filtro_por_categoria(self):
        outra = Categoria.objects.create(nome="Hardware")
        self.novo()
        self.novo()
        Chamado.objects.create(**{**self.MODELO, "categoria": outra})
        r = self.client.get(f"/api/chamados/?categoria={self.categoria.id}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()["results"]), 2)
        r = self.client.get(f"/api/chamados/?categoria={outra.id}")
        self.assertEqual(len(r.json()["results"]), 1)

    def test_filtro_por_cliente_e_tecnico(self):
        outro = Cliente.objects.create(nome="Bia", email="bia@empresa.com")
        self.novo(tecnico=self.tecnico)
        Chamado.objects.create(**{**self.MODELO, "cliente": outro})
        r = self.client.get(f"/api/chamados/?cliente={outro.id}")
        self.assertEqual(len(r.json()["results"]), 1)
        r = self.client.get(f"/api/chamados/?tecnico={self.tecnico.id}")
        self.assertEqual(len(r.json()["results"]), 1)

    def test_filtro_com_id_invalido_retorna_400(self):
        r = self.client.get("/api/chamados/?categoria=abc")
        self.assertEqual(r.status_code, 400)

    def test_busca_pelo_nome_do_cliente(self):
        self.novo()
        r = self.client.get("/api/chamados/?search=Ana")
        self.assertEqual(len(r.json()["results"]), 1)


class ProtecaoDeExclusaoTests(BaseTestCase):
    def test_apagar_categoria_em_uso_retorna_409(self):
        self.novo()
        r = self.client.delete(f"/api/categorias/{self.categoria.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertIn("em uso por 1 chamado", r.json()["detail"])
        self.assertTrue(Categoria.objects.filter(pk=self.categoria.pk).exists())

    def test_apagar_cliente_em_uso_retorna_409(self):
        self.novo()
        r = self.client.delete(f"/api/clientes/{self.cliente.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_apagar_sem_uso_retorna_204(self):
        self.assertEqual(self.client.delete(f"/api/categorias/{self.categoria.id}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/clientes/{self.cliente.id}/").status_code, 204)

    def test_apagar_tecnico_mantem_chamado_sem_tecnico(self):
        chamado = self.novo(tecnico=self.tecnico)
        self.assertEqual(self.client.delete(f"/api/tecnicos/{self.tecnico.id}/").status_code, 204)
        chamado.refresh_from_db()
        self.assertIsNone(chamado.tecnico)

    def test_apagar_chamado_nao_apaga_cliente(self):
        chamado = self.novo()
        self.client.delete(f"/api/chamados/{chamado.id}/")
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_registro_inexistente_retorna_404(self):
        self.assertEqual(self.client.delete("/api/categorias/9999/").status_code, 404)


class NovasEntidadesTests(BaseTestCase):
    def test_crud_categoria(self):
        r = self.client.post("/api/categorias/", {"nome": "Software", "sla_horas": 8})
        self.assertEqual(r.status_code, 201)
        i = r.json()["id"]
        self.assertEqual(self.client.patch(f"/api/categorias/{i}/", {"ativa": False}).status_code, 200)
        self.assertEqual(self.client.get(f"/api/categorias/{i}/").json()["ativa"], False)
        self.assertEqual(self.client.post(f"/api/categorias/{i}/").status_code, 405)

    def test_categoria_nome_unico(self):
        r = self.client.post("/api/categorias/", {"nome": "Rede"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("nome", r.json())

    def test_categoria_lista_total_de_chamados(self):
        self.novo()
        self.novo()
        r = self.client.get(f"/api/categorias/{self.categoria.id}/")
        self.assertEqual(r.json()["total_chamados"], 2)

    def test_crud_cliente(self):
        r = self.client.post("/api/clientes/", {"nome": "Caio", "email": "caio@empresa.com", "empresa": "ACME"})
        self.assertEqual(r.status_code, 201)
        i = r.json()["id"]
        self.assertIn("cadastrado_em", r.json())
        self.assertEqual(self.client.put(f"/api/clientes/{i}/", {"nome": "Caio S.", "email": "caio@empresa.com"}).status_code, 200)
        self.assertEqual(self.client.delete(f"/api/clientes/{i}/").status_code, 204)

    def test_cliente_email_unico_e_valido(self):
        r = self.client.post("/api/clientes/", {"nome": "Outra Ana", "email": "ana@empresa.com"})
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/clientes/", {"nome": "Sem arroba", "email": "invalido"})
        self.assertEqual(r.status_code, 400)

    def test_crud_tecnico(self):
        corpo = {"nome": "Marina", "email": "marina@helpdesk.com", "especialidade": "Suporte N1", "admissao": "2025-01-10"}
        r = self.client.post("/api/tecnicos/", corpo, format="json")
        self.assertEqual(r.status_code, 201)
        i = r.json()["id"]
        self.assertEqual(self.client.get(f"/api/tecnicos/{i}/").json()["ativo"], True)
        self.assertEqual(self.client.get("/api/tecnicos/?search=Suporte").json()["count"], 1)

    def test_tecnico_email_unico(self):
        corpo = {"nome": "Outro Rui", "email": "rui@helpdesk.com", "especialidade": "Redes", "admissao": "2025-01-10"}
        self.assertEqual(self.client.post("/api/tecnicos/", corpo).status_code, 400)

    def test_str_e_ordering_das_entidades(self):
        self.assertEqual(str(self.categoria), "Rede")
        self.assertEqual(str(self.cliente), "Ana")
        self.assertEqual(str(self.tecnico), "Rui")
        for modelo in (Categoria, Cliente, Tecnico):
            self.assertEqual(modelo._meta.ordering, ["nome"])

    def test_on_delete_e_related_name(self):
        from django.db.models import PROTECT, SET_NULL

        self.assertIs(Chamado._meta.get_field("cliente").remote_field.on_delete, PROTECT)
        self.assertIs(Chamado._meta.get_field("categoria").remote_field.on_delete, PROTECT)
        self.assertIs(Chamado._meta.get_field("tecnico").remote_field.on_delete, SET_NULL)
        self.novo(tecnico=self.tecnico)
        self.assertEqual(self.cliente.chamados.count(), 1)
        self.assertEqual(self.categoria.chamados.count(), 1)
        self.assertEqual(self.tecnico.chamados.count(), 1)


class AssumirChamadoTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.chamado = self.novo()
        self.url = f"/api/chamados/{self.chamado.pk}/assumir/"

    def test_assumir_persiste_tecnico_e_preserva_demais_campos(self):
        antes = Chamado.objects.values().get(pk=self.chamado.pk)
        r = self.client.post(self.url, {"tecnico": self.tecnico.id}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["tecnico"], self.tecnico.id)
        self.assertEqual(r.json()["status"], "em_atendimento")
        depois = Chamado.objects.values().get(pk=self.chamado.pk)
        self.assertEqual(depois, {**antes, "tecnico_id": self.tecnico.id, "status": "em_atendimento"})

    def test_sem_tecnico_retorna_400_sem_alterar_chamado(self):
        for dados in ({}, {"tecnico": ""}, {"tecnico": None}):
            with self.subTest(dados=dados):
                r = self.client.post(self.url, dados, format="json")
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.json(), {"tecnico": ["Este campo é obrigatório."]})
                self.chamado.refresh_from_db()
                self.assertEqual(self.chamado.status, "aberto")
                self.assertIsNone(self.chamado.tecnico)

    def test_resolvido_retorna_409_e_preserva_tecnico_anterior(self):
        anterior = Tecnico.objects.create(
            nome="Ana T", email="anat@helpdesk.com", especialidade="N1", admissao="2024-01-01"
        )
        self.chamado.status = "resolvido"
        self.chamado.tecnico = anterior
        self.chamado.save()
        r = self.client.post(self.url, {"tecnico": self.tecnico.id}, format="json")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {"detail": "Chamado já resolvido não pode ser assumido."})
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, "resolvido")
        self.assertEqual(self.chamado.tecnico, anterior)

    def test_chamado_inexistente_retorna_404(self):
        self.chamado.delete()
        r = self.client.post(self.url, {"tecnico": self.tecnico.id}, format="json")
        self.assertEqual(r.status_code, 404)

    def test_get_na_acao_retorna_405(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_tecnico_invalido_retorna_400_sem_alterar_chamado(self):
        for tecnico in (True, ["x"], {"nome": "Rui"}, "abc"):
            with self.subTest(tecnico=tecnico):
                r = self.client.post(self.url, {"tecnico": tecnico}, format="json")
                self.assertEqual(r.status_code, 400)
                self.assertIn("tecnico", r.json())
                self.chamado.refresh_from_db()
                self.assertEqual(self.chamado.status, "aberto")
                self.assertIsNone(self.chamado.tecnico)

    def test_corpo_json_nao_objeto_retorna_400(self):
        r = self.client.post(self.url, [self.tecnico.id], format="json")
        self.assertEqual(r.status_code, 400)
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, "aberto")


class ResumoChamadosTests(BaseTestCase):
    url = "/api/chamados/resumo/"

    def test_resumo_vazio(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            r.json(),
            {"total": 0, "por_status": {}, "por_prioridade": {}, "por_categoria": []},
        )

    def test_resumo_agrupa_status_prioridades_e_categorias(self):
        hardware = Categoria.objects.create(nome="Hardware")
        Chamado.objects.bulk_create([
            Chamado(**self.MODELO, status="aberto", prioridade="alta", tempo_estimado_horas=2)
            for _ in range(11)
        ] + [
            Chamado(**self.MODELO, status="em_atendimento", prioridade="media"),
            Chamado(**self.MODELO, status="resolvido", prioridade="critica"),
            Chamado(**{**self.MODELO, "categoria": hardware}, status="resolvido", prioridade="baixa", tempo_estimado_horas=5),
        ])
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        corpo = r.json()
        self.assertEqual(corpo["total"], 14)
        self.assertEqual(corpo["por_status"], {"aberto": 11, "em_atendimento": 1, "resolvido": 2})
        self.assertEqual(corpo["por_prioridade"], {"alta": 11, "media": 1, "critica": 1, "baixa": 1})
        por_categoria = {c["categoria"]: c for c in corpo["por_categoria"]}
        self.assertEqual(por_categoria["Rede"], {"categoria": "Rede", "total": 13, "horas_estimadas": 24})
        self.assertEqual(por_categoria["Hardware"], {"categoria": "Hardware", "total": 1, "horas_estimadas": 5})

    def test_resumo_reflete_acao_assumir(self):
        chamado = self.novo()
        r = self.client.post(
            f"/api/chamados/{chamado.pk}/assumir/", {"tecnico": self.tecnico.id}, format="json",
        )
        self.assertEqual(r.status_code, 200)
        corpo = self.client.get(self.url).json()
        self.assertEqual(corpo["total"], 1)
        self.assertEqual(corpo["por_status"], {"em_atendimento": 1})
        self.assertEqual(corpo["por_prioridade"], {"media": 1})

    def test_resumo_nao_aceita_post(self):
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 405)
