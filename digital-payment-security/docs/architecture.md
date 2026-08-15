# Architecture

## Layered ecosystem model

```
User / Device
      |
Payment Application
      |
API / Payment Gateway
      |
PSP / Bank
      |
Payment Infrastructure (Rails)
      |
Merchant / Recipient
```

Each layer is represented in the Payment Entity Database with a `layer` field, so the same schema covers
a UPI app, a gateway, a bank/PSP placeholder, and the rails themselves without special-casing any one
category. See `diagrams/ecosystem-overview.mmd` for the trust-boundary view of this flow.

## System components

- **`backend/database.py`** — SQLAlchemy models (`PaymentEntity`, `Risk`, `Source`) and SQLite session
  management.
- **`backend/dread.py`** — the DREAD scoring engine: score calculation, configurable risk-level
  thresholds, and input validation (1–10 per component).
- **`backend/schemas.py`** — Pydantic request/response schemas used for API validation.
- **`backend/seed.py`** — loads `data/*.json` into SQLite, computing DREAD scores through the same engine
  used at runtime (no static scores are stored in the seed files).
- **`backend/app.py`** — the FastAPI application: entity CRUD, risk CRUD + filtering/sorting/CSV export,
  dashboard summary aggregation, framework mapping, cross-entity comparison, and systemic risk analysis.
  Also serves the static frontend.
- **`frontend/`** — a dependency-light single-page dashboard (vanilla JS + Chart.js via CDN) that consumes
  the JSON API. No build step required.
- **`mock-payment-api/mock_api.py`** — an entirely separate, local-only FastAPI app used purely to
  demonstrate secure vs. insecure webhook/authorization patterns referenced in the risk register. It has
  no relationship to the assessment database and touches no real payment provider.

## Data flow inside the platform

1. `data/*.json` (entities, threats, sources, frameworks) is the source of truth for seed content.
2. `backend/seed.py` loads entities and sources verbatim, and re-derives every threat's DREAD score and
   risk level through `backend/dread.py` rather than trusting a pre-computed number in the JSON.
3. The FastAPI layer reads/writes SQLite directly; the frontend never talks to the JSON files.
4. New entities/threats created via the UI or API bypass the seed files entirely and go straight into
   SQLite — the seed files only bootstrap the initial dataset.

## Systemic risk model

Systemic risk is computed separately from any single entity's DREAD score. `backend/app.py` maintains a
static `DEPENDENCY_GRAPH` describing publicly understood architectural relationships (e.g. most TPAPs
route through the UPI switch and a small set of sponsor banks; several gateways sit on Juspay's
orchestration layer). For every shared dependency, its own average DREAD score is weighted by how many
distinct ecosystem entities rely on it, then normalized back to a 1–10 scale — see
`_systemic_risk_score()` and `/api/systemic-risk`.

## Why SQLite

Per the project's own scoping (simple local deployment, single-command run), SQLite avoids requiring a
separate database server while still giving relational integrity for the entity/risk foreign-key
relationship and cascading deletes.
