# Digital Payment Ecosystem Security Assessment
### A STRIDE and DREAD-Based Security Assessment Framework for India's Digital Payment Applications, Gateways, APIs, and Payment Infrastructure

---

## 1. Abstract

India's digital payment ecosystem has grown into one of the largest and most interconnected real-time
retail payment networks in the world, anchored by the Unified Payments Interface (UPI) and supported by a
layered set of consumer applications, payment gateways, sponsor banks, and merchant integrations. This
report presents a structured, defensive security assessment of that ecosystem using two complementary
methodologies — STRIDE threat categorization and DREAD risk scoring — applied consistently across six
architectural layers: user/device, payment application, API/gateway, PSP/bank, payment infrastructure, and
merchant/recipient. The assessment is implemented as a runnable, extensible platform with a seeded Payment
Entity Database, a real DREAD scoring engine, a risk register, framework mappings to RBI guidance and the
OWASP API Security Top 10, and a systemic risk model capturing shared-infrastructure dependencies. All
findings are drawn from publicly available documentation and are tagged with a confidence rating to
separate authoritative evidence from generalized research hypotheses; no real payment platform was
scanned, tested, or attacked in producing this work.

## 2. Introduction

Digital payments in India have moved from a niche convenience to critical national infrastructure in the
span of roughly a decade, driven primarily by UPI's real-time, interoperable account-to-account model.
That growth has concentrated enormous transaction volume and systemic importance into a relatively small
set of shared components: the NPCI switch, a handful of sponsor banks, and a small number of large
third-party application providers (TPAPs). A security weakness or availability incident anywhere in that
shared core has outsized, ecosystem-wide consequences compared to a single-application vulnerability.
This report treats the ecosystem as a connected system rather than a set of independent products, and
asks not only "what could go wrong within a given app or gateway" but "what happens when the same
dependency is shared by many of them at once."

## 3. Indian Digital Payment Ecosystem

The ecosystem modeled in this assessment spans:

- **Payment infrastructure / rails**, operated by NPCI or RBI: UPI, IMPS, NEFT, RTGS, BBPS, NETC/FASTag.
- **Consumer payment applications**: Paytm, PhonePe, Google Pay, BHIM, Amazon Pay, POP, CRED, MobiKwik.
- **Payment gateways / technology providers**: Razorpay, Cashfree, PayU, BillDesk, CCAvenue, Juspay.
- **Banking/PSP layer**: represented generically rather than auditing individual banks.
- **Merchant layer**: checkout integrations, webhooks, API keys, dashboards.
- **User/device layer**: mobile devices, credentials, sessions, and authorization flows.

The full, extensible entity list lives in the Payment Entity Database (`data/entities.json` / the Entity
Explorer view) and is not limited to the companies named above — new entities can be added at any time
using the same schema.

## 4. Payment Infrastructure

UPI is the central real-time account-to-account rail underpinning nearly every consumer app assessed here.
IMPS predates UPI and remains an alternate/underlying settlement path. NEFT and RTGS are RBI-operated,
bank-centric rails for deferred-net and high-value real-time settlement respectively, with a different
risk profile (lower real-time fraud surface, higher per-transaction value impact). BBPS provides
interoperable bill-payment connectivity across many billers and operating units, and NETC/FASTag applies
similar rail logic to RFID-based toll collection. All six are treated as directly subject to RBI's cyber
resilience requirements for payment system operators.

## 5. Payment Applications

Consumer-facing UPI apps differ meaningfully in role even where their surface functionality looks similar:
BHIM is operated directly by NPCI, the rail owner itself; PhonePe and Google Pay are large third-party
providers (TPAPs) built on partner-bank PSP integrations; Paytm, Amazon Pay, and MobiKwik combine UPI with
wallet/PPI issuance, adding RBI PPI obligations on top of TPAP status; CRED and POP represent narrower or
newer entrants with correspondingly less independent public documentation. This assessment does not assume
uniform architecture across these apps — each entity record captures its own documented role,
technologies, and regulatory posture.

## 6. Payment Gateways

Razorpay, Cashfree, PayU, BillDesk, and CCAvenue are merchant-facing payment aggregators/gateways directly
subject to RBI's PA-PG guidelines. Juspay occupies a different position as an orchestration/technology
layer sitting beneath multiple merchants and, per public documentation, some bank-side checkout flows —
which is precisely why it appears as a high-dependent-count node in the systemic risk model (Section 20)
rather than being assessed purely as a single merchant-facing product.

## 7. Payment APIs

