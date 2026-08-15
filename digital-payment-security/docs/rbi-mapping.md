# RBI Cybersecurity Framework Mapping

RBI does not directly regulate every entity in this ecosystem model the same way. This document, and the
`applicability` field on every mapping in `data/frameworks.json`, distinguishes:

- **Direct** — the entity holds a license or status that makes the RBI requirement directly binding
  (banks, licensed Payment Aggregators/Payment Gateways under the PA-PG framework, PPI issuers, and the
  payment system operators themselves).
- **Reference/Relevance** — the entity is not itself directly licensed under that specific requirement,
  but the ecosystem it operates in is shaped by RBI/NPCI rules that bind its partner banks/PSPs (e.g. a
  UPI TPAP is governed primarily by NPCI's TPAP rules and depends on a sponsor bank that *is* directly
  RBI-regulated).

## Mapped requirement areas

| Code | Requirement | Applicability pattern |
|---|---|---|
| RBI-PA-PG | Guidelines on Regulation of Payment Aggregators and Payment Gateways | Direct for licensed PA/PG entities (Razorpay, Cashfree, PayU, BillDesk, CCAvenue, Paytm's PG arm) |
| RBI-PPI | Master Directions on Prepaid Payment Instruments | Direct for wallet/PPI issuers (Paytm, Amazon Pay, MobiKwik) |
| RBI-CSF-BANKS | Cyber Security Framework in Banks | Direct for the bank/PSP layer |
| RBI-CYBER-RESILIENCE-PSO | Cyber Resilience and Payment Security Requirements for Payment System Operators | Direct for NPCI-operated rails (UPI, IMPS, BBPS, NETC) |
| RBI-AUTH | Additional Factor of Authentication (AFA) guidance | Direct for rails/banks; relevant to all apps built on them |
| RBI-OUTSOURCING | Master Direction on Outsourcing of IT Services | Direct for banks/PSPs and licensed PA/PGs managing vendor relationships |
| RBI-REFERENCE | General ecosystem context | Reference/Relevance for TPAPs and technology providers not directly licensed under the above |

See the **Framework Mapping** view in the dashboard for a live count of how many risk-register entries are
currently mapped to each requirement, and `/api/frameworks/mapping` for the underlying data.

## Important caveat

This mapping is a research aid, not a compliance determination. It should not be read as a legal opinion
on any specific company's regulatory status — consult official RBI notifications and, where relevant, the
entity's own regulatory disclosures for authoritative status.
