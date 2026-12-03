# Exemplos reais de requisições

Saídas capturadas rodando a API localmente (`python manage.py runserver`).

### POST /api/chamados/ (criar)

```
{"id":2,"solicitante":"Ana","titulo":"Sem internet","descricao":"A rede caiu no 3o andar","prioridade":"alta","status":"aberto","tempo_estimado_horas":2,"aberto_em":"2026-12-03T15:08:40.523983-03:00","tecnico":""}
HTTP 201
```

### GET /api/chamados/?prioridade=alta (filtro)

```
{"count":1,"next":null,"previous":null,"results":[{"id":2,"solicitante":"Ana","titulo":"Sem internet","descricao":"A rede caiu no 3o andar","prioridade":"alta","status":"aberto","tempo_estimado_horas":2,"aberto_em":"2026-12-03T15:08:40.523983-03:00","tecnico":""}]}
HTTP 200
```

### POST /api/chamados/2/assumir/ (assumir)

```
{"id":2,"solicitante":"Ana","titulo":"Sem internet","descricao":"A rede caiu no 3o andar","prioridade":"alta","status":"em_atendimento","tempo_estimado_horas":2,"aberto_em":"2026-12-03T15:08:40.523983-03:00","tecnico":"Carlos"}
HTTP 200
```

### POST /api/chamados/ com dados inválidos (400)

```
{"titulo":["O título deve ter entre 5 e 100 caracteres."],"descricao":["A descrição deve ter pelo menos 10 caracteres."]}
HTTP 400
```

### GET /api/chamados/resumo/ (resumo)

```
{"total":1,"por_status":{"em_atendimento":1},"por_prioridade":{"alta":1}}
HTTP 200
```

