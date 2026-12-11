import django.db.models.deletion
from django.db import migrations, models


def migrar_textos_para_relacionamentos(apps, schema_editor):
    """Converte solicitante/tecnico (texto) em registros de Cliente/Tecnico."""
    Chamado = apps.get_model("chamados", "Chamado")
    Cliente = apps.get_model("chamados", "Cliente")
    Tecnico = apps.get_model("chamados", "Tecnico")
    Categoria = apps.get_model("chamados", "Categoria")

    if not Chamado.objects.exists():
        return

    geral, _ = Categoria.objects.get_or_create(nome="Geral")
    for chamado in Chamado.objects.all():
        nome = chamado.solicitante_antigo.strip() or "Sem nome"
        cliente, _ = Cliente.objects.get_or_create(
            email=f"{nome.lower().replace(' ', '.')}@migrado.local",
            defaults={"nome": nome},
        )
        chamado.cliente = cliente
        chamado.categoria = geral
        if chamado.tecnico_antigo.strip():
            nome_tec = chamado.tecnico_antigo.strip()
            tecnico, _ = Tecnico.objects.get_or_create(
                email=f"{nome_tec.lower().replace(' ', '.')}@migrado.local",
                defaults={
                    "nome": nome_tec,
                    "especialidade": "Suporte",
                    "admissao": "2026-01-01",
                },
            )
            chamado.tecnico = tecnico
        chamado.save()


class Migration(migrations.Migration):

    dependencies = [
        ("chamados", "0002_alter_chamado_aberto_em_alter_chamado_descricao_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="Categoria",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(help_text="Nome da categoria (ex.: Rede, Hardware, Software).", max_length=60, unique=True, verbose_name="Nome")),
                ("descricao", models.CharField(blank=True, help_text="Quando usar esta categoria.", max_length=200, verbose_name="Descrição")),
                ("sla_horas", models.PositiveIntegerField(default=24, help_text="Prazo máximo, em horas, para resolver chamados da categoria.", verbose_name="SLA (horas)")),
                ("ativa", models.BooleanField(default=True, help_text="Categorias inativas não devem receber novos chamados.", verbose_name="Ativa")),
            ],
            options={"ordering": ["nome"]},
        ),
        migrations.CreateModel(
            name="Cliente",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=100, verbose_name="Nome")),
                ("email", models.EmailField(help_text="E-mail de contato. Não pode repetir.", max_length=254, unique=True, verbose_name="E-mail")),
                ("telefone", models.CharField(blank=True, max_length=20, verbose_name="Telefone")),
                ("empresa", models.CharField(blank=True, max_length=100, verbose_name="Empresa")),
                ("cadastrado_em", models.DateField(auto_now_add=True, verbose_name="Cadastrado em")),
            ],
            options={"ordering": ["nome"]},
        ),
        migrations.CreateModel(
            name="Tecnico",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=100, verbose_name="Nome")),
                ("email", models.EmailField(help_text="E-mail do técnico. Não pode repetir.", max_length=254, unique=True, verbose_name="E-mail")),
                ("especialidade", models.CharField(help_text="Área de atuação (ex.: Redes, Suporte N1).", max_length=60, verbose_name="Especialidade")),
                ("admissao", models.DateField(help_text="Quando o técnico entrou na equipe.", verbose_name="Data de admissão")),
                ("ativo", models.BooleanField(default=True, verbose_name="Ativo")),
            ],
            options={"ordering": ["nome"], "verbose_name": "técnico", "verbose_name_plural": "técnicos"},
        ),
        # Guarda os textos antigos para a migracao de dados.
        migrations.RenameField("chamado", "solicitante", "solicitante_antigo"),
        migrations.RenameField("chamado", "tecnico", "tecnico_antigo"),
        migrations.AddField(
            model_name="chamado",
            name="cliente",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="chamados", to="chamados.cliente", verbose_name="Cliente", help_text="Quem abriu o chamado."),
        ),
        migrations.AddField(
            model_name="chamado",
            name="categoria",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="chamados", to="chamados.categoria", verbose_name="Categoria", help_text="Tipo do problema relatado."),
        ),
        migrations.AddField(
            model_name="chamado",
            name="tecnico",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="chamados", to="chamados.tecnico", verbose_name="Técnico responsável", help_text="Técnico que está atendendo o chamado."),
        ),
        migrations.RunPython(migrar_textos_para_relacionamentos, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="chamado",
            name="cliente",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="chamados", to="chamados.cliente", verbose_name="Cliente", help_text="Quem abriu o chamado."),
        ),
        migrations.AlterField(
            model_name="chamado",
            name="categoria",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="chamados", to="chamados.categoria", verbose_name="Categoria", help_text="Tipo do problema relatado."),
        ),
        migrations.RemoveField("chamado", "solicitante_antigo"),
        migrations.RemoveField("chamado", "tecnico_antigo"),
    ]
