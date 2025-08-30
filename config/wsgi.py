import os
from django.core.wsgi import get_wsgi_application

# Use local settings by default when running the dev server
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

application = get_wsgi_application()
