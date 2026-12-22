# Retail Sales Intelligence | Inteligencia comercial de ventas

**Portfolio learning case — synthetic data / Proyecto de aprendizaje con datos simulados.** Built with AI assistance for Alexis Linares; not a client engagement or evidence of independent professional experience.

## English
Business question: How do sales, gross profit and margins vary by month, category, region and channel? Where should a commercial team investigate pricing or profitability?

* SQLite: constrained product and order tables, relational join, analytical views, window functions and reconciliation.
* Excel: transaction detail, formula-based KPI summary and trend chart.
* Power BI: [native PBIX](powerbi/Retail.pbix) and editable PBIP project (`powerbi/Retail.pbip`), two report pages, embedded synthetic CSV, date table, measures, theme and reproducible instructions in `powerbi/BUILD.md`. Both pages rendered after refresh in Power BI Desktop; representative filters reconciled against the source CSV. The PBIX was saved with the refreshed data model.

Run `python build_data.py` to regenerate the fixed-seed simulated 2025 dataset and query results. No real customer information is used. Each order is one product line, and order IDs are unique. Prices and costs are COP. Gross profit excludes overhead, taxes and returns. Margin = total gross profit / total net sales, not average line margin. Discounts were randomly generated and must not be interpreted causally.

## Español
Pregunta de negocio: ¿Cómo varían las ventas, utilidad bruta y margen por mes, categoría, región y canal? ¿Dónde conviene investigar precios y rentabilidad?

* SQLite: tablas relacionales de productos y pedidos, validaciones, vistas, funciones ventana y conciliación.
* Excel: detalle de transacciones, indicadores calculados con fórmulas y gráfico de tendencia.
* Power BI: [archivo PBIX nativo](powerbi/Retail.pbix) y proyecto editable PBIP (`powerbi/Retail.pbip`), dos páginas, CSV simulado incorporado, tabla calendario, medidas DAX, tema e instrucciones reproducibles. Ambas páginas se visualizaron después de actualizar en Power BI Desktop y se conciliaron filtros representativos con el CSV. El PBIX se guardó con el modelo de datos actualizado.

Ejecuta `python build_data.py` para recrear los datos simulados de 2025 y los resultados SQL. Cada pedido contiene una línea de producto. Los valores están en COP. La utilidad bruta no incluye impuestos, devoluciones ni gastos operativos. El margen se calcula sobre los totales, no como promedio de porcentajes. Las diferencias por descuento no prueban causalidad.

## Real Power BI screenshots / Capturas reales de Power BI

![Executive sales / Ventas](powerbi-overview-real.png)

![Discount analysis / Análisis de descuentos](powerbi-discounts-real.png)

Filter evidence / Evidencia de filtros: [Online](powerbi-filter-real.png) · [Online + January / Enero](powerbi-month-filter-real.png). See / Ver [validation results](VALIDATION.md).

## Interview practice / Preparación de entrevista
1. Explain the grain and relationship between orders and products / Explica la granularidad y relación entre pedidos y productos.
2. Explain why margin is weighted / Explica por qué el margen debe calcularse sobre totales.
3. Find the highest-revenue category, then compare its margin / Encuentra la categoría líder en ventas y compara su margen.
4. Describe how a duplicate order ID would affect reporting and how the primary key prevents it / Explica cómo una clave primaria evita pedidos duplicados.
5. Reproduce the report, change a filter, and reconcile with SQL / Reproduce el tablero, cambia un filtro y concilia con SQL.
