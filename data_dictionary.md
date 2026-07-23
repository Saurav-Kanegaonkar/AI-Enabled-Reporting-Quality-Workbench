# Data Dictionary

| Table | Grain | Key fields | Purpose |
|---|---|---|---|
| `client_engagements.csv` | One client engagement | `client_id`, `engagement_tier` | Engagement and delivery context. |
| `report_catalog.csv` | One reporting product | `report_id`, `report_name` | Report owner, cadence, and modeled source. |
| `refresh_events.csv` | One report refresh | `refresh_id`, `report_id`, `client_id`, `cycle_date` | Scheduled and actual refresh timestamps, status, and duration. |
| `quality_checks.csv` | One source quality check | `check_id`, `refresh_id`, `source_system` | Source rows, reconciled rows, exception counts, and owner. |
| `report_usage.csv` | One viewer/session event | `usage_id`, `report_id`, `client_id`, `viewed_at` | Report usage and interaction depth. |

All records are synthetic. `reconciliation_rate` is calculated as reconciled rows divided by source rows. A refresh is late when the actual completion time is more than 30 minutes after the scheduled time.
