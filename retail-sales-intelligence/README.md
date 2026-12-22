# Retail Sales Intelligence | Inteligencia comercial de ventas

**Portfolio learning case — synthetic data / Proyecto de aprendizaje con datos simulados.** Built with AI assistance for Alexis Linares; not a client engagement or evidence of independent professional experience.

## English
Business question: How do sales, gross profit and margins vary by month, category, region and channel? Where should a commercial team investigate pricing or profitability?

* SQLite: constrained product and order tables, relational join, analytical views, window functions and reconciliation.
* Excel: transaction detail, formula-based KPI summary and trend chart.
* Power BI: editable PBIP project (`powerbi/Retail.pbip`), 2 report pages, embedded synthetic CSV, date table, measures, theme and reproducible instructions in `powerbi/BUILD.md`. The PBIP source was generated and structurally checked; Power BI Desktop runtime validation and conversion to PBIX are pending.

Run `python build_data.py` to regenerate the fixed-seed simulated 2025 dataset and query results. No real customer information is used. Each order is one product line, and order IDs are unique. Prices and costs are COP. Gross profit excludes overhead, taxes and returns. Margin = total gross profit / total net sales, not average line margin. Discounts were randomly generated and must not be interpreted causally.

## Español
Pregunta de negocio: ¿Cómo varían las ventas, utilidad bruta y margen por mes, categoría, región y canal? ¿Dónde conviene investigar precios y rentabilidad?

* SQLite: tablas relacionales de productos y pedidos, validaciones, vistas, funciones ventana y conciliación.
* Excel: detalle de transacciones, indicadores calculados con fórmulas y gráfico de tendencia.
* Power BI: proyecto editable PBIP (`powerbi/Retail.pbip`), 2 páginas, CSV simulado incorporado, tabla calendario, medidas DAX, tema e instrucciones reproducibles. Se comprobó la estructura; queda pendiente abrir y validar el informe en Power BI Desktop y guardarlo como PBIX.

Ejecuta `python build_data.py` para recrear los datos simulados de 2025 y los resultados SQL. Cada pedido contiene una línea de producto. Los valores están en COP. La utilidad bruta no incluye impuestos, devoluciones ni gastos operativos. El margen se calcula sobre los totales, no como promedio de porcentajes. Las diferencias por descuento no prueban causalidad.

## Interview practice / Preparación de entrevista
1. Explain the grain and relationship between orders and products / Explica la granularidad y relación entre pedidos y productos.
2. Explain why margin is weighted / Explica por qué el margen debe calcularse sobre totales.
3. Find the highest-revenue category, then compare its margin / Encuentra la categoría líder en ventas y compara su margen.
4. Describe how a duplicate order ID would affect reporting and how the primary key prevents it / Explica cómo una clave primaria evita pedidos duplicados.
5. Reproduce the report, change a filter, and reconcile with SQL / Reproduce el tablero, cambia un filtro y concilia con SQL.

