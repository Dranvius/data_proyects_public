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

Python validation rejected duplicate order lines, an impossible date, an unknown customer, and a negative quantity. Independent reconciliation: net sales minus cost equals gross profit. The PostgreSQL SQL and container configuration are included. The local Docker engine was unavailable, so the live database load, PostgreSQL syntax/runtime and two-run warehouse idempotency have not been executed or claimed as verified. Follow the README in an available Docker environment to complete integration verification.

Se generaron las fuentes y pasaron las cinco pruebas unitarias. La ejecución en seco de Python comprobó los conteos y los importes anteriores. El motor Docker no estaba disponible; queda pendiente ejecutar la carga real en PostgreSQL y verificar la idempotencia mediante dos corridas del pipeline.

