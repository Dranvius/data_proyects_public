# Credit Portfolio Intelligence / Inteligencia de cartera crediticia

**AI-assisted portfolio learning case for Alexis Linares. All loan records are synthetic; this is not a real bank, loan decision model, financial advice, or independent employment experience.**

![Actual Power BI Desktop overview](powerbi-overview-real.png)

**Validated native report / Informe nativo validado:** [Download CreditPortfolio.pbix](powerbi/CreditPortfolio.pbix) · [Segmentation page](powerbi-segments-real.png) · [Filter verification](powerbi-filter-real.png). All records are simulated.

Executed checks and verified figures: [VALIDATION.md](VALIDATION.md). / Pruebas ejecutadas y cifras verificadas: [VALIDATION.md](VALIDATION.md).

## English
This case asks: How did outstanding principal and portfolio at risk evolve during January–June 2025, and which product, region or synthetic risk segment accounts for delinquency exposure? The dataset is a reproducible fixed-seed simulation of 480 loans observed at six month-ends (2,880 loan-month snapshots). No personal names, accounts or real bank records are used.

### Metrics and grain
* Outstanding balance: remaining synthetic principal at one month-end. Do not sum monthly balances across time.
* PAR30: outstanding balance on loans with at least 30 days past due divided by total outstanding principal; PAR90 uses 90 days. These are exposure measures, not unpaid installment amounts, PD, expected loss or regulatory NPL definitions.
* Delinquent loan rate: count of active loans with 30+ DPD divided by active loans. Count and balance rates have different denominators.
* Risk segment is assigned by the simulator; the higher simulated risk transitions are an assumption, not a causal discovery or a production credit model. Balances use a simplified principal repayment scenario, not amortized interest calculations.

### Reproduce
1. `python generate_analyze.py` generates CSV snapshots and summaries, validates unique loan-month keys and reconciles every latest-month category to portfolio totals.
2. `python -m unittest -v` checks uniqueness, deterministic generation, DPD boundaries, weighted rates, reconciliation and empty population.
3. `python build_powerbi.py` creates the editable PBIP model with embedded synthetic CSV, DAX measures and report definition. Open `powerbi/CreditPortfolio.pbip` in Power BI Desktop, refresh, compare cards with `reports/summary.json` and test slicers. These steps were executed successfully, with both pages rendered and Auto loan filtering reconciled. The standalone PBIX is included.
4. Optional: `python build_preview.py` with Pillow renders the Python analysis image from the actual CSV-derived JSON; it is not a Power BI screenshot.

## Español
El caso analiza la evolución de los saldos de cartera y la exposición en mora durante enero–junio de 2025, desglosada por producto, región y segmento de riesgo simulado. Dataset de 480 créditos ficticios en seis cierres mensuales (2.880 observaciones crédito-mes). No usa información personal ni bancaria real.

### Definiciones y granularidad
* Saldo de cartera: capital pendiente en un cierre mensual. No debe sumarse entre meses.
* PAR30: saldo de créditos con 30 o más días de mora dividido por saldo total; PAR90 utiliza 90 días. No equivale a cuotas vencidas, probabilidad de incumplimiento, pérdida esperada o definición regulatoria de cartera vencida.
* Tasa de créditos en mora: número de créditos activos con 30+ DPD sobre el total de créditos activos.
* Los segmentos de riesgo y el comportamiento de pago son supuestos del simulador, no conclusiones causales. El saldo usa un esquema simplificado de repago de capital, sin cálculo de interés amortizado.

Ejecuta los comandos anteriores para generar, validar y explorar los datos. El informe fuente de Power BI incluye medidas al último cierre visible para evitar doble conteo y dos páginas para análisis general y segmentación. Se comprobó la actualización, visualización, medidas DAX y filtro de producto en Power BI Desktop. El archivo PBIX nativo y las capturas reales están disponibles arriba.

## Interview guide / Guía de entrevista
1. Distinguish a loan-month snapshot from a transaction / Distingue un cierre crédito-mes de una transacción.
2. Compare PAR30 by balance with delinquent-loan count rate / Compara PAR30 ponderado por saldo con la tasa por número de créditos.
3. Explain why months must not be summed / Explica por qué no se suman saldos mensuales.
4. Filter by product and risk segment and reconcile balances / Filtra por producto y segmento, y concilia los saldos.
5. Discuss limitations before any real lending decision / Explica las limitaciones antes de cualquier decisión crediticia real.
