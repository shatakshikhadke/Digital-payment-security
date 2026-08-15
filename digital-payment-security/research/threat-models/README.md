# Threat Models

Structured STRIDE threat models for every entity are generated live from the risk register and viewable
in the **Threat Model** view of the dashboard, or via `GET /api/risks`. Each entry follows:

```
Entity -> Component -> Threat -> STRIDE Category -> Asset -> Impact -> DREAD Score -> Risk Level -> Mitigation
```

See `docs/methodology.md` for the modeling approach and `../reports/report.md` Section 12 for the
narrative summary of STRIDE category distribution across the ecosystem.
