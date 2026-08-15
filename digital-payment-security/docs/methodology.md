# Methodology

## Research methodology

All entity and threat content is derived from:

- Official regulator and rail-operator documentation (RBI, NPCI, CERT-In).
- Official company websites and public developer documentation (e.g. gateway webhook docs).
- Established security-standards bodies (OWASP API Security Top 10, OWASP ASVS, NIST CSF 2.0).
- Generalized, industry-wide risk patterns for the relevant category of system (e.g. "webhook signature
  verification is commonly missing on merchant-side integrations" is a documented pattern across the
  payments industry generally, not a claim about a specific company's code).

No entity was scanned, probed, or tested to produce this data. Every source is recorded in
`data/sources.json` / the `Sources` view, and every threat entry cites the source it draws from.

## STRIDE threat modeling

Every threat in the risk register is classified under one STRIDE category:

| Category | Concern |
|---|---|
| Spoofing | Impersonating a user, app, merchant, or system component |
| Tampering | Unauthorized modification of data or transaction state |
| Repudiation | Inability to prove an action occurred (or denial that it did) |
| Information Disclosure | Exposure of data to unauthorized parties |
| Denial of Service | Degrading or blocking legitimate availability |
| Elevation of Privilege | Gaining capabilities beyond what was authorized |

Each threat entry follows a consistent structure: **Entity → Component → Threat → STRIDE Category →
Asset → Impact → DREAD Score → Risk Level → Mitigation** (see the Threat Model view in the dashboard, or
`research/threat-models/`).

## DREAD risk scoring

```
DREAD Score = (Damage + Reproducibility + Exploitability + Affected Users + Discoverability) / 5
```

Each component is scored 1–10. The engine (`backend/dread.py`) validates every input is within range and
computes the score directly — no threat is ever assigned a risk level without going through this
calculation.

**Classification (configurable via `RISK_THRESHOLDS` in `backend/dread.py`):**

| Score Range | Level |
|---|---|
| 1.0 – 3.0 | Low |
| 3.1 – 5.0 | Medium |
| 5.1 – 7.0 | High |
| 7.1 – 10.0 | Critical |

## Confidence rating

Every finding also carries a confidence rating, independent of its DREAD score, so severity and
evidentiary strength are never conflated:

- **High** — supported by authoritative public evidence (official documentation, regulator guidance, or a
  well-established, widely-reported industry pattern).
- **Medium** — supported by reasonable public information but not independently verified for this specific
  entity.
- **Low** — a research hypothesis or conceptual threat scenario, generalized from the category of system
  rather than confirmed for the named entity.

This is the mechanism that keeps hypothetical or generalized threats from being presented as confirmed
vulnerabilities of any specific company — see `docs/limitations.md`.

## Framework mapping approach

- **RBI** — every control is tagged `Direct` (the entity is directly subject to that RBI requirement,
  e.g. a licensed Payment Aggregator or a bank) or `Reference/Relevance` (the entity is not itself
  directly licensed under that requirement, but operates within an ecosystem shaped by RBI/NPCI rules
  applicable to its partner banks/PSPs). See `docs/rbi-mapping.md`.
- **OWASP API Security Top 10 (2023)** — used to classify API-layer risks specifically.
- **NIST CSF 2.0** — used at the function level (Govern/Identify/Protect/Detect/Respond/Recover) for
  broader cyber-resilience framing; kept secondary to STRIDE/DREAD per the project's own scoping.