API-layer risk is treated as the strongest and most detailed part of this assessment, per the project's
own scoping. Findings here are mapped against the OWASP API Security Top 10 (2023) and cover
authentication, authorization (including broken object-level and function-level authorization), API key
exposure, session management, rate limiting, replay risk, webhook/callback validation, signature
verification, idempotency, and error handling/logging. See Section 14 for the full API security treatment.

## 8. Threat Landscape

The threat landscape spans social-engineering-driven fraud at the user/device layer (UPI collect-request
abuse, QR tampering, OTP interception, fake apps), integration-quality risk at the API/gateway and
merchant layers (missing webhook verification, API key leakage, broken authorization), and availability/
concentration risk at the infrastructure and PSP/bank layers, where a small number of shared components
support a very large share of ecosystem traffic.

## 9. Research Objectives

1. Model cybersecurity risk consistently across every layer of India's digital payment ecosystem using a
   single, repeatable methodology.
2. Distinguish direct regulatory applicability from ecosystem-level relevance when mapping to RBI
   guidance.
3. Separate hypothetical/generalized findings from those backed by specific public evidence, via an
   explicit confidence rating.
4. Quantify systemic risk — the risk created by shared dependencies — separately from any single entity's
   individual risk profile.
5. Produce a runnable, extensible platform rather than a static document, so the methodology can be
   applied to new entities as the ecosystem evolves.

## 10. Research Questions

1. What are the major cybersecurity threats across India's digital payment ecosystem?
2. How do threats differ between payment applications, gateways, and underlying payment infrastructure?
3. Which threats receive the highest DREAD scores?
4. Which STRIDE categories dominate the digital payment ecosystem?
5. What API security risks are most relevant to payment systems?
6. How do authentication and authorization risks differ across payment platforms?
7. What systemic risks emerge from shared payment infrastructure?
8. How applicable are RBI cybersecurity principles across different payment ecosystem layers?
9. What security controls can improve cyber resilience across India's digital payment ecosystem?

Sections 12–24 answer these in turn using the platform's own risk register output; the exact current
figures are also available live from `/api/dashboard/summary` and the dashboard, since the register is
designed to grow as entities and findings are added.

## 11. Methodology

See `docs/methodology.md` for the full methodology; summarized here:

- **STRIDE** classifies each threat by attacker objective (Spoofing, Tampering, Repudiation, Information
  Disclosure, Denial of Service, Elevation of Privilege).
- **DREAD** scores each threat 1–10 on five components (Damage, Reproducibility, Exploitability, Affected
  Users, Discoverability), averaged into a single score, classified Low/Medium/High/Critical against
  configurable thresholds.
- **Confidence rating** (High/Medium/Low) separately tracks evidentiary strength.
- **Framework mapping** attaches each finding to relevant RBI, OWASP API Top 10, and/or NIST CSF
  references.
- Findings are recorded in a structured risk register with full CRUD support in the platform itself.

## 12. STRIDE Threat Modelling

Each of the seeded 34 threats is assigned exactly one primary STRIDE category (see Threat Model view). At
seed time, **Spoofing** is the most frequently represented category, driven largely by user/device- and
application-layer social-engineering and impersonation scenarios (fake collect requests, QR tampering,
lookalike apps, SIM-swap-enabled account takeover) — reflecting the pattern that, for a real-time
push-payment system like UPI, tricking the legitimate user or system into believing a request is
legitimate is generally a lower-effort attack path than defeating cryptographic controls directly.
Tampering and Information Disclosure follow, concentrated at the API/gateway and merchant layers, where
integration-quality issues (missing signature checks, hash-verification misimplementation, excessive data
exposure) are well-documented industry-wide patterns.

## 13. DREAD Risk Assessment

The DREAD engine computes every score live from its five inputs rather than storing a static value (see
`backend/dread.py` and `tests/test_dread.py`). Across the seeded register, average DREAD sits in the
Medium-to-High band, with the single highest-scoring entry being the UPI central switch availability
scenario (Section 20) — reflecting that, while a full national-switch outage is neither easily reproducible
nor trivially exploitable, its damage potential and affected-user count are both at the ceiling of the
scale. This illustrates a general property of the DREAD model applied to shared infrastructure: low
likelihood does not suppress a high score when blast radius is large enough.

## 14. API Security Assessment

API-layer findings (Section 7) are mapped to the OWASP API Security Top 10 (2023) throughout the register,
covering: broken object-level authorization on order/payment lookups (API1), broken authentication via
missing/weak webhook signature verification (API2), broken object-property-level authorization in
multi-service apps (API3), unrestricted resource consumption via insufficient rate limiting (API4), broken
function-level authorization on refund and merchant-dashboard actions (API5), unrestricted access to
sensitive business flows via unauthenticated webhook receivers (API6), and security misconfiguration in
legacy endpoints and merchant-managed key material (API8). Payment-specific concerns layered on top of the
generic API taxonomy include payment status verification, idempotency handling for duplicate transaction
prevention, and card/UPI token replay risk.

