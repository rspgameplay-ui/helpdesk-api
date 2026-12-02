from rest_framework import serializers

from .models import Chamado


class AssumirChamadoSerializer(serializers.Serializer):
    tecnico = serializers.CharField(
        max_length=100,
        error_messages={
            "required": "Este campo é obrigatório.",
            "blank": "Este campo é obrigatório.",
            "null": "Este campo é obrigatório.",
        },
    )


class ChamadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chamado
        fields = [
            "id", "solicitante", "titulo", "descricao",
            "prioridade", "status", "tempo_estimado_horas", "aberto_em", "tecnico",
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
