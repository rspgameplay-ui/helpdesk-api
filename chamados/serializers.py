from rest_framework import serializers

from .models import Categoria, Chamado, Cliente, Tecnico


MSG_FK_INEXISTENTE = "{rotulo} com id {{pk_value}} não existe."


def campo_fk(modelo, rotulo, queryset=None, **kwargs):
    """PrimaryKeyRelatedField com mensagens claras em português."""
    return serializers.PrimaryKeyRelatedField(
        queryset=queryset if queryset is not None else modelo.objects.all(),
        error_messages={
            "required": "Este campo é obrigatório.",
            "null": "Este campo é obrigatório.",
            "does_not_exist": MSG_FK_INEXISTENTE.format(rotulo=rotulo),
            "incorrect_type": "Informe o id (número) do registro.",
        },
        **kwargs,
    )


class CategoriaSerializer(serializers.ModelSerializer):
    total_chamados = serializers.IntegerField(read_only=True)

    class Meta:
        model = Categoria
        fields = ["id", "nome", "descricao", "sla_horas", "ativa", "total_chamados"]
        read_only_fields = ["id", "total_chamados"]


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "email", "telefone", "empresa", "cadastrado_em"]
        read_only_fields = ["id", "cadastrado_em"]


class TecnicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tecnico
        fields = ["id", "nome", "email", "especialidade", "admissao", "ativo"]
        read_only_fields = ["id"]


class AssumirChamadoSerializer(serializers.Serializer):
    tecnico = campo_fk(Tecnico, "Técnico", queryset=Tecnico.objects.filter(ativo=True))


class ChamadoSerializer(serializers.ModelSerializer):
    cliente = campo_fk(Cliente, "Cliente")
    categoria = campo_fk(Categoria, "Categoria")
    cliente_nome = serializers.CharField(source="cliente.nome", read_only=True)
    categoria_nome = serializers.CharField(source="categoria.nome", read_only=True)
    tecnico_nome = serializers.CharField(source="tecnico.nome", read_only=True, default="")

    class Meta:
        model = Chamado
        fields = [
            "id", "cliente", "cliente_nome", "categoria", "categoria_nome",
            "titulo", "descricao", "prioridade", "status", "tempo_estimado_horas",
            "aberto_em", "tecnico", "tecnico_nome",
        ]
        read_only_fields = ["id", "aberto_em", "tecnico"]

    def validate_titulo(self, value):
        value = value.strip()
        if not 5 <= len(value) <= 100:
            raise serializers.ValidationError(
                "O título deve ter entre 5 e 100 caracteres."
            )
        return value

    def validate_descricao(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "A descrição deve ter pelo menos 10 caracteres."
            )
        return value

    def validate_tempo_estimado_horas(self, value):
        if not 1 <= value <= 240:
            raise serializers.ValidationError(
                "O tempo estimado deve ficar entre 1 e 240 horas."
            )
        return value
