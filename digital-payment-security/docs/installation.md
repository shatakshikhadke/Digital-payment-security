# Installation Guide

## Requirements

- Python 3.10+
- pip

## Steps

```bash
# 1. Enter the project directory
cd digital-payment-security

# 2. Install dependencies (use a virtualenv if you prefer)
pip install -r requirements.txt --break-system-packages

# 3. Seed the database (safe to re-run; it clears and reloads seeded tables)
python3 backend/seed.py

# 4. Start the API + dashboard
python3 -m uvicorn app:app --app-dir backend --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/** in a browser for the dashboard.
Open **http://localhost:8000/docs** for interactive API documentation.

## Running the mock payment API demo (optional, separate process)

```bash
cd mock-payment-api
python3 -m uvicorn mock_api:app --reload --port 8010
```

Then, for example:

```bash
# Create a mock order
curl -X POST http://localhost:8010/orders -H "Content-Type: application/json" -d '{"amount": 500}'

# Send an unsigned webhook (insecure pattern - accepted with a warning)
curl -X POST http://localhost:8010/webhook/insecure -H "Content-Type: application/json" \
  -d '{"order_id": "<id-from-above>", "status": "paid"}'

# Send a signed webhook (secure pattern - requires a valid HMAC signature)
# See mock-payment-api/mock_api.py for the signing helper (verify_signature).
```

## Running tests

```bash
python3 -m pytest tests/ -v
```

## Resetting the database

Delete `database/assessment.db` and re-run `python3 backend/seed.py`.
