# patients/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import PatientRecord, AccessLog
from .serializers import PatientIntakeSerializer
from .utils import encrypt_data, decrypt_data
from .tasks import send_welcome_email
from django.shortcuts import get_object_or_404

class PatientIntakeView(APIView):

    def post(self, request):
        serializer = PatientIntakeSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        data = request.data

        name = data.get("name", [{}])[0]
        first_name = name.get("given", [""])[0]
        last_name = name.get("family", "")

        # Extract identifiers
        ssn = None
        passport = None

        for identifier in data.get("identifier", []):
            if identifier.get("type", {}).get("text") == "SSN":
                ssn = identifier.get("value")
            if identifier.get("type", {}).get("text") == "Passport":
                passport = identifier.get("value")

        patient = PatientRecord.objects.create(
            patient_id=data.get("id"),
            first_name=first_name,
            last_name=last_name,
            birth_date=data.get("birthDate"),
            ssn_encrypted=encrypt_data(ssn),
            passport_encrypted=encrypt_data(passport),
            raw_payload=data
        )

        # Async task
        send_welcome_email.delay(patient.id)

        return Response({"message": "Patient stored"}, status=201)


class PatientDetailView(APIView):

    def get(self, request, patient_id):
        patient = get_object_or_404(PatientRecord, patient_id=patient_id)

        ssn = decrypt_data(patient.ssn_encrypted)

        # Mask SSN
        masked_ssn = None
        if ssn:
            masked_ssn = "***-**-" + ssn[-4:]

        # Audit Log
        AccessLog.objects.create(
            patient=patient,
            ip_address=self.get_client_ip(request),
            user=str(request.user) if request.user.is_authenticated else "anonymous"
        )

        return Response({
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "birth_date": patient.birth_date,
            "ssn": masked_ssn
        })

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')