# Power BI validation / Validación de Power BI

Portfolio learning case with synthetic data / Caso de aprendizaje con datos simulados.

Both report pages rendered after refresh in Power BI Desktop. The original DAX measure name `COGS` collided with the column `cogs` (case insensitive); the measure was renamed to `Total COGS` and the dependent Gross Profit formula updated. Both slicers were cleared after testing.

Ambas páginas se visualizaron tras actualizar en Power BI Desktop. Se corrigió una colisión entre la medida `COGS` y la columna `cogs`: la medida ahora se llama `Total COGS` y se ajustó la fórmula de utilidad bruta. Los filtros se limpiaron después de las pruebas.

Independent reconciliation against `data/sales.csv` / Conciliación independiente contra el CSV (COP):

| Filter / Filtro | Orders / Pedidos | Net sales / Ventas netas | Gross profit / Utilidad bruta | Weighted margin / Margen ponderado |
|---|---:|---:|---:|---:|
| All / Todos | 1,914 | 775,873,250 | 229,391,250 | 29.6% |
| Online | 677 | 275,655,900 | 80,849,900 | 29.3% |
| Online + January / Enero 2025 | 44 | 15,827,350 | 4,578,350 | 28.9% |

Margin = sum of profit / sum of net sales. Results are rounded to one decimal. / Margen = suma de utilidad / suma de ventas netas. Los porcentajes se redondean a un decimal.

## Runtime evidence / Evidencia de ejecución

Native report / Informe nativo: [Retail.pbix](powerbi/Retail.pbix). Exported in Power BI Desktop, refreshed both tables, verified the executive totals (COP 775,873,250 and COP 229,391,250), and saved the populated model. / Exportado en Power BI Desktop, con ambas tablas actualizadas, totales ejecutivos verificados y modelo poblado guardado.

* [Overview / Ventas](powerbi-overview-real.png)
* [Discount analysis / Descuentos](powerbi-discounts-real.png)
* [Online filter / Filtro de canal](powerbi-filter-real.png)
* [Online + January / Filtro combinado](powerbi-month-filter-real.png)

Screenshots are from the actual Power BI Desktop report, not mockups. These checks demonstrate representative report behavior, not a production audit or causal inference. / Capturas del informe real de Power BI Desktop, no maquetas. Las pruebas verifican el comportamiento representativo del informe, no una auditoría de producción ni inferencias causales.
