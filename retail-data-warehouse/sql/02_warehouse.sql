-- Type 1 dimensions: current descriptive attributes, stable surrogate keys.
INSERT INTO gold.dim_customer(customer_id,city,segment)
SELECT customer_id,city,segment FROM silver.customers
ON CONFLICT(customer_id) DO UPDATE SET city=EXCLUDED.city,segment=EXCLUDED.segment;
INSERT INTO gold.dim_product(product_id,product_name,category)
SELECT product_id,product_name,category FROM silver.products
ON CONFLICT(product_id) DO UPDATE SET product_name=EXCLUDED.product_name,category=EXCLUDED.category;
INSERT INTO gold.dim_date(date_key,full_date,year,month,quarter)
SELECT to_char(day,'YYYYMMDD')::integer,day::date,extract(year FROM day)::integer,extract(month FROM day)::integer,extract(quarter FROM day)::integer
FROM generate_series((SELECT min(order_date)::timestamp FROM silver.orders),(SELECT max(order_date)::timestamp FROM silver.orders),interval '1 day') AS day
ON CONFLICT(date_key) DO NOTHING;
INSERT INTO gold.fact_sales(order_id,line_id,date_key,customer_key,product_key,channel,quantity,unit_price,unit_cost,discount_pct,net_sales,cogs,gross_profit)
SELECT o.order_id,o.line_id,d.date_key,c.customer_key,p.product_key,o.channel,o.quantity,o.unit_price,o.unit_cost,o.discount_pct,
 round(o.quantity*o.unit_price*(1-o.discount_pct/100),2),round(o.quantity*o.unit_cost,2),
 round(o.quantity*o.unit_price*(1-o.discount_pct/100),2)-round(o.quantity*o.unit_cost,2)
FROM silver.orders o JOIN gold.dim_date d ON d.full_date=o.order_date
JOIN gold.dim_customer c ON c.customer_id=o.customer_id JOIN gold.dim_product p ON p.product_id=o.product_id
ON CONFLICT(order_id,line_id) DO UPDATE SET date_key=EXCLUDED.date_key,customer_key=EXCLUDED.customer_key,product_key=EXCLUDED.product_key,channel=EXCLUDED.channel,quantity=EXCLUDED.quantity,unit_price=EXCLUDED.unit_price,unit_cost=EXCLUDED.unit_cost,discount_pct=EXCLUDED.discount_pct,net_sales=EXCLUDED.net_sales,cogs=EXCLUDED.cogs,gross_profit=EXCLUDED.gross_profit;

CREATE OR REPLACE VIEW gold.v_monthly_sales AS
SELECT d.year,d.month,COUNT(*) AS order_lines,COUNT(DISTINCT f.order_id) AS orders,SUM(f.quantity) AS units,
 SUM(f.net_sales) AS net_sales,SUM(f.gross_profit) AS gross_profit,
 round(SUM(f.gross_profit)/NULLIF(SUM(f.net_sales),0),4) AS gross_margin
FROM gold.fact_sales f JOIN gold.dim_date d USING(date_key) GROUP BY d.year,d.month;

CREATE OR REPLACE VIEW gold.v_category_sales AS
SELECT p.category,COUNT(*) AS order_lines,SUM(f.net_sales) AS net_sales,SUM(f.gross_profit) AS gross_profit,
 round(SUM(f.gross_profit)/NULLIF(SUM(f.net_sales),0),4) AS gross_margin
FROM gold.fact_sales f JOIN gold.dim_product p USING(product_key) GROUP BY p.category;

