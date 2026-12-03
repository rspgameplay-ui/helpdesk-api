# Como contribuir (Grupo 38)

Líder / integrador: **Renan** (faz o merge no `main`).

## Fluxo
1. `git checkout main && git pull`
2. Crie sua branch a partir do `main`: `git checkout -b feature/nome-da-tarefa` (use a branch indicada na sua issue).
3. Faça **pelo menos 3 commits** com mensagens claras (ex.: `Adiciona validacao de titulo no serializer`).
4. `git push -u origin feature/nome-da-tarefa` e abra um **Pull Request** para o `main`.
5. Rode `python manage.py test` antes de pedir revisão.
6. O Renan revisa e faz o merge. Não faça push direto no `main`.

## Regras do projeto
- Nomes de models, campos e rotas em português, sem acento.
- Não suba `venv/` nem `db.sqlite3`.
- Todos devem entender o projeto inteiro: quem apresentar recebe perguntas sobre qualquer arquivo.

## Prazos
- PRs abertos: quarta 02/12, 12h.
- Revisão e merge: quarta 02/12, 22h.
- **Entrega 1: quinta 03/12.**
