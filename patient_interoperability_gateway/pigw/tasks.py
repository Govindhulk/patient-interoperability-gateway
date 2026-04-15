from celery import shared_task
import time

@shared_task
def send_welcome_email(patient_id):
    time.sleep(2)
    print(f"Welcome email sent to patient {patient_id}")