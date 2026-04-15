# patients/serializers.py
from rest_framework import serializers
from datetime import date

class PatientIntakeSerializer(serializers.Serializer):
    resourceType = serializers.CharField()
    id = serializers.CharField()
    name = serializers.ListField()
    birthDate = serializers.DateField()

    def validate_birthDate(self, value):
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))

        if age < 18:
            raise serializers.ValidationError("Patient must be 18+")
        return value