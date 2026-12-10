-- queries.sql
-- Run after schema.sql and seed.sql:
--   psql wiremit -f queries.sql

-- =====================================================================
-- (a) PENDING transfers older than 1 hour, with customer and recipient names
-- The join on both r.id and r.customer_id mirrors the composite foreign key
-- in schema.sql, so the "recipient belongs to this customer" rule is visible.
-- Expected with the seed data: transfers 12, 5, 9 (transfer 10 is only 10 min old).
-- =====================================================================
SELECT t.id,
       c.full_name AS customer,
       r.full_name AS recipient,
       t.amount,
       t.fee,
       t.total,
       t.created_at
FROM transfers t
JOIN customers  c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
                 AND r.customer_id = t.customer_id
WHERE t.status = 'PENDING'
  AND t.created_at < now() - interval '1 hour'
ORDER BY t.created_at;

-- =====================================================================
-- (b) Total amount and total fees per customer for this month, highest first
-- Assumption: only PAID and PENDING transfers count (FAILED and CANCELLED
-- never moved money). The date range uses >= and < instead of wrapping
-- created_at in a function, so the index can be used.
-- Expected with the seed data:
--   Rudo Chikwanha  1085.00  34.25
--   Farai Ncube      650.00  19.50
--   Tendai Moyo      316.67   9.50
-- =====================================================================
SELECT c.id,
       c.full_name   AS customer,
       SUM(t.amount) AS total_amount,
       SUM(t.fee)    AS total_fees
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.status IN ('PAID', 'PENDING')
  AND t.created_at >= date_trunc('month', now())
  AND t.created_at <  date_trunc('month', now()) + interval '1 month'
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC;

-- =====================================================================
-- (c) Customers who have never sent a transfer
-- NOT EXISTS is safe with NULLs (unlike NOT IN) and reads clearly.
-- Expected with the seed data: Nyasha Dube.
-- =====================================================================
SELECT c.id, c.full_name, c.email
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM transfers t WHERE t.customer_id = c.id
)
ORDER BY c.id;