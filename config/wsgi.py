"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()

# Demo na Vercel: disco temporario, entao cria as tabelas a cada cold start.
if os.environ.get('VERCEL'):
    from django.core.management import call_command

    call_command('migrate', interactive=False, verbosity=0)

    # Dados de exemplo para a demonstracao nao abrir vazia.
    from chamados.models import Chamado

    if not Chamado.objects.exists():
        Chamado.objects.bulk_create([
            Chamado(solicitante='Ana Souza', titulo='Sem internet no 3º andar',
                    descricao='A rede caiu e ninguém do setor financeiro consegue acessar o sistema.',
                    prioridade='critica', status='aberto', tempo_estimado_horas=2),
            Chamado(solicitante='Bruno Lima', titulo='Impressora não imprime',
                    descricao='A impressora do RH mostra erro de papel mesmo com a bandeja cheia.',
                    prioridade='media', status='em_atendimento', tempo_estimado_horas=1, tecnico='Carlos'),
            Chamado(solicitante='Carla Dias', titulo='Instalar editor de planilhas',
                    descricao='Preciso do editor de planilhas instalado no notebook novo da equipe.',
                    prioridade='baixa', status='aberto', tempo_estimado_horas=1),
            Chamado(solicitante='Diego Rocha', titulo='Acesso ao servidor de arquivos',
                    descricao='Sem permissão na pasta compartilhada do departamento comercial.',
                    prioridade='alta', status='resolvido', tempo_estimado_horas=3, tecnico='Marina'),
            Chamado(solicitante='Elisa Prado', titulo='Monitor piscando',
                    descricao='O monitor da recepção pisca a cada poucos segundos e atrapalha o atendimento.',
                    prioridade='media', status='aberto', tempo_estimado_horas=2),
        ])
