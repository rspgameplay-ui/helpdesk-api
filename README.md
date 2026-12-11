# Help Desk (Suporte Técnico) — Grupo 38

API REST em Django + Django REST Framework — Projeto Final BackEnd, Entregas 1 e 2 (agora com MySQL 8.0 em Docker e 3 novas entidades).

**Integrantes**
- Renan (líder / integrador) — `rspgameplay-ui`
- Daniel Lindoso Penha — `daniellp-18`
- Aecio Gabriel Araujo de Abreu Viana — `aecioViana`
- Ricardo — `ricardoshh`
- André Victor Meneses Sousa — `menesesandre`

## Problema
A equipe de TI de uma empresa atende chamados abertos pelos funcionários. A API permite abrir, consultar, atualizar e remover chamados, filtrar por prioridade e status, e registrar que um técnico assumiu o atendimento. Chamados já resolvidos não podem ser assumidos novamente.

## Como rodar do zero (Entrega 2: MySQL 8.0 + Docker)

Pré-requisitos: Git, Docker Desktop (Compose v2) e Python 3.12+.

```bash
# 1. Clonar
git clone https://github.com/rspgameplay-ui/helpdesk-api.git
cd helpdesk-api

# 2. Variáveis de ambiente (troque as senhas no .env)
cp .env.example .env          # Windows (PowerShell): Copy-Item .env.example .env

# 3. Subir o MySQL e esperar ficar "healthy"
docker compose up -d
docker compose ps

# 4. Ambiente virtual e dependências
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt

# 5. Criar as tabelas, (opcional) dados de exemplo e superusuário
python manage.py migrate
python manage.py loaddata dados_exemplo
python manage.py createsuperuser

# 6. Verificar antes de iniciar o servidor
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test

# 7. Iniciar o servidor (fica executando neste terminal)
python manage.py runserver
```

Painel web em `http://127.0.0.1:8000/`, API em `http://127.0.0.1:8000/api/` e admin em `http://127.0.0.1:8000/admin/`.

Observações:
- Se a porta 3306 já estiver ocupada na sua máquina, use `MYSQL_PORT=3307` **e** `DB_PORT=3307` no `.env`.
- A aplicação usa o usuário `helpdesk_user` (nunca o `root`, que só administra o container). O script `docker/init/01-permissoes-testes.sql` dá a ele permissão nos bancos `test_*`, que o Django cria ao rodar `manage.py test`. Se mudar `MYSQL_USER`, ajuste esse arquivo.
- O `.env` está no `.gitignore`; somente o `.env.example` (sem senhas reais) vai para o repositório.
- Django 6.0 foi fixado porque o Django 6.1 exige MySQL 8.4+, e o projeto usa `mysql:8.0` conforme o enunciado.
- `makemigrations --check` não acusa mudanças pendentes.

### Backup e restauração (mysqldump)
```bash
docker exec mysql-helpdesk sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" helpdesk_db' > backup.sql
docker exec -i mysql-helpdesk sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" helpdesk_db' < backup.sql
```

## Diagrama ER
```mermaid
erDiagram
    CATEGORIA ||--o{ CHAMADO : "classifica (PROTECT)"
    CLIENTE   ||--o{ CHAMADO : "abre (PROTECT)"
    TECNICO   |o--o{ CHAMADO : "atende (SET_NULL)"

    CATEGORIA {
        bigint id PK
        varchar nome UK
        varchar descricao
        int sla_horas
        bool ativa
    }
    CLIENTE {
        bigint id PK
        varchar nome
        varchar email UK
        varchar telefone
        varchar empresa
        date cadastrado_em
    }
    TECNICO {
        bigint id PK
        varchar nome
        varchar email UK
        varchar especialidade
        date admissao
        bool ativo
    }
    CHAMADO {
        bigint id PK
        bigint cliente_id FK
        bigint categoria_id FK
        bigint tecnico_id FK "nulo"
        varchar titulo
        text descricao
        varchar prioridade
        varchar status
        int tempo_estimado_horas
        datetime aberto_em
    }
```

## Entidades e relacionamentos

| Entidade | Campos | `unique` | `ordering` |
|---|---|---|---|
| `Chamado` (principal) | cliente (FK), categoria (FK), tecnico (FK, opcional), titulo, descricao, prioridade, status, tempo_estimado_horas, aberto_em | — | `-aberto_em` |
| `Categoria` | nome, descricao, sla_horas, ativa | `nome` | `nome` |
| `Cliente` | nome, email, telefone, empresa, cadastrado_em | `email` | `nome` |
| `Tecnico` | nome, email, especialidade, admissao, ativo | `email` | `nome` |

