# Risk Assessment

The full DREAD-scored risk register is generated live by the platform's DREAD engine
(`backend/dread.py`) and is queryable via `GET /api/risks` (with filtering/sorting) or exportable as CSV
via `GET /api/risks/export/csv`. See `../reports/report.md` Section 13 for the narrative DREAD assessment
summary and `docs/methodology.md` for the scoring formula and classification thresholds.
