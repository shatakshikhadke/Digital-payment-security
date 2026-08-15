# Security Considerations (of this platform itself)

This document covers the security posture of the assessment platform's own code — separate from the
payment-ecosystem findings it produces.

- **No real credentials or payment data are ever processed.** The platform only stores research
  metadata (entity descriptions, threat models, scores, sources).
- **Mock payment API isolation.** `mock-payment-api/` is a fully separate FastAPI app with its own
  in-memory state. It shares no code path, database, or network dependency with the assessment platform
  or any real payment provider, and its secret (`MOCK_WEBHOOK_SECRET`) is a hardcoded local-demo value —
  it must never be reused anywhere real.
- **Local-only by default.** The backend binds to `0.0.0.0` for convenience in local/dev use; for any
  shared or internet-facing deployment, put it behind authentication and restrict CORS (`app.py` currently
  allows `*` origins, appropriate only for local development).
- **Input validation.** DREAD components are validated 1–10 both at the Pydantic layer (`schemas.py`) and
  again inside the scoring engine (`dread.py`), so scores can't be computed from out-of-range input even
  if a future caller bypasses the API schema.
- **No authentication is currently implemented** on the assessment API itself (per the project's own
  scoping: "implement basic secure local authentication if needed"). For any deployment beyond a single
  local user, add authentication before exposing the API/dashboard on a shared network.
- **CSV export** reflects only the current risk register content — no additional data is included.

## Recommendations for hardening (if deployed beyond local use)

- Add authentication (e.g. session-based or API-key) in front of all write endpoints.
- Restrict CORS to a specific origin instead of `*`.
- Move the SQLite file to a properly backed-up, access-controlled location, or migrate to PostgreSQL per
  the project's own stated fallback option.
- Add rate limiting to write endpoints to prevent risk-register spam.
