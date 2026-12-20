-- Section 2.1 Range Query
SELECT product_id, product_name, rating
FROM product
WHERE rating BETWEEN 4 AND 5;

-- Section 2.2 Top-N Query
SELECT s.supplier_id, s.supplier_name,
       SUM(p.price * p.stock_quantity) AS total_inventory_value
FROM supplier s
JOIN product p ON s.supplier_id = p.supplier_id
GROUP BY s.supplier_id, s.supplier_name
ORDER BY total_inventory_value DESC
LIMIT 5;

-- Section 2.3 KNN Query (price distance)
WITH target AS (
    SELECT product_id, product_name, price AS target_price
    FROM product WHERE product_id = 18
)
SELECT p.product_id, p.product_name, p.price, t.target_price,
       ABS(p.price - t.target_price) AS price_difference
FROM product p CROSS JOIN target t
WHERE p.product_id <> t.product_id AND p.is_active = true
ORDER BY price_difference ASC, p.product_id ASC
LIMIT 3;

-- Section 2.4 Join & Aggregation Query
SELECT c.category_id, c.category_name, SUM(oi.quantity) AS total_units_sold,
       ROUND(SUM(oi.subtotal), 2) AS total_sales_amount
FROM public.category AS c
JOIN public.product AS p ON p.category_id = c.category_id
JOIN public.order_item AS oi ON oi.product_id = p.product_id
JOIN public.orders AS o ON o.order_id = oi.order_id
WHERE o.status = 'delivered'
GROUP BY c.category_id, c.category_name
ORDER BY total_sales_amount DESC;

-- Section 3 Optimization Study (run on a disposable test database)
DROP INDEX IF EXISTS public.idx_product_price_stock;
EXPLAIN ANALYZE
SELECT product_id, product_name, price, stock_quantity
FROM product WHERE price BETWEEN 100 AND 800 AND stock_quantity > 10;
CREATE INDEX idx_product_price_stock ON product USING btree (price, stock_quantity);
SET enable_seqscan = off;
EXPLAIN ANALYZE
SELECT product_id, product_name, price, stock_quantity
FROM product WHERE price BETWEEN 100 AND 800 AND stock_quantity > 10;
RESET enable_seqscan;

-- Section 4 Parallel or Distributed Query Experiment
-- Logical partitions combined using UNION ALL; not multi-node execution.
WITH partition_1 AS (
    SELECT * FROM public.orders WHERE MOD(order_id, 3) = 0
),
partition_2 AS (
    SELECT * FROM public.orders WHERE MOD(order_id, 3) = 1
),
partition_3 AS (
    SELECT * FROM public.orders WHERE MOD(order_id, 3) = 2
),
combined_orders AS (
    SELECT * FROM partition_1
    UNION ALL SELECT * FROM partition_2
    UNION ALL SELECT * FROM partition_3
)
SELECT COUNT(*) AS total_orders, ROUND(SUM(total_amount), 2) AS total_revenue
FROM combined_orders;

-- Section 5 Apriori Data Extraction
SELECT oi.order_id, STRING_AGG(p.product_name, ' | ') AS products
FROM order_item oi JOIN product p USING (product_id)
GROUP BY oi.order_id ORDER BY oi.order_id;

-- Section 7.1 Secure view and role setup
CREATE OR REPLACE VIEW customer_secure_view AS
SELECT customer_id, first_name, last_name,
       LEFT(email, 2) || '*****@' || SPLIT_PART(email, '@', 2) AS email,
       LEFT(phone, 4) || '*******' AS phone,
       city, country, customer_type
FROM customer;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'sales_analyst') THEN
        CREATE ROLE sales_analyst NOLOGIN;
    END IF;
END $$;
GRANT sales_analyst TO CURRENT_USER;
GRANT SELECT ON customer_secure_view TO sales_analyst;
REVOKE ALL ON customer FROM sales_analyst;

-- Section 7.2 Test Allowed
BEGIN;
SET LOCAL ROLE sales_analyst;
SELECT * FROM customer_secure_view LIMIT 5;
ROLLBACK;

-- Section 7.3 Test Denied (expected permission error; run separately)
BEGIN;
SET LOCAL ROLE sales_analyst;
SELECT * FROM customer LIMIT 5;
ROLLBACK;
