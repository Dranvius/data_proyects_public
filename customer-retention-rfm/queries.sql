-- SQLite. One row per completed synthetic order, Jan–Jun 2025.
CREATE TABLE orders (
 order_id INTEGER PRIMARY KEY,
 customer_id INTEGER NOT NULL,
 order_date TEXT NOT NULL CHECK(order_date >= '2025-01-01' AND order_date < '2025-07-01'),
 revenue_cop INTEGER NOT NULL CHECK(revenue_cop > 0)
);
CREATE VIEW customer_stats AS
SELECT customer_id, MIN(order_date) first_purchase, MAX(order_date) last_purchase,
 CAST(julianday('2025-07-01')-julianday(MAX(order_date)) AS INTEGER) recency_days,
 COUNT(*) frequency, SUM(revenue_cop) monetary_cop
FROM orders GROUP BY customer_id;
CREATE VIEW rfm AS
SELECT *, CASE WHEN recency_days > 90 THEN 'Dormant'
 WHEN recency_days > 60 THEN 'At risk'
 WHEN frequency >= 5 AND monetary_cop >= 1000000 THEN 'Champions'
 WHEN frequency >= 2 THEN 'Repeat'
 ELSE 'New / one-time' END segment
FROM customer_stats ORDER BY customer_id;
CREATE VIEW metrics AS
SELECT COUNT(*) customers, SUM(frequency) orders, SUM(monetary_cop) revenue_cop,
 SUM(CASE WHEN frequency>=2 THEN 1 ELSE 0 END) repeat_customers,
 1.0*SUM(CASE WHEN frequency>=2 THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) repeat_rate,
 1.0*SUM(monetary_cop)/NULLIF(SUM(frequency),0) average_order_cop FROM rfm;
CREATE VIEW segments AS
SELECT segment, COUNT(*) customers, SUM(frequency) orders, SUM(monetary_cop) revenue_cop,
 ROUND(AVG(recency_days),1) avg_recency_days
FROM rfm GROUP BY segment ORDER BY customers DESC, segment;
CREATE VIEW monthly AS
SELECT substr(order_date,1,7) month, COUNT(*) orders, COUNT(DISTINCT customer_id) active_customers,
 SUM(revenue_cop) revenue_cop FROM orders GROUP BY month ORDER BY month;
-- Calendar scaffold retains observed zero-repeat cells and excludes immature periods.
CREATE VIEW cohorts AS
WITH RECURSIVE periods(n) AS (SELECT 0 UNION ALL SELECT n+1 FROM periods WHERE n<5),
 sizes AS (SELECT substr(first_purchase,1,7) cohort, COUNT(*) cohort_size FROM customer_stats GROUP BY 1),
 activity AS (SELECT DISTINCT customer_id, substr(order_date,1,7) month FROM orders),
 counts AS (SELECT substr(s.first_purchase,1,7) cohort, a.month, COUNT(*) active_customers
 FROM customer_stats s JOIN activity a USING(customer_id) GROUP BY 1,2),
 grid AS (SELECT cohort, cohort_size, n month_offset,
 strftime('%Y-%m',date(cohort||'-01','+'||n||' months')) activity_month FROM sizes CROSS JOIN periods)
SELECT g.cohort, g.month_offset, g.activity_month, g.cohort_size,
 COALESCE(c.active_customers,0) active_customers,
 1.0*COALESCE(c.active_customers,0)/g.cohort_size retention_rate
FROM grid g LEFT JOIN counts c ON c.cohort=g.cohort AND c.month=g.activity_month
WHERE g.activity_month <= '2025-06' ORDER BY g.cohort,g.month_offset;

