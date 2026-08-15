# Limitations

- **No independent verification against real systems.** Every finding is derived from public
  documentation, regulator guidance, or generalized industry risk patterns — not from testing any real
  application, API, or infrastructure component. The confidence rating on each finding exists specifically
  to flag this: Low-confidence items are explicitly conceptual/hypothetical, not confirmed.
- **Uneven public documentation depth.** Large, established entities (e.g. UPI, major TPAPs, major
  gateways) have far more public documentation than newer or smaller entrants (e.g. POP), so the risk
  register naturally reflects more (and more specific) findings for well-documented entities. A higher
  threat count for one entity versus another should not be read as a claim that it is less secure — see
  the disclaimer surfaced in the Comparison view.
- **Systemic risk model is a simplification.** The `DEPENDENCY_GRAPH` in `backend/app.py` encodes a
  reasonable, publicly-understood approximation of ecosystem dependencies (e.g. "most TPAPs route through
  UPI and a sponsor bank"), not each company's actual, possibly multi-bank or dynamically routed,
  infrastructure.
- **RBI applicability marking is a research aid, not a compliance determination.** See
  `docs/rbi-mapping.md`.
- **Scoring is inherently subjective.** DREAD component values (1–10) were assigned based on the research
  team's judgment given the available public information; they are configurable and open to reasonable
  disagreement, which is why the threshold and formula are both centralized and adjustable in
  `backend/dread.py` rather than hard-coded per finding.
- **Not a penetration test, audit, or certification.** This platform does not substitute for a real
  security audit, and no output from it should be treated as evidence of an actual vulnerability in any
  named company's systems.

## Future work

- Extend the entity database with additional payment infrastructure (e.g. card networks, cross-border
  rail integrations) as public documentation permits.
- Add historical trend tracking for risk-register entries (score changes over time) rather than a single
  point-in-time snapshot.
- Add a more granular systemic-risk model that accounts for multi-bank redundancy where publicly
  documented.
- Add authenticated multi-user support (see `docs/security-considerations.md`) for collaborative research
  use.
