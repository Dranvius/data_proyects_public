-- Monthly revenue and month-over-month change, with correct first-month null.
WITH months AS (SELECT *,lag(net_sales) OVER(ORDER BY year,month) AS prior_sales FROM gold.v_monthly_sales)
SELECT *,round(100*(net_sales-prior_sales)/NULLIF(prior_sales,0),2) AS mom_pct FROM months ORDER BY year,month;
-- Revenue and weighted gross margin by customer segment and channel.
SELECT c.segment,f.channel,count(*) AS order_lines,sum(f.net_sales) AS net_sales,round(sum(f.gross_profit)/NULLIF(sum(f.net_sales),0),4) AS gross_margin
FROM gold.fact_sales f JOIN gold.dim_customer c USING(customer_key) GROUP BY c.segment,f.channel ORDER BY net_sales DESC;
-- Product rank within category.
WITH p AS (SELECT d.category,d.product_name,sum(f.net_sales) AS revenue FROM gold.fact_sales f JOIN gold.dim_product d USING(product_key) GROUP BY d.category,d.product_name)
SELECT *,rank() OVER(PARTITION BY category ORDER BY revenue DESC) AS category_rank FROM p;
-- Audit: each invocation retains independent counts and rejected source rows.
SELECT run_id,started_at,status,source_rows,accepted_rows,rejected_rows,warehouse_rows FROM audit.etl_run ORDER BY started_at DESC;

