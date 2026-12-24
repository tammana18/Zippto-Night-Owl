-- Zippto Night Owl
-- Initial data quality checks

SELECT COUNT(*) AS total_rows
FROM orders;

SELECT COUNT(DISTINCT order_id) AS unique_orders
FROM orders;

SELECT status, COUNT(*) AS total
FROM orders
GROUP BY status
ORDER BY total DESC;