## 15. Authentication & Authorization

Authentication risk concentrates at the user/device layer: OTP interception via SMS-reading malware,
SIM-swap-enabled re-registration, and session/credential compromise on rooted or compromised devices are
all represented, mapped to RBI's Additional Factor of Authentication (AFA) guidance. Authorization risk
concentrates at the API/gateway and merchant layers: broken object-level authorization on payment lookups,
broken function-level authorization on refund and dashboard actions, and payout-API misuse via leaked API
keys. The two risk families are treated separately in the register because their mitigations differ
substantially — device-and-channel hardening for authentication, versus server-side access-control
enforcement for authorization.

## 16. Transaction Security

Transaction-integrity findings include webhook spoofing due to missing signature verification, hash/salt
scheme misimplementation, duplicate transaction processing from missing idempotency controls, and
transaction/order-ID enumeration. The consistent mitigation theme across these findings is: never trust a
client-supplied or client-redirected status as authoritative — always re-verify transaction status
server-to-server against the gateway's own API before taking an irreversible action like order fulfilment.

## 17. Fraud & Abuse Risks

Fraud-pattern findings center on the user/device and merchant layers: UPI collect-request social
engineering, QR code tampering/substitution, fake/lookalike app impersonation, and unauthorized refund
initiation. These are consistently the highest-reproducibility, highest-discoverability findings in the
register (they rely on well-known, low-technical-barrier social-engineering patterns already documented
in CERT-In and NPCI public advisories), which is reflected in their DREAD component scores.

## 18. Third-Party Risk

Third-party risk appears at the PSP/bank layer (outsourced IT services, per RBI's Master Direction on
Outsourcing) and at the merchant layer (dependency on gateway-provided signature verification being
correctly implemented). It also appears structurally in the systemic risk model, where Juspay's
orchestration role beneath multiple merchants and gateways is treated as a concentrated third-party
dependency in its own right (Section 20).

## 19. Supply Chain Risk

Supply-chain-adjacent findings include vendor/outsourcing risk at the bank/PSP layer and the general
software-dependency concentration captured by the systemic risk model. This assessment does not attempt to
audit any specific vendor's software supply chain, since that information is not publicly available for
the entities modeled here; it flags the risk category and its regulatory anchor (RBI-OUTSOURCING) rather
than asserting a specific compromised dependency.

## 20. Systemic Risk

Systemic risk is computed separately from individual entity risk (`/api/systemic-risk`), by weighting each
shared dependency's own average DREAD score by how many distinct ecosystem entities rely on it. The
generic PSP/Bank layer is the highest-dependent-count node (nearly every consumer app and gateway in the
register ultimately relies on a sponsor bank), followed by the UPI rail itself and, on the gateway side,
Juspay's orchestration layer. The resulting systemic risk score is intentionally reported alongside, not
blended into, individual entity DREAD scores, so a reader can see both "how risky is this specific
component" and "how much of the ecosystem would be affected if it failed."

## 21. RBI Framework Mapping

See `docs/rbi-mapping.md` for the full Direct-vs-Reference/Relevance breakdown. In summary: banks/PSPs and
NPCI-operated rails carry direct RBI cyber-resilience obligations; licensed Payment Aggregators/Gateways
and PPI issuers carry direct obligations under their respective RBI frameworks; TPAPs and pure technology
providers are marked Reference/Relevance, since they are governed primarily by NPCI's TPAP rules and
inherit ecosystem-level RBI influence through their sponsor-bank relationships rather than being directly
RBI-licensed themselves for that specific requirement.

## 22. OWASP Mapping

The OWASP API Security Top 10 (2023) mapping (Section 14) is used specifically for API-layer findings, and
OWASP ASVS is referenced as a general application-security control baseline rather than driving specific
findings, per the project's own instruction to keep secondary frameworks from overshadowing STRIDE/DREAD.

## 23. Comparative Analysis

The Comparison view (`/api/compare`) allows selecting any set of entities to compare threat counts by
severity and average DREAD score, explicitly labeled as "a research assessment based on publicly available
information and modeled threat scenarios" rather than an objective security ranking — entities with more
public documentation will naturally accumulate more (and more specific) findings, which is a research-depth
artifact, not a security-posture claim.

## 24. Risk Prioritization