| Relacionamento | Tipo | `on_delete` | `related_name` | Motivo |
|---|---|---|---|---|
| `Chamado.cliente` → `Cliente` | N:1 | `PROTECT` | `chamados` | A API devolve 409 enquanto houver qualquer chamado vinculado, inclusive resolvido. Para apagar o cliente, remova ou reatribua todos os seus chamados antes. |
| `Chamado.categoria` → `Categoria` | N:1 | `PROTECT` | `chamados` | Uma categoria em uso define o SLA de chamados existentes; apagá-la deixaria chamados sem classificação. |
| `Chamado.tecnico` → `Tecnico` | N:1 (opcional) | `SET_NULL` | `chamados` | Apagar o técnico preserva o chamado e define `tecnico` como `null`, sem alterar o status do chamado. `CASCADE` apagaria o histórico. |

Cada chamado pertence a exatamente um cliente e uma categoria; ambos podem ter zero ou vários chamados. O técnico é opcional: cada chamado tem zero ou um técnico, e cada técnico pode atender vários chamados.

No MySQL, as tabelas são `chamados_categoria`, `chamados_cliente`, `chamados_tecnico` e `chamados_chamado`. Cada `ForeignKey` vira uma coluna `<campo>_id` com índice e uma restrição `FOREIGN KEY` para a tabela referenciada. As políticas `PROTECT` e `SET_NULL` descritas acima são executadas pelo ORM do Django; não equivalem a configurar `ON DELETE` no MySQL. Exclusões feitas diretamente por SQL não passam pelo tratamento HTTP 409 da API.

Depois de alterar um model, execute `python manage.py makemigrations` para gerar a migration e `python manage.py migrate` para aplicar as alterações ao banco.

A migration `0003` converte os textos antigos `solicitante` e `tecnico` da Entrega 1 em registros de `Cliente` e `Tecnico`, e vincula os chamados existentes à categoria `Geral`. Antes de migrar um banco com dados, faça backup: a reversão dessa migration não reconstrói os textos antigos.

## Endpoints

| Verbo | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET | `/api/chamados/` | Lista (paginada). Filtros `?prioridade=`, `?status=`, `?categoria=`, `?cliente=`, `?tecnico=`, `?search=`, `?ordering=` | 200 |
| POST | `/api/chamados/` | Cria chamado (envia `cliente` e `categoria` por id) | 201 |
| GET/PUT/PATCH | `/api/chamados/{id}/` | Detalha / substitui / altera | 200 |
| DELETE | `/api/chamados/{id}/` | Remove | 204 |
| POST | `/api/chamados/{id}/assumir/` | Técnico assume (`tecnico` = id) → `em_atendimento` | 200 |
| GET | `/api/chamados/resumo/` | Totais por status, prioridade e categoria (`annotate` com `Count` e `Sum`) | 200 |
| GET/POST | `/api/categorias/` | Lista / cria categorias (`?search=`, `?ordering=`) | 200 / 201 |
| GET/PUT/PATCH/DELETE | `/api/categorias/{id}/` | Detalha, altera e remove (409 se em uso) | 200 / 204 |
| GET/POST | `/api/clientes/` | Lista / cria clientes | 200 / 201 |
| GET/PUT/PATCH/DELETE | `/api/clientes/{id}/` | Detalha, altera e remove (409 se em uso) | 200 / 204 |
| GET/POST | `/api/tecnicos/` | Lista / cria técnicos | 200 / 201 |
| GET/PUT/PATCH/DELETE | `/api/tecnicos/{id}/` | Detalha, altera e remove (chamados ficam sem técnico) | 200 / 204 |

Erros: `400` dados inválidos ou id de cliente/categoria/técnico inexistente, `404` id inexistente, `405` verbo não permitido, `409` apagar registro em uso (`PROTECT`) ou assumir chamado já resolvido.

## Exemplos (JSON)

Respostas abaixo são ilustrativas: ids, datas e contagens dependem do banco. Crie primeiro categoria, cliente e técnico e use os ids devolvidos nas próximas requisições. Os exemplos usam id `1` para cada entidade; não dependem da fixture `dados_exemplo`.

**POST** `/api/categorias/` → 201
```json
{"nome":"Rede","descricao":"Internet, Wi-Fi e VPN","sla_horas":4,"ativa":true}
```
```json
{"id":1,"nome":"Rede","descricao":"Internet, Wi-Fi e VPN","sla_horas":4,"ativa":true}
```

`total_chamados` é somente leitura e aparece no GET de categorias (lista ou detalhe), não na resposta de criação. Para uma categoria recém-criada e sem chamados, o GET retorna `"total_chamados":0`.

