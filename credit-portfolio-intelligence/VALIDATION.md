# Validation / Validación

Python generation and six unit tests executed successfully. The following figures are from synthetic snapshot data at 2025-06-30, not real bank records:

| Control | Result |
|---|---:|
| Loan-month snapshots | 2,880 |
| Active loans at June close | 480 |
| Outstanding principal (COP) | 8,140,181,459 |
| PAR30 exposure (COP) | 1,462,972,306 |
| PAR30 weighted rate | 17.97% |
| PAR90 exposure (COP) | 698,861,130 |
| PAR90 weighted rate | 8.59% |
| Delinquent active loans, 30+ DPD | 75 (15.625%) |

Product, segment, region and DPD-bucket balances reconcile to the portfolio. The project generator created two Power BI report pages with 19 visuals, checked field bindings and page bounds, and embedded the synthetic CSV.

## Power BI Desktop live validation — PASS (22 December 2026)

- Opened `powerbi/CreditPortfolio.pbip`, refreshed the imported Snapshots table, and rendered both report pages with actual DAX results. The product and region tables reconcile COP 8,140,181,459 outstanding; product table also reconciles COP 1,462,972,306 PAR30 exposure. Cards show 18.0% PAR30, 8.6% PAR90 and 480 active loans (rounded display). Source reference: `reports/summary.json`.
- Selected Auto loan in the product slicer. Cards changed to 124 loans, 19.8% PAR30 and 10.8% PAR90; the product table showed COP 3,697,784,951 outstanding and COP 731,694,463 PAR30 exposure. These match `reports/products.csv`. Cleared the filter and confirmed the original totals returned.
- Both overview and segmentation pages rendered with data. Saved the unfiltered standalone [CreditPortfolio.pbix](powerbi/CreditPortfolio.pbix) from Power BI Desktop. It contains the synthetic data; no credentials are needed.
- Evidence: [overview](powerbi-overview-real.png), [segmentation](powerbi-segments-real.png), [filtered view](powerbi-filter-real.png). These are actual application screenshots; `portfolio-preview.png` remains the earlier Python-rendered analytical preview.

Se verificaron seis pruebas de Python, límites de mora, claves crédito-mes únicas y conciliación de segmentos. La actualización real en Power BI Desktop renderizó las dos páginas, concilió los saldos y verificó el filtro Auto loan (124 créditos, PAR30 19,8%, PAR90 10,8%). Se guardó el PBIX nativo sin filtros; las capturas auténticas se enlazan arriba. La vista `portfolio-preview.png` es la imagen anterior calculada en Python.
