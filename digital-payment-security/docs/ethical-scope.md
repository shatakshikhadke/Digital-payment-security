# Ethical Scope

This is a **defensive research project**. The following are explicitly out of scope and were not done in
producing this platform or its seeded content:

- Scanning real payment platforms
- Attacking real payment gateways
- Exploiting payment APIs
- Attempting account takeover
- Attempting transaction manipulation
- Obtaining credentials
- Bypassing authentication
- Performing unauthorized testing of any kind against a real system

All security assessment content is based on public documentation, published architecture information,
public research, security advisories, threat modeling, and defensive analysis.

Where the project demonstrates a concept concretely (e.g. webhook signature verification), it does so
against a **local mock payment API** (`mock-payment-api/`) that has no relationship to any real payment
provider, processes no real money, and stores no real user data — see
`docs/security-considerations.md` for its isolation guarantees.

Findings that could be read as describing a specific company's vulnerability are consistently framed as
**potential risk / threat scenario / security consideration / assessment hypothesis**, and are tagged with
a confidence rating (`docs/methodology.md`) so hypothetical findings are never presented as confirmed
vulnerabilities.
