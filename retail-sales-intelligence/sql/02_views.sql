CREATE VIEW sales AS
SELECT o.order_id, o.order_date, substr(o.order_date,1,7) AS month,
 o.product_id, p.product, p.category, o.region, o.channel, o.quantity,
 o.unit_price, o.unit_cost, o.discount_pct,
 o.quantity*o.unit_price*(100-o.discount_pct)/100 AS net_sales,
 o.quantity*o.unit_cost AS cogs,
 o.quantity*o.unit_price*(100-o.discount_pct)/100-o.quantity*o.unit_cost AS profit
FROM orders o JOIN products p ON p.product_id=o.product_id;
CREATE VIEW monthly AS SELECT month, COUNT(*) AS orders, SUM(quantity) AS units,
 SUM(net_sales) AS net_sales, SUM(cogs) AS cogs, SUM(profit) AS profit,
 ROUND(1.0*SUM(profit)/NULLIF(SUM(net_sales),0),4) AS margin
FROM sales GROUP BY month ORDER BY month;
CREATE VIEW category_performance AS SELECT category, COUNT(*) AS orders,
 SUM(net_sales) AS net_sales, SUM(profit) AS profit,
 ROUND(1.0*SUM(profit)/NULLIF(SUM(net_sales),0),4) AS margin
FROM sales GROUP BY category ORDER BY net_sales DESC;
CREATE VIEW region_performance AS SELECT region, COUNT(*) AS orders,
 SUM(net_sales) AS net_sales, SUM(profit) AS profit,
 ROUND(1.0*SUM(profit)/NULLIF(SUM(net_sales),0),4) AS margin
FROM sales GROUP BY region ORDER BY net_sales DESC;
CREATE VIEW channel_performance AS SELECT channel, COUNT(*) AS orders,
 SUM(net_sales) AS net_sales, SUM(profit) AS profit,
 ROUND(1.0*SUM(profit)/NULLIF(SUM(net_sales),0),4) AS margin
FROM sales GROUP BY channel ORDER BY net_sales DESC;