**POST** `/api/clientes/` → 201
```json
{"nome":"Ana Souza","email":"ana.souza@financeiro.com","telefone":"(11) 90000-0001","empresa":"Financeiro"}
```
```json
{"id":1,"nome":"Ana Souza","email":"ana.souza@financeiro.com","telefone":"(11) 90000-0001","empresa":"Financeiro","cadastrado_em":"2026-11-20"}
```

**POST** `/api/tecnicos/` → 201
```json
{"nome":"Carlos Mendes","email":"carlos.mendes@helpdesk.com","especialidade":"Redes","admissao":"2023-02-13"}
```
```json
{"id":1,"nome":"Carlos Mendes","email":"carlos.mendes@helpdesk.com","especialidade":"Redes","admissao":"2023-02-13","ativo":true}
```

**POST** `/api/chamados/` → 201 (recurso principal com as chaves estrangeiras)
```json
{"cliente":1,"categoria":1,"titulo":"Sem acesso à rede","descricao":"O setor financeiro está sem conexão com a rede.","prioridade":"media","tempo_estimado_horas":2}
```
```json
{"id":1,"cliente":1,"cliente_nome":"Ana Souza","categoria":1,"categoria_nome":"Rede","titulo":"Sem acesso à rede","descricao":"O setor financeiro está sem conexão com a rede.","prioridade":"media","status":"aberto","tempo_estimado_horas":2,"aberto_em":"2026-12-01T09:02:00-03:00","tecnico":null,"tecnico_nome":""}
```

`tecnico` é somente leitura no CRUD de chamados: atribua um técnico ativo pela ação **POST** `/api/chamados/1/assumir/` com `{"tecnico":1}` → 200 (`"status":"em_atendimento"`, `"tecnico":1`, `"tecnico_nome":"Carlos Mendes"`). Sem `tecnico` → 400. Com técnico válido e chamado resolvido → 409 `{"detail":"Chamado já resolvido não pode ser assumido."}`

**GET** `/api/chamados/?categoria=1` → 200, somente chamados da categoria 1 (resposta paginada em `results`). Categoria numérica sem chamados → 200 com lista vazia. Com id não numérico (`?categoria=abc`) → 400:
```json
{"categoria":["Informe o id (número) do registro."]}
```

**Erro 400** — envie o mesmo JSON de criação de chamado, trocando `cliente` por um id inexistente (neste exemplo, `999999`):
```json
{"cliente":["Cliente com id 999999 não existe."]}
```
O chamado não é criado. Um id inexistente no corpo retorna 400; já consultar `/api/clientes/999999/` retorna 404.
**Erro 409** (`DELETE /api/categorias/1/` com chamados vinculados):
```json
{"detail":"Não é possível apagar a categoria: está em uso por 1 chamado(s). Remova ou reatribua os chamados antes."}
```
A exclusão de cliente vinculado também retorna 409, com `"o cliente"` no lugar de `"a categoria"`. Resolver o chamado não remove esses vínculos.

**GET** `/api/chamados/resumo/` → 200. Exemplo de um banco contendo apenas o chamado acima, depois de ser assumido:
```json
{"total":1,"por_status":{"em_atendimento":1},"por_prioridade":{"media":1},"por_categoria":[{"categoria":"Rede","total":1,"horas_estimadas":2}]}
```

## Revisão e evidências da Entrega 2

A revisão do ER, das políticas `on_delete` e dos exemplos, com **49 testes passando em MySQL 8.0** e validação HTTP dos erros **400 e 409**, está em [docs/revisao-readme-entrega2.md](docs/revisao-readme-entrega2.md). As entradas e respostas capturadas estão em [docs/evidencias-api-entrega2.json](docs/evidencias-api-entrega2.json).

| Cenário da Entrega 2 | Status | Print |
|---|---|---|
| Filtro de categoria não numérico | 400 | [Ver print](docs/prints/18-entrega2-filtro-categoria-400.png) |
| Exclusão de categoria em uso | 409 | [Ver print](docs/prints/19-entrega2-categoria-em-uso-409.png) |
| Exclusão de cliente em uso | 409 | [Ver print](docs/prints/20-entrega2-cliente-em-uso-409.png) |
| Criação de chamado com cliente inexistente | 400 | [Ver print](docs/prints/21-entrega2-cliente-inexistente-400.png) |

Os dois DELETE foram testados com um chamado **já resolvido**, confirmando que `PROTECT` não depende do status.

## Prints do DBeaver

Conexão ao MySQL 8.0 em Docker (banco `helpdesk_db`) e estrutura das tabelas.

**Tabelas do banco**

![Tabelas no DBeaver](docs/prints/dbeaver-01-tabelas.png)

**Dados da tabela `chamados_chamado`**

![Dados do chamado](docs/prints/dbeaver-02-dados-chamado.png)

**View Diagram (relacionamentos)**

![Diagrama ER](docs/prints/dbeaver-03-diagrama-er.png)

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
