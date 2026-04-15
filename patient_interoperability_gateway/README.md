# Patient Interoperability Gateway

A backend micro-service built with Django and Django REST Framework that securely processes incoming patient data from external Electronic Health Record (EHR) systems in FHIR R4 standard format. This service features strict validation, HIPAA-compliant encryption for Protected Health Information (PHI), audit logging, and asynchronous processing capabilities.

## Features

- **Secure Ingestion API (`POST /api/v1/patient-intake/`)**:
  - Accepts raw FHIR `Patient` resource payload.
  - Validates the JSON struct and enforcing a business rule to verify the patient is 18 years or older.
- **HIPAA-Compliant Storage / Encryption**:
  - Encrypts Highly Sensitive Data like SSNs and Passport numbers at rest using AES-based symmetric encryption (`cryptography` library).
  - Stores the full raw payload for reliable audit trailing.
- **Sanitized Retrieval API (`GET /api/v1/patients/<patient_id>/`)**:
  - Masks sensitive info on retrieval (e.g. `***-**-1234`).
  - Logs every data access attempt with User, IP, timestamp and Target details into an `AccessLog` model.
- **Asynchronous Processing**:
  - Integrates Celery + Redis to trigger a simulated "Welcome Email" send natively via background task processing.
- **Docker Ready**:
  - Multi-container architecture orchestrating Django, PostgreSQL (Database), Redis (Broker), and Celery (Worker) using `docker-compose`.

## Tech Stack

- **Framework**: Django 5.x / 6.x, Django REST Framework
- **Database**: PostgreSQL
- **Security**: Cryptography (Fernet)
- **Task Queue**: Celery & Redis
- **Infrastructure**: Docker & Docker Compose

## Getting Started

### Prerequisites
- [Docker & Docker Compose](https://docs.docker.com/get-docker/)

### Quick Start (Dockerized)

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repo-url>
   cd patient_interoperability_gateway
   ```

2. **Run Docker Compose**:
   ```bash
   docker-compose up --build
   ```
   This command will:
   - Start the PostgreSQL database
   - Start the Redis broker
   - Run the Django migrations automatically
   - Boot up the Django development server on port `8000`
   - Start the Celery worker

3. **Access the API**:
   The service will be available at: `http://localhost:8000/`

### Manual Setup (Local Development)

If you'd like to run it outside Docker:

1. **Create Virtual Environment and Install Dependencies**:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows
   pip install -r requirements.txt
   ```

2. **Configure Postgres & Redis**:
   Make sure you have a local PostgreSQL DB running with the credentials specified in `settings.py` (User: `postgres`, Password: `postgres123`, DB `patient_db`) and a Redis instance at `redis://localhost:6379/0`.

3. **Apply Migrations**:
   ```bash
   python manage.py makemigrations pigw
   python manage.py migrate
   ```

4. **Run Background Worker**:
   ```bash
   celery -A patient_interoperability_gateway worker -l info --pool=solo
   ```

5. **Start Django Server**:
   ```bash
   python manage.py runserver
   ```

## Example Payloads

### POST `/api/v1/patient-intake/`

**Request:** `POST http://localhost:8000/api/v1/patient-intake/`
```json
{
  "resourceType": "Patient",
  "id": "12345",
  "name": [
    {
      "use": "official",
      "family": "Smith",
      "given": ["John", "Jacob"]
    }
  ],
  "birthDate": "1990-01-01",
  "identifier": [
    {
      "type": { "text": "SSN" },
      "value": "123456789"
    }
  ]
}
```

### GET `/api/v1/patients/<patient_id>/`

**Request:** `GET http://localhost:8000/api/v1/patients/12345/`
```json
{
    "patient_id": "12345",
    "first_name": "John",
    "last_name": "Smith",
    "birth_date": "1990-01-01",
    "ssn": "***-**-6789"
}
```
