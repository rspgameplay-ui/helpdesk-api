import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.core.management import call_command
from django.core.wsgi import get_wsgi_application

# Na Vercel o disco e temporario: cria as tabelas a cada cold start.
call_command("migrate", interactive=False, verbosity=0)

app = get_wsgi_application()
