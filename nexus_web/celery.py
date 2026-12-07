import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nexus_web.settings")

app = Celery("nexus_web")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
