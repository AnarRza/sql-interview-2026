-- 03-verify.sql
WITH tests AS (
    SELECT 'customers sətir sayı' AS yoxlama, 50 AS gozlenilen, (SELECT COUNT(*) FROM customers) AS real
    UNION ALL
    SELECT 'payments sətir sayı', 185, (SELECT COUNT(*) FROM payments)
    UNION ALL
    SELECT 'order-siz customer sayı', 8, (SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON c.id = o.customer_id WHERE o.id IS NULL)
    UNION ALL
    SELECT 'payment-siz order sayı', 30, (SELECT COUNT(*) FROM orders o LEFT JOIN payments p ON o.id = p.order_id WHERE p.id IS NULL)
    UNION ALL
    SELECT 'review-suz product sayı', 12, (SELECT COUNT(*) FROM products p LEFT JOIN reviews r ON p.id = r.product_id WHERE r.id IS NULL)
    UNION ALL
    SELECT 'NULL phone sayı', 10, (SELECT COUNT(*) FROM customers WHERE phone IS NULL)
    UNION ALL
    SELECT 'total_amount uyğunsuzluq sayı', 0, (
        SELECT COUNT(*) FROM orders o
        JOIN (
            SELECT order_id, SUM(quantity * unit_price) as calc_total
            FROM order_items
            GROUP BY order_id
        ) oi ON o.id = oi.order_id
        WHERE o.total_amount != oi.calc_total
    )
)
SELECT 
    yoxlama, 
    gozlenilen, 
    real, 
    CASE WHEN real = gozlenilen THEN 'OK' ELSE 'XETA' END AS status
FROM tests;