Prioritization in this assessment follows DREAD score first, then confidence rating: a High-confidence
High/Critical finding (e.g. webhook spoofing from missing signature verification, or UPI collect-request
social engineering) warrants nearer-term attention than a Low-confidence Critical finding, since the latter
is explicitly a research hypothesis pending better public evidence. The Risk Register view supports sorting
and filtering by both dimensions together.

## 25. Recommendations

Grouped by domain, drawn directly from the `recommended_controls` field of each risk-register entry:

- **Application Security** — root/jailbreak detection, device binding, app-store lookalike monitoring.
- **API Security** — object- and function-level authorization enforcement, non-guessable identifiers,
  scoped API keys, mandatory idempotency keys.
- **Authentication** — reduced reliance on SMS OTP in favor of app-based push authentication, device
  binding independent of SIM, anomaly detection on re-registration.
- **Authorization** — granular RBAC on merchant dashboards, maker-checker approval for high-value refunds
  and payouts.
- **Transaction Security** — server-side status re-verification rather than trusting client-redirected
  responses, mandatory webhook signature verification.
- **Fraud Detection** — collect-vs-pay UI clarity, transaction risk scoring, card-testing/OTP-bombing
  detection heuristics.
- **Monitoring & Logging** — standardized cross-bank audit trail formats, anomaly detection on privileged
  dashboard actions.
- **Incident Response** — published incident transparency reports for high-volume TPAPs and orchestration
  providers.
- **Third-Party Risk** — vendor security assessments and contractual audit rights per RBI's outsourcing
  guidance.
- **Supply Chain Security** — secrets scanning in CI/CD, dependency diversification for large merchants
  relying on a single orchestration layer.
- **Privacy** — data minimization in API responses, encryption at rest for wallet/KYC stores.
- **Cyber Resilience** — multi-bank routing redundancy for high-volume TPAPs, NPCI-level circuit breakers.
- **Governance** — mandatory security certification and re-certification for BBPS operating units and
  newer TPAPs.
- **Policy** — continued alignment between NPCI's TPAP rules and RBI's bank-facing cyber resilience
  requirements as ecosystem concentration grows.

## 26. Cyber Resilience

Cyber resilience findings emphasize redundancy at concentration points: multi-bank PSP arrangements for
large TPAPs, contractual SLAs and dependency diversification for merchants relying on a shared
orchestration layer, and continued investment in NPCI switch redundancy given the ceiling-level damage and
affected-user scores associated with a central-switch availability incident.

## 27. Policy Implications

The clearest ecosystem-level policy implication surfaced by this assessment is the growing importance of
treating **concentration risk** — not just individual-company risk — as a first-class regulatory concern:
a small number of sponsor banks, the NPCI switch, and (on the gateway side) a small number of orchestration
providers now sit underneath a very large share of total ecosystem transaction volume. RBI's Cyber
Resilience and Payment Security Requirements for Payment System Operators already targets NPCI-operated
rails directly; the systemic risk model in this platform suggests continued attention to how equivalently
resilient the shared bank/PSP and orchestration layers are, given how many otherwise-independent apps and
gateways depend on them simultaneously.

## 28. Limitations

See `docs/limitations.md` for the full treatment. Key points: findings are drawn from public sources only
and are not independently verified against real systems; documentation depth varies significantly by
entity size and age; the systemic-risk dependency graph is a reasonable public approximation, not
confirmed internal architecture; and this platform does not substitute for a real security audit or
penetration test.

## 29. Future Work

See `docs/limitations.md` "Future work" section: expanding entity coverage as documentation permits,
historical trend tracking for risk-register entries, a more granular multi-bank-aware systemic risk model,
and authenticated multi-user support for collaborative research use.

## 30. Conclusion

Applying STRIDE and DREAD consistently across all six layers of India's digital payment ecosystem — rather
than auditing a handful of companies in isolation — surfaces two distinct but complementary pictures of
risk: a large number of well-documented, individually moderate-severity findings concentrated at the
API/gateway and merchant layers (mostly integration-quality issues with established mitigations), and a
smaller number of very high-impact, low-likelihood findings concentrated at the shared infrastructure and
PSP/bank layers (where the risk comes from concentration and blast radius rather than ease of exploitation).
Neither picture is complete without the other, which is the core justification for scoring systemic risk
separately from individual entity risk throughout this platform.

## 31. References

See `data/sources.json` and the Sources view in the dashboard for the complete, structured source list
(28 sources spanning RBI, NPCI, OWASP, NIST, CERT-In, and official company/documentation sources), each
linked to the specific entity and finding it supports.
