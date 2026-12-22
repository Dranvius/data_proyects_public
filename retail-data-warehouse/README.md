# Retail Data Warehouse & ETL Pipeline / Almacén de datos y ETL

**AI-assisted portfolio learning case for Alexis Linares. Synthetic ERP/CRM data; not client work or a claim of independent professional experience.**

![Implemented architecture](architecture.png)

Validation: see [VALIDATION.md](VALIDATION.md) for five unit tests, dry-run reconciliation, and two successful live PostgreSQL 17.12 loads. The database retained exactly 1,000 unique fact lines across both runs.

Validación: consulta [VALIDATION.md](VALIDATION.md) para conocer cinco pruebas unitarias y dos cargas reales exitosas en PostgreSQL 17.12 (1.000 líneas únicas sin duplicar).

![Live query evidence](postgresql-validation.png)

## English

**Goal:** consolidate sales from an ERP with customer data from a CRM into a PostgreSQL dimensional warehouse suitable for reporting. One fact row represents an order line (order_id, line_id). The source has 1,004 order rows: 1,000 valid and four deliberate defects (duplicate, invalid date, missing customer, negative quantity). Customer IDs are fictional; no real PII is used.

### Architecture

- Bronze: immutable raw JSON records per run, including rejected rows and source dimensions.
- Silver: typed customer, product and order tables. Python checks keys, dates, quantities, discount ranges, and referential integrity; rejected rows are recorded separately.
- Gold: fact_sales plus date, customer and product dimensions with stable surrogate keys. Type 1 descriptive dimension updates; line-level cost and price are snapshots from the source batch. SQL views aggregate monthly/category performance.
- Audit: batch counts, rejects, timestamp, status and reconciliation. A transaction and advisory lock protect the warehouse load. Unique order-line keys and upserts avoid duplicates on repeated batches. This is an incremental upsert, not a deletion-sync or SCD2 implementation.

### Reproduce

```sh
python generate_data.py
python -m unittest -v
python etl.py --dry-run
docker compose -p alexis-retail-dwh up -d postgres
docker compose -p alexis-retail-dwh run --rm --build etl
docker compose -p alexis-retail-dwh run --rm etl
docker compose -p alexis-retail-dwh exec postgres psql -U retail_demo -d retail_dw -c "SELECT count(*) FROM gold.fact_sales;"
```

Use a unique project name and local-only demo credentials. For an existing isolated PostgreSQL database, install `requirements.txt`, set `DATABASE_URL` securely, then run `python etl.py`. Run the pipeline twice in a fresh database, then `python validate_live.py` to assert 1,000 unique lines and two successful runs. PostgreSQL 17.12 was used for the live integration; the default Compose file targets 16. Do not point this demonstration at a production database. Local fixtures may be regenerated; no destructive database cleanup is required.

## Español

**Objetivo:** integrar ventas de un ERP y clientes de un CRM en PostgreSQL con un modelo dimensional para reportería. Una fila de hechos representa una línea de pedido. Hay 1.004 registros simulados de ventas: 1.000 válidos y cuatro defectos intencionales (duplicado, fecha inválida, cliente desconocido y cantidad negativa). No se utiliza información personal real.

### Flujo

- Bronze: registros JSON originales identificados por lote y fuente.
- Silver: validación y tipado en Python, tablas normalizadas de clientes, productos y pedidos; errores enviados a auditoría.
- Gold: modelo estrella con hechos de ventas y dimensiones de fecha, producto y cliente. Actualizaciones tipo 1 y vistas SQL para análisis.
- Auditoría: conteos, rechazos, estado de ejecución y conciliación. La carga es transaccional y usa upserts para que las ejecuciones repetidas no dupliquen hechos. No implementa eliminación por ausencia de una fila ni historial SCD2.

Ejecuta los comandos de reproducción anteriores. El resultado esperado de dos cargas con las mismas fuentes es conservar 1.000 líneas en el almacén y registrar dos ejecuciones en auditoría. Las métricas expresan COP; utilidad bruta equivale a ventas netas menos costo de mercancía y no incluye impuestos, devoluciones ni gastos generales.

## Interview practice / Preparación para entrevista

1. Explain the fact grain and surrogate keys / Explica la granularidad de hechos y las claves sustitutas.
2. Explain why raw and rejected records are retained / Explica por qué se guardan registros originales y rechazados.
3. Rerun the batch and prove that facts are not duplicated / Repite la carga y demuestra la idempotencia.
4. Explain Type 1 versus Type 2 dimension changes / Explica la diferencia entre SCD1 y SCD2.
5. Reconcile fact and staging totals, then execute `sql/03_analysis.sql` / Concilia totales y ejecuta consultas de análisis.
