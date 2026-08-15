# Digital Payment Ecosystem Security Assessment

**A STRIDE and DREAD-based security assessment framework for India's digital payment applications, gateways, APIs, and payment infrastructure.**

This is a defensive cybersecurity research platform. It does not scan, test, or attack any real payment
service. All findings are derived from publicly available documentation, official regulator guidance
(RBI, NPCI, CERT-In), and generalized industry-wide API/payment-security risk patterns, each tagged with
a confidence rating so hypothesis is never presented as confirmed fact.

## What it does

- Models India's digital payment ecosystem across six layers: **User/Device → Payment Application →
  API/Gateway → PSP/Bank → Payment Infrastructure → Merchant/Recipient**.
- Ships with a seeded, extensible **Payment Entity Database** (23 entities: UPI/IMPS/NEFT/RTGS/BBPS/NETC
  rails; Paytm, PhonePe, Google Pay, BHIM, Amazon Pay, POP, CRED, MobiKwik; Razorpay, Cashfree, PayU,
  BillDesk, CCAvenue, Juspay; generic PSP/Bank, Merchant, and User/Device layer entities) — new entities
  can be added at any time via the API or UI, it is not hard-coded to a fixed set of companies.
- Runs a real **DREAD scoring engine** (configurable thresholds, not static values) with full CRUD for
  threats: create, edit, delete, filter, sort, and export the risk register as CSV.
- Maps every finding to **RBI cybersecurity guidance** (marked Direct vs Reference/Relevance applicability),
  the **OWASP API Security Top 10**, and the **NIST Cybersecurity Framework**.
- Computes a separate **systemic risk score** based on shared infrastructure dependencies (e.g. multiple
  apps routing through the same sponsor banks and the UPI switch).
- Provides a cross-entity **comparison dashboard**, explicitly framed as a research assessment rather than
  an objective security ranking.
- Includes a fully local **mock payment API** (`/mock-payment-api`) demonstrating secure-vs-insecure
  webhook validation, idempotency, and authorization patterns — no real payment integration.

## Project structure

```
digital-payment-security/
├── backend/            FastAPI app, DREAD engine, DB models, seed script
├── frontend/            Static SOC-style dashboard (HTML/CSS/vanilla JS + Chart.js)
├── data/                Seed JSON: entities, threats, sources, framework mappings
├── database/            SQLite file (created on first run)
├── mock-payment-api/    Local-only demo API for secure/insecure webhook patterns
├── research/reports/    Full research report
├── diagrams/            Mermaid architecture / systemic-risk / methodology diagrams
├── docs/                Architecture, methodology, data model, API docs
├── tests/               pytest unit + API tests
└── requirements.txt
```

## Running it locally

```bash
cd digital-payment-security
pip install -r requirements.txt --break-system-packages   # or use a virtualenv
python3 backend/seed.py                                   # seeds the SQLite database
python3 -m uvicorn app:app --app-dir backend --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/** for the dashboard. The JSON API lives under `http://localhost:8000/api/`
(interactive docs at `/docs`, courtesy of FastAPI).

To run the local mock payment API demo separately:

```bash
cd mock-payment-api
python3 -m uvicorn mock_api:app --reload --port 8010
```

## Tests

```bash
python3 -m pytest tests/ -v
```

Covers DREAD calculation correctness, risk-level classification boundaries, entity/risk CRUD, cascading
deletes, filtering, and input validation.

## Adding a new entity

The platform is data-driven — nothing about a new payment app, gateway, or infrastructure component is
hard-coded. Use the **+ Add Entity** button in the Entity Explorer, or `POST /api/entities`, then attach
threats to it from the Risk Register (**+ New Threat**) or `POST /api/risks`.

## Documentation

See [`docs/`](docs/) for architecture, methodology, the DREAD scoring model, the data model, API reference,
security considerations, limitations, and ethical scope. See
[`research/reports/report.md`](research/reports/report.md) for the full 31-section research report.

## Ethical scope

Never: scan real payment platforms, attack real payment gateways, exploit payment APIs, attempt account
takeover or transaction manipulation, obtain credentials, or bypass authentication. All assessment content
here is threat modeling and defensive analysis based on public information. See
[`docs/ethical-scope.md`](docs/ethical-scope.md).
