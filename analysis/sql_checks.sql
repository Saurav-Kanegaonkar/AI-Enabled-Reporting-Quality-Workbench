-- Warehouse/Power BI source-validation companion checks.
SELECT client_id, report_id, cycle_date, scheduled_at, completed_at,
       ROUND((julianday(completed_at) - julianday(scheduled_at)) * 24 * 60, 1) AS minutes_late
FROM refresh_events
WHERE (julianday(completed_at) - julianday(scheduled_at)) * 24 * 60 > 30;

SELECT source_system, SUM(source_rows) AS source_rows, SUM(reconciled_rows) AS reconciled_rows,
       ROUND(1.0 * SUM(reconciled_rows) / SUM(source_rows), 4) AS reconciliation_rate,
       SUM(open_exceptions) AS open_exceptions
FROM quality_checks GROUP BY source_system ORDER BY reconciliation_rate ASC;

SELECT r.refresh_id FROM refresh_events r LEFT JOIN quality_checks q ON q.refresh_id = r.refresh_id WHERE q.check_id IS NULL;
