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
        call_command('loaddata', 'dados_exemplo', verbosity=0)
