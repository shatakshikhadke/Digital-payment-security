# Data Model

## PaymentEntity

| Field | Type | Notes |
|---|---|---|
| id | string (PK) | Slug, auto-derived from name if not supplied |
| name | string | |
| category | string | e.g. "Payment Gateway", "Consumer Payment Application" |
| layer | string | One of the six ecosystem layers |
| description | text | |
| website | string | Official site |
| payment_type | string | |
| role | text | Role in the ecosystem |
| technologies | JSON list | Publicly documented technologies, where available |
| apis | JSON list | Publicly documented APIs / integration mechanisms |
| auth_mechanisms | JSON list | |
| regulations | JSON list | |
| security_considerations | text | |
| sources | JSON list | Source IDs referencing `Source` records |

## Risk (Risk Register entry)

| Field | Type | Notes |
|---|---|---|
| id | integer (PK, autoincrement) | |
| entity_id | string (FK → PaymentEntity) | |
| entity_type | string | Denormalized copy of the entity's category at creation time |
| layer | string | |
| component | string | |
| stride_category | string | One of the six STRIDE categories |
| threat | string | |
| asset | string | |
| description | text | |
| damage / reproducibility / exploitability / affected_users / discoverability | integer 1–10 | DREAD inputs |
| dread_score | float | Computed, never set directly by the client |
| risk_level | string | Computed from `dread_score` via configurable thresholds |
| impact | text | |
| existing_controls | text | |
| recommended_controls | text | |
| framework_mapping | JSON list | RBI/OWASP codes this threat maps to |
| source | string | Source ID |
| confidence | string | High / Medium / Low |

## Source

| Field | Type | Notes |
|---|---|---|
| id | string (PK) | |
| title | string | |
| organization | string | |
| url | string | |
| date | string | |
| entity | string | Primary entity this source supports |
| relevant_finding | text | |
| source_type | string | Official / Company / Standards Body / Official Documentation |

## Relationships

- `Risk.entity_id` references `PaymentEntity.id`. Deleting an entity cascades to delete its risks
  (enforced in the API layer, not a DB-level `ON DELETE CASCADE`, so the delete is atomic within a single
  request — see `delete_entity` in `backend/app.py`).
- The systemic-risk dependency graph (`DEPENDENCY_GRAPH` in `backend/app.py`) is a separate, hand-curated
  mapping of `entity_id → [entity_id, ...]` representing shared infrastructure dependencies. It is not
  stored in the database; it reflects publicly understood architectural relationships and can be extended
  as new entities are added.
