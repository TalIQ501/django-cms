import sys
from django.apps import AppConfig


class ComplaintsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'complaints'

    def ready(self):
        if 'runserver' not in sys.argv and 'gunicorn' not in sys.argv[0]:
            return

        import threading
        from django.core.management import call_command

        def run():
            call_command('escalate_complaints')

        threading.Thread(target=run, daemon=True).start()