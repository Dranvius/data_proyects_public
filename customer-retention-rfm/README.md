# Customer Retention & RFM Intelligence / Retención y segmentación de clientes

**AI-assisted portfolio learning case for Alexis Linares. All records are simulated; no real customer information or independent professional experience is asserted.**

![Rendered analysis](portfolio-preview.png)

## English

How many customers purchase again, how does monthly activity differ across acquisition cohorts, and which customer segments merit further investigation? This reproducible project generates 600 fictional customers and 2,803 completed orders from January–June 2025. Python generates data, SQLite SQL implements customer metrics, RFM (recency, frequency, monetary value), cohort retention and monthly reporting; Python renders the results. No external database or credentials required.

**Executed results:** 600 customers, 2,803 orders, COP 692,190,000 in synthetic sales, 526 repeat purchasers (87.67%). The 228 Champions account for COP 439,848,000; 51 At risk and 46 Dormant customers form an illustrative investigation queue. These are simulated patterns, not marketing performance or predictions.

### Reproduce

```sh
python analysis.py
python -m unittest -v
pip install -r requirements.txt
python build_preview.py
```

The first two commands require only Python's standard library. Seven tests passed, including independent Python reconciliation of SQL totals and all cohort cells, unique order IDs, boundary dates, segment partitioning, observed zeros and immature periods. The preview is generated from executed results, not a screenshot of Power BI.

### Method and limitations

- `data/orders.csv`: one completed order per row; order ID, pseudonymous fictional customer ID, ISO date and positive synthetic order value in COP. No refunds, costs, taxes or contacts are modeled.
- Repeat purchase rate = distinct customers with at least two orders / distinct purchasers in the six-month window. Multiple orders in one month count; it is not the same as cohort retention.
- Cohort = first observed purchase month; monthly retention = distinct cohort purchasers active in month M / original cohort size. M0 is 100% by construction; skipped months do not prevent later reactivation. Missing future cells are not zero. First observed purchase is treated as acquisition in the simulator, unlike truncated real-world histories.
- RFM as of July 1: recency = days since last purchase, frequency = completed orders, monetary value = sum of order value. Rules are exclusive in priority order: dormant >90 days; at risk >60 days; champions ≥5 orders and ≥COP 1M; repeat ≥2 orders; new/one-time otherwise. Thresholds are illustrative, not predictive; later cohorts have less opportunity to accumulate spend.
- `reports/rfm.csv` is a customer-grain analytical table; `segments.csv`, `cohorts.csv` and `monthly.csv` expose grouped reporting outputs. Do not sum monthly unique purchasers across months.

## Español

Caso de aprendizaje asistido por IA para analizar recompra, retención mensual por cohortes y segmentación RFM. Se simulan 600 clientes y 2.803 pedidos entre enero y junio de 2025. Python genera datos reproducibles; SQLite y SQL calculan indicadores, segmentan clientes y producen tablas para reportería. La imagen se construye con los resultados ejecutados.

**Resultados simulados:** $692.190.000 COP en ventas, 526 clientes recurrentes (87,67 %) y 228 clientes Champions. Hay 51 clientes en riesgo y 46 inactivos según reglas ilustrativas, no un modelo de predicción. Se aprobaron siete pruebas automatizadas, incluyendo conciliación independiente de SQL con Python.

- Recompra: proporción de clientes con al menos dos pedidos en la ventana observada, aunque sean del mismo mes.
- Retención: clientes de una cohorte con compra en el mes relativo dividido por el tamaño original. Los meses futuros no observados no cuentan como cero.
- RFM: recencia en días desde la última compra al 1 de julio, frecuencia de pedidos y valor monetario acumulado. Reglas de segmentación descritas arriba y en `queries.sql`. No se usan datos reales ni se afirma impacto comercial.
- Reproduce el análisis con los cuatro comandos anteriores; `reports/` contiene tablas CSV listas para explorar o importar a una herramienta BI.

### Interview practice / Preparación de entrevista

1. Explain repeat purchase vs. monthly retention / Diferenciar recompra y retención mensual.
2. Trace one cohort cell to orders and its denominator / Rastrear una celda hasta pedidos y denominador.
3. Discuss maturity bias and business-defined RFM thresholds / Explicar madurez de cohortes y umbrales.
4. Propose a randomized retention experiment without claiming causal impact from these data / Proponer un experimento sin atribuir causalidad a la simulación.

