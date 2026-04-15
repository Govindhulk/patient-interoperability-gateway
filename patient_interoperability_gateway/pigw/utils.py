from cryptography.fernet import Fernet
from django.conf import settings

cipher = Fernet(settings.ENCRYPTION_KEY)

def encrypt_data(value):
    if value:
        return cipher.encrypt(value.encode()).decode()
    return None

def decrypt_data(value):
    if value:
        return cipher.decrypt(value.encode()).decode()
    return None