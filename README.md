# Help Desk (Suporte Técnico) — Grupo 38

API REST em Django + Django REST Framework — Projeto Final BackEnd, Entrega 1.

**Integrantes**
- Renan (líder / integrador) — `rspgameplay-ui`
- Daniel Lindoso Penha — `daniellp-18`
- Aecio Gabriel Araujo de Abreu Viana — `aecioViana`
- Ricardo — `ricardoshh`
- André Victor Meneses Sousa — `menesesandre`

## Problema
A equipe de TI de uma empresa atende chamados abertos pelos funcionários. A API permite abrir, consultar, atualizar e remover chamados, filtrar por prioridade e status, e registrar que um técnico assumiu o atendimento. Chamados já resolvidos não podem ser assumidos novamente.

## Como instalar e rodar
```bash
git clone https://github.com/rspgameplay-ui/helpdesk-api.git
cd helpdesk-api
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # para acessar /admin/
python manage.py runserver
python manage.py test              # testes automatizados
```
API em `http://127.0.0.1:8000/api/chamados/` e admin em `http://127.0.0.1:8000/admin/`.

## Model `Chamado`
`solicitante` (texto), `titulo` (5–100), `descricao` (mín. 10), `prioridade` (baixa, media, alta, critica), `status` (aberto, em_atendimento, resolvido), `tempo_estimado_horas` (1–240), `aberto_em` (automático), `tecnico` (preenchido pela ação `assumir`).

## Endpoints
| Verbo | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/chamados/` | Lista (paginada). Filtros `?prioridade=`, `?status=`, `?search=`, `?ordering=` | 200 |
| POST | `/api/chamados/` | Cria chamado | 201 |
| GET | `/api/chamados/{id}/` | Detalha | 200 |
| PUT | `/api/chamados/{id}/` | Substitui | 200 |
| PATCH | `/api/chamados/{id}/` | Altera parcialmente | 200 |
| DELETE | `/api/chamados/{id}/` | Remove | 204 |
| POST | `/api/chamados/{id}/assumir/` | Técnico assume (`tecnico`) → `em_atendimento` | 200 |
| GET | `/api/chamados/resumo/` | Totais por status e prioridade (rota `@api_view`) | 200 |

Erros: `400` dados inválidos (ou `assumir` sem `tecnico`), `404` id inexistente, `405` verbo não permitido, `409` assumir chamado já resolvido.

## Exemplos (JSON)
**POST** `/api/chamados/` → 201
```json
{"solicitante":"Ana","titulo":"Sem internet","descricao":"A rede caiu no 3o andar","prioridade":"alta","status":"aberto","tempo_estimado_horas":2}
```
```json
{"id":1,"solicitante":"Ana","titulo":"Sem internet","descricao":"A rede caiu no 3o andar","prioridade":"alta","status":"aberto","tempo_estimado_horas":2,"aberto_em":"2026-12-01T15:15:04.929345-03:00","tecnico":""}
```
**GET** `/api/chamados/1/` → 200 (mesmo corpo acima).

**PUT** `/api/chamados/1/` → 200 (envia todos os campos, ex.: `"prioridade":"critica"`).

**PATCH** `/api/chamados/1/` com `{"prioridade":"media"}` → 200, retorna o chamado atualizado.

**DELETE** `/api/chamados/1/` → 204 (sem corpo).

**POST** `/api/chamados/1/assumir/` com `{"tecnico":"Carlos"}` → 200
```json
{"id":1,"...":"...","status":"em_atendimento","tecnico":"Carlos"}
```
Se o chamado estiver resolvido → 409 `{"detail":"Chamado já resolvido não pode ser assumido."}`

**Erro 400** (`titulo` "abc", `descricao` "curta"):
```json
{"titulo":["O título deve ter entre 5 e 100 caracteres."],"descricao":["A descrição deve ter pelo menos 10 caracteres."]}
```
**GET** `/api/chamados/resumo/` → 200
```json
{"total":1,"por_status":{"em_atendimento":1},"por_prioridade":{"media":1}}
```

## Exemplos reais de requisições
Respostas capturadas com a API rodando (criar, filtrar, assumir, erro 400 e resumo): veja [docs/exemplos-requisicoes.md](docs/exemplos-requisicoes.md). A coleção Postman está em [docs/helpdesk.postman_collection.json](docs/helpdesk.postman_collection.json).

## Prints e coleção de testes

Coleção do Postman: [`docs/helpdesk.postman_collection.json`](docs/helpdesk.postman_collection.json). Importe só o arquivo no Postman e rode com o servidor ligado (`python manage.py runserver`).

| Requisição | Status | Print |
|---|---|---|
| Listar | 200 | ![Listar](docs/prints/01-listar-200.png) |
| Filtro por prioridade | 200 | ![Filtro prioridade](docs/prints/02-filtro-prioridade-200.png) |
| Filtro por status | 200 | ![Filtro status](docs/prints/03-filtro-status-200.png) |
| Busca (`?search=`) | 200 | ![Busca](docs/prints/04-busca-200.png) |
| Ordenação (`?ordering=`) | 200 | ![Ordenação](docs/prints/05-ordenacao-200.png) |
| Criar | 201 | ![Criar](docs/prints/06-criar-201.png) |
| Criar com dados inválidos | 400 | ![Criar inválido](docs/prints/07-criar-invalido-400.png) |
| Detalhar | 200 | ![Detalhar](docs/prints/08-detalhar-200.png) |
| Detalhar id inexistente | 404 | ![Detalhar inexistente](docs/prints/09-detalhar-inexistente-404.png) |
| PUT | 200 | ![PUT](docs/prints/10-put-200.png) |
| PATCH | 200 | ![PATCH](docs/prints/11-patch-200.png) |
| Verbo não permitido | 405 | ![Verbo não permitido](docs/prints/12-verbo-nao-permitido-405.png) |
| Assumir | 200 | ![Assumir](docs/prints/13-assumir-200.png) |
| Assumir sem técnico | 400 | ![Assumir sem técnico](docs/prints/14-assumir-sem-tecnico-400.png) |
| Assumir chamado resolvido | 409 | ![Assumir resolvido](docs/prints/15-assumir-resolvido-409.png) |
| Resumo | 200 | ![Resumo](docs/prints/16-resumo-200.png) |
| Remover | 204 | ![Remover](docs/prints/17-remover-204.png) |


## Prévia da Entrega 2
`Usuario`, `Tecnico`, `Setor`, `Comentario`.
