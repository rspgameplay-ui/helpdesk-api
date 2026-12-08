-- O Django cria um banco "test_<nome>" para rodar os testes.
-- O usuario da aplicacao (nao-root) precisa de permissao nesses bancos.
GRANT ALL PRIVILEGES ON `test\_%`.* TO 'helpdesk_user'@'%';
FLUSH PRIVILEGES;
