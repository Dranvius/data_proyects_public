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

Product, segment, region and DPD-bucket balances reconcile to the portfolio. The project generator created two Power BI report pages with 19 visuals, checked field bindings and page bounds, and embedded the synthetic CSV. Power BI Desktop rendering, DAX runtime execution, interactive filter verification and conversion to `.pbix` remain pending. The PNG is a Python-rendered preview from reconciled results, not a screenshot of a Power BI report.

Se verificaron seis pruebas de Python, los límites de morosidad, claves crédito-mes únicas y la conciliación de los segmentos. La imagen se generó con los resultados calculados, no con Power BI Desktop. La ejecución visual y guardado como `.pbix` quedan pendientes.

