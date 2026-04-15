import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'patient_interoperability_gateway.settings')

app = Celery('patient_interoperability_gateway')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()