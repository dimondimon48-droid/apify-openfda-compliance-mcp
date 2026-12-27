# openFDA Recalls, 510(k) Clearances & Adverse Events (MCP-Ready)

Zero-browser (`128 MB` RAM) regulatory intelligence Actor querying official US **openFDA** APIs for biotech, medtech, QA, legal, and AI compliance agents.

## Supported Datasets
- `drug_recalls` — Drug Enforcement Recalls (Class I / II / III)
- `device_recalls` — Medical Device Recalls
- `food_recalls` — Food Enforcement Recalls
- `device_510k` — FDA 510(k) Medical Device Clearances
- `drug_events` — FAERS Drug Adverse Event Reports

## Transparent Pay-Per-Event (PPE) Pricing
| Event | Price | When Charged |
| --- | --- | --- |
| `actor-start` | `$0.001` | Once per run |
| `fda-record` | `$0.003` | Per returned FDA record |
