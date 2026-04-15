# patients/models.py
from django.db import models

class PatientRecord(models.Model):
    patient_id = models.CharField(max_length=100, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    birth_date = models.DateField()

    ssn_encrypted = models.TextField(null=True, blank=True)
    passport_encrypted = models.TextField(null=True, blank=True)

    raw_payload = models.JSONField()

    created_at = models.DateTimeField(auto_now_add=True)


class AccessLog(models.Model):
    patient = models.ForeignKey(PatientRecord, on_delete=models.CASCADE)
    accessed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    user = models.CharField(max_length=100, null=True, blank=True)