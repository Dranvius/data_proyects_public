# Validation status / Estado de validación

Generated synthetic fixtures and ran `python -m unittest -v` (5/5 tests passed), plus `python etl.py --dry-run`.

| Control | Result |
|---|---:|
| Source order rows | 1,004 |
| Accepted lines | 1,000 |
| Rejected rows | 4 |
| Net sales (COP) | 656,846,500.00 |
| Cost of goods (COP) | 355,540,000.00 |
| Gross profit (COP) | 301,306,500.00 |

Python validation rejected duplicate order lines, an impossible date, an unknown customer, and a negative quantity. Independent reconciliation: net sales minus cost equals gross profit.

## Live PostgreSQL integration — PASS

Executed twice against an isolated PostgreSQL 17.12 container. Both runs completed successfully. Direct database queries verified 1,000 fact rows and 1,000 distinct order-line keys, 1,004 source rows, 1,000 accepted and 4 rejected per run (8 rejected audit rows across both runs), COP 656,846,500 net sales, COP 355,540,000 cost and COP 301,306,500 gross profit. The monthly reporting view reconciles to the fact table. The default Compose configuration uses PostgreSQL 16; the integration was executed on 17.12, not 16.

Reproducible live verification: after two loads into a fresh isolated database, set DATABASE_URL and run `python validate_live.py`; this checks the facts, audit rows and monthly view and exports [live-validation.json](live-validation.json). Optional `python render_live_validation.py` generates the image using Pillow. The image renders direct SQL query results; it is not a database-client screenshot.

![Actual PostgreSQL results](postgresql-validation.png)

Se generaron las fuentes y pasaron las cinco pruebas unitarias. Además, dos cargas reales en PostgreSQL 17.12 terminaron con éxito; el almacén conservó 1.000 líneas únicas sin duplicados, cuatro rechazos por lote y los importes conciliados. Las consultas de auditoría, hechos y vista mensual están documentadas en el JSON generado directamente desde la base. La configuración predeterminada de Compose utiliza PostgreSQL 16; se probó 17.12.
