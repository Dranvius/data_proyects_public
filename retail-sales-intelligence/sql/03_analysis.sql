-- Monthly trend and month-over-month change; first month has no baseline.
WITH trend AS (SELECT *, LAG(net_sales) OVER(ORDER BY month) AS prior_sales FROM monthly)
SELECT month, net_sales, profit, margin, ROUND(100.0*(net_sales-prior_sales)/NULLIF(prior_sales,0),2) AS mom_pct FROM trend;
-- Top products: revenue rank and profitability in each category.
WITH performance AS (SELECT category, product, SUM(net_sales) AS revenue, SUM(profit) AS profit FROM sales GROUP BY category,product)
SELECT *, RANK() OVER(PARTITION BY category ORDER BY revenue DESC) AS category_rank FROM performance;
-- Discount band and weighted gross margin (not causal evidence).
SELECT discount_pct, COUNT(*) AS orders, SUM(net_sales) AS revenue, SUM(profit) AS profit,
 ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct FROM sales GROUP BY discount_pct ORDER BY discount_pct;
-- Regional channel mix.
SELECT region, channel, COUNT(*) AS orders, SUM(net_sales) AS revenue FROM sales GROUP BY region,channel ORDER BY region,revenue DESC;

