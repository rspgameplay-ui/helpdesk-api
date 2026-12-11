# Revisão do README e validação da API — Entrega 2

Responsável: Ricardo (`ricardoshh`). Base revisada: `main` no commit `309a6a9` (PR #12 integrado).

## Escopo e correções

Conferência do README contra `chamados/models.py`, `serializers.py`, `views.py` e a migration `0003`:

- ER: cliente e categoria obrigatórios; técnico opcional. Incluídos os nomes físicos das quatro tabelas.
- `PROTECT`: cliente e categoria permanecem protegidos mesmo com chamados resolvidos. É necessário remover ou reatribuir os vínculos, não apenas resolver o atendimento.
- `SET_NULL`: excluir um técnico preserva os chamados, sem alterar seus status. As políticas são executadas pelo ORM, não por cláusulas `ON DELETE` equivalentes no MySQL.
- Migration: incluído aviso de backup e de que a reversão não reconstrói os textos antigos.
- Exemplos: ids coerentes, criação de categoria sem `total_chamados`, atribuição de técnico pela ação `assumir`, distinção entre FK inválida (400) e recurso inexistente (404), resumo com totais consistentes.
- Instalação: verificações e testes antes do `runserver`, que ocupa o terminal.

## Ambiente da execução

- Windows, Python 3.14.6, dependências exatamente como em `requirements.txt`: Django 6.0.11, DRF 3.18.3, mysqlclient 2.3.2 e python-dotenv 1.2.4.
- MySQL 8.0.46 no container `mysql-helpdesk`, iniciado com `docker compose up -d --wait`.
- Portas locais: `MYSQL_PORT=3308` e `DB_PORT=3308`, pois 3306 e 3307 estavam ocupadas; API em `http://127.0.0.1:8002`.
- Ambiente virtual de validação separado, fora do repositório; o `venv/` antigo não foi alterado. O `.env` local contém senhas geradas e não é versionado.
- Registros fictícios criados pelos endpoints da API. Não foi utilizado o SQLite antigo nem alterado o banco de outro projeto.

## Verificações executadas

```bash
docker compose up -d --wait
python manage.py check
python manage.py migrate
python manage.py test
python manage.py makemigrations --check --dry-run
python manage.py runserver 127.0.0.1:8002 --noreload
```

Resultado: **49 testes passaram**, nenhuma falha no system check e nenhuma migration pendente. Esta tarefa não alterou o comportamento da API nem acrescentou dependências ao projeto.

## Cenários HTTP e reprodução

Para repetir sem alterar dados importantes, use um banco local de teste e crie uma categoria, um cliente e um técnico ativo pelos respectivos endpoints. O técnico exige `nome`, `email`, `especialidade` e `admissao`. Use e-mails fictícios únicos e substitua os ids abaixo pelos retornados pelo seu banco; na captura, todos eram `1`.

Crie um chamado com POST em `/api/chamados/`:

```json
{"cliente":1,"categoria":1,"titulo":"Falha na rede local","descricao":"Sem acesso a rede no setor financeiro.","prioridade":"media","tempo_estimado_horas":2}
```

| Ordem | Requisição | Corpo / preparação | Esperado e observado |
|---|---|---|---|
| 1 | POST `/api/chamados/` | Mesmo JSON acima, trocando `cliente` por `999999` (confirme que não existe). | 400: `Cliente com id 999999 não existe.` |
| 2 | GET `/api/chamados/?categoria=abc` | Sem corpo. | 400: `Informe o id (número) do registro.` |
| 3 | POST `/api/chamados/1/assumir/` | `{}` | 400: `Este campo é obrigatório.` para `tecnico`. |
| Preparação | PATCH `/api/chamados/1/` | `{"status":"resolvido"}` | 200; chamado resolvido e sem técnico. |
| 4 | DELETE `/api/categorias/1/` | Sem corpo; categoria vinculada ao chamado resolvido. | 409; categoria em uso por 1 chamado. |
| 5 | DELETE `/api/clientes/1/` | Sem corpo; cliente vinculado ao chamado resolvido. | 409; cliente em uso por 1 chamado. |
| 6 | POST `/api/chamados/1/assumir/` | `{"tecnico":1}` com técnico ativo existente. | 409: `Chamado já resolvido não pode ser assumido.` |

Após os erros, GET no chamado confirmou `status=resolvido`, `tecnico=null`, `cliente=1` e `categoria=1`. Categoria e cliente continuaram consultáveis; o GET da categoria manteve `total_chamados=1`. Assim, os retornos 409 não apagaram registros nem alteraram a atribuição do chamado.

As requisições JSON foram executadas por HTTP com verificação dos status e do estado final. O arquivo [evidencias-api-entrega2.json](evidencias-api-entrega2.json) contém horário, entradas e respostas reais dos seis erros. Os prints abaixo foram capturados no Chrome da interface navegável do DRF, inclusive enviando POST e DELETE pela própria interface; não são imagens montadas. Os formulários abaixo da resposta podem ser reinicializados pelo DRF após um erro; os corpos enviados estão no JSON de evidências.

## Prints da API

| Cenário | Evidência |
|---|---|
| Filtro de categoria inválido — 400 | ![GET com categoria não numérica retorna HTTP 400](prints/18-entrega2-filtro-categoria-400.png) |
| Categoria em uso — 409 | ![DELETE de categoria vinculada retorna HTTP 409](prints/19-entrega2-categoria-em-uso-409.png) |
| Cliente em uso — 409 | ![DELETE de cliente vinculado retorna HTTP 409](prints/20-entrega2-cliente-em-uso-409.png) |
| Cliente inexistente no corpo — 400 | ![POST de chamado com cliente inexistente retorna HTTP 400](prints/21-entrega2-cliente-inexistente-400.png) |

## Limites

A coleção Postman, os prints do DBeaver e o teste em clone limpo são tarefas dos outros integrantes e não foram alterados. Esta revisão não equivale à aprovação formal de um PR no GitHub. Os registros fictícios da captura ficaram no MySQL local para consulta; para removê-los, exclua primeiro o chamado e depois o cliente, a categoria e o técnico criados para a revisão, usando os ids registrados no JSON.
