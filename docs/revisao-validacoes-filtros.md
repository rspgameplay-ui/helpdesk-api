# Revisão: validações e filtros (issue de validações e filtros)

Responsável: Aecio. Arquivos revisados: `chamados/serializers.py` e `chamados/views.py` (método `get_queryset` e atributos de busca e ordenação).

## 1. Validações (serializers.py)

O `ChamadoSerializer` é um `ModelSerializer` com `fields` explícitos (sem `"__all__"`) e `read_only_fields = ["id", "aberto_em", "tecnico"]`. Esses três campos nunca são aceitos na entrada: o `id` e o `aberto_em` são gerados automaticamente e o `tecnico` só é preenchido pela ação `assumir`.

O DRF chama automaticamente todo método chamado `validate_<campo>` durante o `is_valid()`. Se o método lançar `serializers.ValidationError`, a view responde **400** com a mensagem no JSON, no formato `{"campo": ["mensagem"]}`.

| Campo | Regra | Mensagem |
|---|---|---|
| `titulo` | entre 5 e 100 caracteres, depois de `strip()` | O título deve ter entre 5 e 100 caracteres. |
| `descricao` | pelo menos 10 caracteres, depois de `strip()` | A descrição deve ter pelo menos 10 caracteres. |
| `tempo_estimado_horas` | entre 1 e 240 | O tempo estimado deve ficar entre 1 e 240 horas. |

Pontos importantes:
- O `strip()` remove espaços do começo e do fim, então `"  abc  "` conta como 3 caracteres e é rejeitado.
- A validação de campo do DRF roda **antes** do `validate_<campo>`. Por isso um título com mais de 100 caracteres é barrado primeiro pelo `max_length=100` do model, com a mensagem padrão do DRF, e não pela mensagem personalizada.
- `PositiveIntegerField` aceita 0 no model. É o `validate_tempo_estimado_horas` que impede o valor 0.
- `PUT` exige todos os campos obrigatórios (400 se faltar algum). `PATCH` valida só os campos enviados.

## 2. Filtros (views.py)

O `ChamadoViewSet` não define `queryset`; ele sobrescreve `get_queryset()`. Por isso o router precisa receber `basename="chamado"` em `router.register(...)`.

- `?prioridade=alta` e `?status=aberto`: o `get_queryset` lê `request.query_params` e aplica `.filter()` só quando o parâmetro foi enviado. Os dois podem ser combinados (os filtros se somam, como um "E").
- Se o valor não existe (por exemplo `?prioridade=xyz`), a resposta é **200 com lista vazia**, não um erro.
- `?search=texto`: `SearchFilter` busca em `titulo`, `descricao` e `solicitante`, sem diferenciar maiúsculas de minúsculas.
- `?ordering=status` ou `?ordering=-aberto_em`: `OrderingFilter`, limitado a `aberto_em`, `prioridade` e `status`. O sinal `-` inverte a ordem. A ordenação por `prioridade` é alfabética (alta, baixa, critica, media), não por gravidade.
- A listagem é paginada (`PAGE_SIZE = 10` no `settings.py`), então os itens vêm em `results`, junto com `count`, `next` e `previous`.

## 3. Perguntas que o professor pode fazer

1. Onde a mensagem "O título deve ter entre 5 e 100 caracteres." é gerada? (`validate_titulo` no `serializers.py`.)
2. Por que o `ModelViewSet` precisa do `basename` no router? (Porque não há atributo `queryset` na classe.)
3. O que acontece com `?prioridade=xyz`? (200 com `results` vazio.)
4. Qual a diferença entre `PUT` e `PATCH` na validação? (`PUT` exige tudo, `PATCH` só o que foi enviado.)
5. Por que `id`, `aberto_em` e `tecnico` são `read_only_fields`? (Não podem ser alterados pelo cliente.)
